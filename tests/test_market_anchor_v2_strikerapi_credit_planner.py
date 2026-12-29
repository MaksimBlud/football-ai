from __future__ import annotations

import copy
import json
from pathlib import Path

import pytest

from market_anchor_v2_strikerapi_credit_planner import (
    FROZEN_CANDIDATE_SHA256,
    FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
    FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
    FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
    FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
    GET_DATA_STATUS_CREDITS,
    GET_GAME_CREDITS,
    GET_GAME_REVISIONS_CREDITS,
    LIST_GAMES_CREDITS,
    LIST_GAMES_DEFAULT_PAGE_SIZE,
    LIST_GAMES_MAX_PAGE_SIZE,
    LIST_GAMES_PAGE_SIZE,
    OVERALL_LAST_N,
    VENUE_LAST_N,
    plan_strikerapi_credit_budget,
    verify_frozen_v2_source_blobs,
)

ROOT = Path(__file__).resolve().parents[1]


def base_history():
    rows = [{
        "match_id": "m0", "match_date": "2026-09-01",
        "home_team": "A", "away_team": "B",
        "league": "seriea", "status": "finished",
    }]
    for i in range(1, 10):
        day = f"2026-09-{i + 1:02d}"
        rows.append({
            "match_id": f"a{i}", "match_date": day,
            "home_team": "A", "away_team": f"X{i}",
            "league": "seriea", "status": "finished",
        })
        rows.append({
            "match_id": f"b{i}", "match_date": day,
            "home_team": f"Y{i}", "away_team": "B",
            "league": "seriea", "status": "finished",
        })
    return rows


def base_target():
    return {
        "event_id": "e1",
        "home_team": "A",
        "away_team": "B",
        "league": "seriea",
        "target_match_date": "2026-10-01",
        "quote_snapshot_utc": "2026-10-01T10:00:00Z",
        "kickoff_utc": "2026-10-01T18:00:00Z",
    }


def plan(*, targets=None, history=None, source="2026-10-01T09:00:00Z",
         list_count=140, budget=500, revision_audit_match_count=0):
    return plan_strikerapi_credit_budget(
        [base_target()] if targets is None else targets,
        base_history() if history is None else history,
        planned_source_received_at_utc=source,
        list_games_match_count=list_count,
        free_monthly_credits=budget,
        revision_audit_match_count=revision_audit_match_count,
    )


def test_planner_is_bound_to_the_unchanged_original_v2_contract():
    candidate = json.loads(
        (ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json")
        .read_text(encoding="utf-8")
    )
    assert candidate["experiment_id"] == "MARKET_ANCHOR_1X2_V2"
    assert candidate["artifact_sha256"] == FROZEN_CANDIDATE_SHA256
    assert len(candidate["features"]) == 19
    assert len(candidate["weights"]) == 20
    assert all(len(row) == 2 for row in candidate["weights"])
    assert candidate["active_lambda"] == 0.0
    assert candidate["shadow_residual_lambda"] == 1.0
    assert candidate["stability_gate_passed"] is False
    assert OVERALL_LAST_N == 10
    assert VENUE_LAST_N == 5


def test_planner_pins_original_feature_builder_and_alias_config_blobs():
    verified = verify_frozen_v2_source_blobs(ROOT)
    assert verified == {
        "historical_football_signal_lab.py": FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
        "serie_a_v2_asof_feature_manifest.py": FROZEN_ASOF_MANIFEST_GIT_BLOB_SHA,
        "serie_a_runtime_config.py": FROZEN_SERIE_A_RUNTIME_CONFIG_GIT_BLOB_SHA,
        "league_runtime_config.py": FROZEN_LEAGUE_RUNTIME_CONFIG_GIT_BLOB_SHA,
    }


def test_optional_score_status_revision_audit_is_estimated_but_never_called():
    report = plan(revision_audit_match_count=10)
    costs = report["costs"]
    assert GET_GAME_REVISIONS_CREDITS == 2
    assert costs["get_game_revisions_calls"] == 10
    assert costs["get_game_revisions_credits_per_call"] == 2
    assert costs["get_game_revisions_credits_gross"] == 20
    assert costs["get_game_revisions_scope"] == "score_status_plus_stat_changes_schema_team_player_team_retrieval_unverified_since_2026-12"
    assert costs["get_game_revisions_empty_response_refunded"] is True
    assert costs["total_credits"] == 118
    assert report["paid_provider_calls"] == 0
    assert report["provider_odds_consumed"] is False
    assert report["target_outcomes_read"] is False


def test_negative_revision_audit_count_is_rejected():
    with pytest.raises(ValueError, match="revision_audit_match_count"):
        plan(revision_audit_match_count=-1)


def test_unique_history_union_deduplicates_match_shared_by_both_teams():
    report = plan()
    assert len(report["required_unique_match_ids"]) == 19
    assert "m0" in report["required_unique_match_ids"]
    assert report["per_target"][0]["home_overall_available"] == 10
    assert report["per_target"][0]["away_overall_available"] == 10
    assert report["per_target"][0]["home_venue_available"] == 5
    assert report["per_target"][0]["away_venue_available"] == 5


def test_credit_estimate_uses_one_get_game_per_unique_match_and_paged_list_games():
    report = plan()
    costs = report["costs"]
    assert LIST_GAMES_DEFAULT_PAGE_SIZE == 50
    assert LIST_GAMES_MAX_PAGE_SIZE == 200
    assert costs["list_games_page_size"] == LIST_GAMES_PAGE_SIZE == 200
    assert costs["list_games_default_page_size"] == 50
    assert costs["list_games_max_page_size"] == 200
    assert costs["list_games_requested_limit"] == 200
    assert costs["list_games_pages"] == 1
    assert costs["list_games_credits"] == LIST_GAMES_CREDITS == 2
    assert costs["planned_get_data_status_calls"] == 1
    assert costs["get_data_status_credits"] == GET_DATA_STATUS_CREDITS == 1
    assert costs["get_game_calls"] == 19
    assert costs["get_game_credits_per_call"] == GET_GAME_CREDITS == 5
    assert costs["get_game_credits"] == 95
    assert costs["total_credits"] == 98
    assert costs["within_published_free_budget_before_retries"] is True


def test_maximum_list_games_limit_paginates_only_after_200_matches():
    report = plan(list_count=201)
    costs = report["costs"]
    assert costs["list_games_page_size"] == 200
    assert costs["list_games_pages"] == 2
    assert costs["list_games_credits"] == 2 * LIST_GAMES_CREDITS == 4
    assert costs["total_credits"] == 100


def test_budget_overrun_is_reported_without_spending_or_changing_the_plan():
    report = plan(budget=97)
    assert report["costs"]["total_credits"] == 98
    assert report["costs"]["within_published_free_budget_before_retries"] is False
    assert report["costs"]["remaining_credits"] == -1


def test_source_quote_kickoff_order_is_strict():
    with pytest.raises(ValueError, match="planned source receipt"):
        plan(source="2026-10-01T10:00:00Z")
    target = base_target()
    target["quote_snapshot_utc"] = target["kickoff_utc"]
    with pytest.raises(ValueError, match="planned source receipt"):
        plan(targets=[target])


def test_outcome_and_score_fields_are_rejected_from_history_and_targets():
    history = base_history()
    history[0]["FTR"] = "H"
    with pytest.raises(ValueError, match="outcome-free"):
        plan(history=history)

    target = base_target()
    target["result"] = "H"
    with pytest.raises(ValueError, match="outcome-free"):
        plan(targets=[target])


def test_source_local_target_date_is_used_not_utc_kickoff_date():
    history = base_history()
    history.append({
        "match_id": "same-local-day",
        "match_date": "2026-10-01",
        "home_team": "A",
        "away_team": "X0",
        "league": "seriea",
        "status": "finished",
    })
    target = base_target()
    target["target_match_date"] = "2026-10-01"
    target["quote_snapshot_utc"] = "2026-10-02T10:00:00Z"
    target["kickoff_utc"] = "2026-10-02T18:00:00Z"
    report = plan(
        targets=[target],
        history=history,
        source="2026-10-02T09:00:00Z",
    )
    assert "same-local-day" not in report["required_unique_match_ids"]


def test_same_day_history_for_one_team_fails_closed():
    history = base_history()
    history.append({
        "match_id": "duplicate-a-day",
        "match_date": "2026-09-02",
        "home_team": "A",
        "away_team": "Z",
        "league": "seriea",
        "status": "finished",
    })
    with pytest.raises(ValueError, match="duplicate same-day"):
        plan(history=history)


def test_unfinished_and_same_day_source_rows_are_excluded():
    history = base_history()
    history.append({
        "match_id": "scheduled",
        "match_date": "2026-09-20",
        "home_team": "A",
        "away_team": "Z",
        "league": "seriea",
        "status": "scheduled",
    })
    history.append({
        "match_id": "same-day-as-source",
        "match_date": "2026-10-01",
        "home_team": "A",
        "away_team": "Q",
        "league": "seriea",
        "status": "finished",
    })
    report = plan(history=history)
    assert report["excluded_unfinished_history_rows"] == 1
    assert report["excluded_same_day_or_future_to_source_rows"] == 1
    assert "same-day-as-source" not in report["required_unique_match_ids"]


def test_duplicate_match_id_with_conflicting_metadata_is_rejected():
    history = base_history()
    conflict = copy.deepcopy(history[0])
    conflict["home_team"] = "C"
    history.append(conflict)
    with pytest.raises(ValueError, match="conflicting fixture metadata"):
        plan(history=history)


def test_planner_never_claims_source_sha_or_prospective_evidence():
    report = plan()
    assert report["planned_timestamp_ordering_validated"] is True
    assert report["source_before_quote_proof_status"] == "PLAN_ONLY_NOT_ATTESTED"
    assert report["archive_sha256_required_for_capture"] is True
    assert report["archive_bytes_sha256_verified"] is False
    assert report["github_artifact_metadata_verified"] is False
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["target_outcomes_read"] is False
    assert report["feature_calculation_performed"] is False
    assert report["model_inference_performed"] is False
    assert report["provider_odds_consumed"] is False
    assert report["provider_odds_used_as_market"] is False
    assert report["paid_provider_calls"] == 0
    assert report["supabase_reads"] == 0
    assert report["supabase_writes"] == 0
    assert report["automatic_promotion"] is False
    assert report["no_bet"] is True


def test_non_serie_a_and_naive_timestamps_are_rejected():
    target = base_target()
    target["league"] = "premier-league"
    with pytest.raises(ValueError, match="only Serie A"):
        plan(targets=[target])
    with pytest.raises(ValueError, match="UTC offset"):
        plan(source="2026-10-01T09:00:00")


def test_negative_budget_inputs_are_rejected():
    with pytest.raises(ValueError, match="non-negative"):
        plan(list_count=-1)
    with pytest.raises(ValueError, match="non-negative"):
        plan(budget=-1)
