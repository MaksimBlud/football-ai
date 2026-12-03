"""Offline rights and contract tests for the Highlightly V2 source audit.

These tests do not contact Highlightly, create an account, download match data,
read protected outcomes, access Supabase, run inference, or modify model files.
"""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research/providers/market_anchor_v2_highlightly_rights_manifest.json"
REPORT_PATH = ROOT / "research/reports/HIGHLIGHTLY_V2_SOURCE_AUDIT.md"
WORKFLOW_PATH = ROOT / ".github/workflows/serie-a-v2-highlightly-source-audit.yml"


def manifest():
    return json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))


def git_blob_sha1(path: Path) -> str:
    data = path.read_bytes()
    header = f"blob {len(data)}\0".encode("ascii")
    return hashlib.sha1(header + data).hexdigest()


def test_audit_is_pinned_to_the_exact_original_v2_candidate_and_feature_order():
    m = manifest()
    candidate = m["candidate"]
    original_path = ROOT / "research/models/market_anchor_v2_serie_a_frozen_candidate.json"
    builder_path = ROOT / "historical_football_signal_lab.py"
    original = json.loads(original_path.read_text(encoding="utf-8"))
    assert candidate["name"] == "MARKET_ANCHOR_1X2_V2"
    assert candidate["artifact_sha256"] == "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
    assert candidate["git_blob_sha1"] == "ac1303f6b096664983fbf52443bd0a381b23ba21"
    assert candidate["feature_builder_git_blob_sha1"] == "401b3a0893371bfa4a488ec92a4a54af2678c8f7"
    assert candidate["feature_count"] == 19
    assert candidate["weight_shape"] == [20, 2]
    assert candidate["active_lambda"] == 0
    assert candidate["shadow_lambda"] == 1
    assert candidate["historical_stability_gate"] == "FAILED"
    assert candidate["prospective_outcome_gate"] == "CLOSED"
    assert candidate["feature_names"] == original["features"]
    assert git_blob_sha1(original_path) == candidate["git_blob_sha1"]
    assert git_blob_sha1(builder_path) == candidate["feature_builder_git_blob_sha1"]
    assert len(candidate["feature_names"]) == 19
    assert len(set(candidate["feature_names"])) == 19


def test_terms_prohibit_betting_use_and_competing_database_extraction():
    rights = manifest()["rights"]
    assert rights["storage_and_use_in_own_products_permitted_by_section_6_1"] is True
    assert rights["raw_data_resale_or_redistribution_permitted"] is False
    assert rights["systematic_extraction_for_competing_database_permitted"] is False
    assert rights["betting_gambling_wagering_use_permitted"] is False
    assert rights["ai_model_training_explicitly_addressed"] is False
    assert rights["upstream_source_by_field_established"] is False
    assert manifest()["evidence"]["terms_last_updated"] == "2026-11-03"


def test_free_basic_stats_and_serie_a_are_advertised_not_authenticated():
    m = manifest()
    free = m["free_plan"]
    assert free["price_usd_per_month"] == 0
    assert free["requests_per_day"] == 100
    assert free["basic_plan_advertises_match_statistics"] is True
    assert free["basic_plan_advertises_serie_a_coverage"] is True
    assert free["free_plan_serie_a_statistics_authenticated"] is False
    assert free["exact_2026_27_finished_fixture_completeness_verified"] is False
    assert free["exact_19_feature_semantic_parity_verified"] is False
    schema = m["fixture_schema"]
    assert schema["match_statistics_endpoint"] == "GET /statistics/{matchId}"
    assert schema["complete_required_feature_families_verified"] is False
    assert schema["exact_19_feature_semantic_parity_verified"] is False


def test_source_timing_and_sha_are_not_misrepresented_as_verified():
    timing = manifest()["source_timing"]
    evidence = manifest()["evidence"]
    assert timing["statistics_refresh_interval_minutes"] == 5
    assert timing["provider_first_observed_timestamp_documented"] is False
    assert timing["per_field_correction_timestamp_documented"] is False
    assert timing["client_response_received_at_can_be_recorded"] is True
    assert timing["source_before_quote_can_be_enforced_by_sequential_capture"] is True
    assert timing["sequential_capture_protocol_activated"] is False
    assert evidence["raw_policy_bytes_archived"] is False
    assert evidence["raw_policy_sha256"] is None
    assert evidence["raw_provider_data_downloaded"] is False


def test_highlightly_cannot_replace_the_original_market_anchor():
    market = manifest()["frozen_market_quote_compatibility"]
    assert market["odds_available_on_basic_free"] is False
    assert market["provider_may_replace_original_multi_book_market_anchor"] is False
    assert market["original_market_anchor_unchanged"] is True
    assert market["provider_role_if_later_authorized"] == "feature-source candidate only; never market anchor"


def test_no_capture_inference_or_model_change_is_authorized():
    m = manifest()
    assert m["research_decision"] == "HOLD_PROHIBITED_BETTING_USE_AND_UNVERIFIED_FREE_STATISTICS"
    assert m["automated_capture_authorized"] is False
    assert m["frozen_inference_authorized"] is False
    assert m["integration_allowed"] is False
    assert m["account_or_api_key_created"] is False
    assert m["provider_api_calls"] == 0
    assert m["provider_data_downloads"] == 0
    assert m["supabase_reads"] == 0
    assert m["supabase_writes"] == 0
    assert m["protected_2026_27_target_outcomes_read"] is False
    assert m["model_or_weight_changes"] == 0
    assert m["production_pkl_changes"] == 0
    assert m["schedule_changes"] == 0
    assert m["no_bet"] is True


def test_report_and_offline_workflow_preserve_the_hold_and_are_non_operational():
    report = REPORT_PATH.read_text(encoding="utf-8")
    workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
    assert "HOLD_PROHIBITED_BETTING_USE_AND_UNVERIFIED_FREE_STATISTICS" in report
    assert "Section 7.3" in report
    assert "source_response_received_at < quote_response_received_at < kickoff" in report
    assert "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6" in report
    assert "pull_request:" in workflow
    assert "schedule:" not in workflow
    assert "workflow_dispatch:" not in workflow
    assert "secrets." not in workflow
    assert "SUPABASE" not in workflow
    assert "THE_ODDS_API" not in workflow
    assert "soccer.highlightly.net" not in workflow
    assert "permissions:\n  contents: read" in workflow
    assert "persist-credentials: false" in workflow
    assert "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683" in workflow
    assert "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065" in workflow
