"""Date-only Serie A V2 feature adapter: exact original features, fail-closed tests."""
from copy import deepcopy
from datetime import datetime, timezone

import pandas as pd
import pytest

from serie_a_v2_asof_feature_manifest import _validate_history, build_manifest
from serie_a_v2_frozen_shadow_preview import shadow_preview

QUOTE = {
    "event_id": "test-v2-a",
    "league": "SERIE_A",
    "home_team": "Alpha",
    "away_team": "Beta",
    "commence_time_utc": "2025-10-19T19:00:00+00:00",
    "snapshot_time_utc": "2025-10-13T15:00:00+00:00",
    "created_at": "2025-10-13T15:00:01+00:00",
    "home_odds": 2.1, "draw_odds": 3.4, "away_odds": 4.0,
}


def history():
    base = {"HC": 4, "AC": 2, "HY": 1, "AY": 2, "HR": 0, "AR": 0}
    return pd.DataFrame([
        {**base, "Date": "10/10/2025", "HomeTeam": "Alpha", "AwayTeam": "Gamma",
         "FTHG": 2, "FTAG": 0, "FTR": "H"},
        {**base, "Date": "11/10/2025", "HomeTeam": "Beta", "AwayTeam": "Delta",
         "FTHG": 0, "FTAG": 1, "FTR": "A"},
        {**base, "Date": "12/10/2025", "HomeTeam": "Alpha", "AwayTeam": "Delta",
         "FTHG": 1, "FTAG": 1, "FTR": "D"},
        {**base, "Date": "13/10/2025", "HomeTeam": "Beta", "AwayTeam": "Gamma",
         "FTHG": 5, "FTAG": 0, "FTR": "H"},
        {**base, "Date": "15/10/2025", "HomeTeam": "Beta", "AwayTeam": "Delta",
         "FTHG": 8, "FTAG": 0, "FTR": "H"},
    ])


def test_exact_frozen_19_features_and_no_same_day_outcome_leakage():
    report = build_manifest(history(), [QUOTE])
    assert report["feature_count"] == 19
    assert report["independently_attested_information_time"] is False
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["paid_provider_requests"] == report["database_writes"] == 0
    row = report["feature_manifests"][0]
    assert len(row["features"]) == 19
    assert row["feature_history_cutoff_utc"] == "2025-10-13T00:00:00+00:00"
    assert row["features"]["diff_points_5"] == pytest.approx(2.0)
    assert row["features"]["diff_goals_for_5"] == pytest.approx(1.5)
    assert row["features"]["diff_points_venue5"] is None  # real missing venue history, not zero
    observation = shadow_preview([QUOTE], report["feature_manifests"],
                                 as_of_utc=datetime(2025,10,13,15,1,tzinfo=timezone.utc))
    assert observation["scored"] == 1
    assert observation["eligible_for_product_publication"] is False


def test_additional_results_on_or_after_quote_day_never_change_features():
    older = history()
    before = build_manifest(older, [QUOTE])["feature_manifests"][0]["features"]
    newer = deepcopy(older)
    newer.loc[3, "FTHG"] = 9
    newer.loc[4, "FTHG"] = 10
    assert build_manifest(newer, [QUOTE])["feature_manifests"][0]["features"] == before


def test_old_or_incompatible_quotes_fail_closed():
    bad = {**QUOTE, "snapshot_time_utc": "2026-10-20T00:00:00Z"}
    with pytest.raises(ValueError, match="at/after kickoff"):
        build_manifest(history(), [bad])
    with pytest.raises(ValueError, match="Serie A"):
        build_manifest(history(), [{**QUOTE, "league": "EPL"}])
    with pytest.raises(ValueError, match="conflicting"):
        build_manifest(history(), [QUOTE, {**QUOTE, "away_team": "Gamma"}])


def test_bad_history_cannot_be_silently_imputed_or_deduplicated():
    no_corners = history().drop(columns=["HC"])
    with pytest.raises(ValueError, match="required football stats"):
        build_manifest(no_corners, [QUOTE])
    missing_corners = history()
    missing_corners.loc[0, "HC"] = None
    with pytest.raises(ValueError, match="missing history stat"):
        build_manifest(missing_corners, [QUOTE])
    duplicated = pd.concat([history(), history().iloc[[0]]], ignore_index=True)
    with pytest.raises(ValueError, match="collision"):
        build_manifest(duplicated, [QUOTE])


def test_history_preserves_exact_integer_tokens_without_float_coercion():
    raw = history()
    raw["HC"] = raw["HC"].astype(object)
    raw.loc[0, "HC"] = "9007199254740993"
    raw.loc[1, "HC"] = "1.0"

    validated = _validate_history(raw)

    assert validated["HC"].dtype == "int64"
    assert int(validated["HC"].max()) == 9007199254740993
    assert 1 in validated["HC"].tolist()


def test_history_rejects_large_float_counts_whose_raw_integer_cannot_be_proven():
    raw = history()
    raw["HC"] = raw["HC"].astype("float64")
    raw.loc[0, "HC"] = float(2**53)

    with pytest.raises(ValueError, match="finite nonnegative integer count"):
        _validate_history(raw)


@pytest.mark.parametrize("bad_token", ["1_000", "1e0", "+1", "-0", "١"])
def test_history_rejects_noncanonical_ascii_count_tokens(bad_token):
    raw = history()
    raw["HC"] = raw["HC"].astype(object)
    raw.loc[0, "HC"] = bad_token

    with pytest.raises(ValueError, match="finite nonnegative integer count"):
        _validate_history(raw)


def test_latest_saved_quote_is_used_without_duplicate_feature_identity():
    earlier = {**QUOTE, "snapshot_time_utc": "2025-10-13T10:00:00Z"}
    report = build_manifest(history(), [QUOTE, earlier])
    assert len(report["feature_manifests"]) == 1



def test_v2_history_coverage_explicitly_reports_frozen_median_imputation():
    row = build_manifest(history(), [QUOTE])["feature_manifests"][0]
    assert row["observed_frozen_feature_count"] == 14
    assert row["median_imputed_frozen_feature_count"] == 5
    assert row["history_coverage"]["home"]["historical_team"] == "Alpha"
    assert row["history_coverage"]["home"]["prior_matches_in_frozen_30_match_window"] == 2
    assert row["history_coverage"]["home"]["prior_matches_at_fixture_venue_in_window"] == 2
    assert row["history_coverage"]["home"]["last_historical_match_date"] == "2025-10-12"
    assert row["history_coverage"]["away"]["prior_matches_in_frozen_30_match_window"] == 1
    assert row["history_coverage"]["away"]["prior_matches_at_fixture_venue_in_window"] == 0
    assert row["history_coverage"]["away"]["last_historical_match_date"] == "2025-10-11"


def test_never_invent_observed_history_for_unseen_clubs():
    fixture = {**QUOTE, "event_id": "new-teams", "home_team": "Never Played Home",
               "away_team": "Never Played Away"}
    row = build_manifest(history(), [fixture])["feature_manifests"][0]
    assert row["observed_frozen_feature_count"] == 0
    assert row["median_imputed_frozen_feature_count"] == 19
    assert all(value is None for value in row["features"].values())
    assert row["history_coverage"]["home"]["prior_matches_in_frozen_30_match_window"] == 0
    assert row["history_coverage"]["away"]["last_historical_match_date"] is None

def test_online_manifest_matches_original_frozen_feature_builder_on_same_history():
    """Guard exact 19-feature calculation parity; no model values or outcomes are tuned."""
    from historical_football_signal_lab import (
        FEATURE_SETS,
        add_difference_features,
        build_point_in_time_features,
    )

    prior = history().iloc[:3].copy()
    target = pd.DataFrame([{
        "Date": "13/10/2025",
        "HomeTeam": "Alpha",
        "AwayTeam": "Beta",
        "FTHG": 1,
        "FTAG": 0,
        "FTR": "H",
        "HC": 5,
        "AC": 3,
        "HY": 2,
        "AY": 1,
        "HR": 0,
        "AR": 0,
    }])
    original_rows = build_point_in_time_features(
        pd.concat([prior, target], ignore_index=True),
        "SERIE_A",
        "SYNTHETIC_PARITY_ONLY",
    )
    original = add_difference_features(original_rows).iloc[-1]
    manifest = build_manifest(prior, [QUOTE])["feature_manifests"][0]["features"]

    assert list(manifest) == list(FEATURE_SETS["ALL_FOOTBALL"])
    for feature in FEATURE_SETS["ALL_FOOTBALL"]:
        expected = original[feature]
        actual = manifest[feature]
        if pd.isna(expected):
            assert actual is None
        else:
            assert actual == pytest.approx(float(expected), abs=1e-12)

def test_original_feature_builder_source_is_runtime_pinned_and_drift_fails_closed(tmp_path):
    from serie_a_v2_asof_feature_manifest import (
        FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA,
        _verify_original_feature_builder,
    )

    assert _verify_original_feature_builder() == FROZEN_FEATURE_BUILDER_GIT_BLOB_SHA
    drifted = tmp_path / "historical_football_signal_lab.py"
    drifted.write_text("# changed feature definitions\n", encoding="utf-8")
    with pytest.raises(ValueError, match="feature builder source drift"):
        _verify_original_feature_builder(drifted)

def test_online_manifest_matches_original_builder_after_frozen_30_match_truncation():
    """Exercise the exact rolling-window and venue semantics beyond the short fixture."""
    from historical_football_signal_lab import (
        FEATURE_SETS,
        add_difference_features,
        build_point_in_time_features,
    )

    rows = []
    start = pd.Timestamp("2025-08-01")
    for i in range(36):
        day = (start + pd.Timedelta(days=i)).strftime("%d/%m/%Y")
        alpha_home = i % 2 == 0
        beta_home = i % 3 == 0
        alpha_hg, alpha_ag = ((i % 4) + 1, i % 2) if alpha_home else (i % 2, (i % 4) + 1)
        beta_hg, beta_ag = ((i % 3) + 1, i % 2) if beta_home else (i % 2, (i % 3) + 1)
        rows.extend([
            {
                "Date": day,
                "HomeTeam": "Alpha" if alpha_home else f"Alpha Opponent {i}",
                "AwayTeam": f"Alpha Opponent {i}" if alpha_home else "Alpha",
                "FTHG": alpha_hg,
                "FTAG": alpha_ag,
                "FTR": "H" if alpha_hg > alpha_ag else ("A" if alpha_hg < alpha_ag else "D"),
                "HC": 2 + (i % 7),
                "AC": 1 + (i % 5),
                "HY": i % 4,
                "AY": (i + 1) % 4,
                "HR": i % 2,
                "AR": (i + 1) % 2,
            },
            {
                "Date": day,
                "HomeTeam": "Beta" if beta_home else f"Beta Opponent {i}",
                "AwayTeam": f"Beta Opponent {i}" if beta_home else "Beta",
                "FTHG": beta_hg,
                "FTAG": beta_ag,
                "FTR": "H" if beta_hg > beta_ag else ("A" if beta_hg < beta_ag else "D"),
                "HC": 1 + (i % 6),
                "AC": 2 + (i % 4),
                "HY": (i + 2) % 5,
                "AY": i % 5,
                "HR": (i + 1) % 2,
                "AR": i % 2,
            },
        ])

    prior = pd.DataFrame(rows)
    target = pd.DataFrame([{
        "Date": "13/10/2025",
        "HomeTeam": "Alpha",
        "AwayTeam": "Beta",
        "FTHG": 0,
        "FTAG": 0,
        "FTR": "D",
        "HC": 0,
        "AC": 0,
        "HY": 0,
        "AY": 0,
        "HR": 0,
        "AR": 0,
    }])
    original_rows = build_point_in_time_features(
        pd.concat([prior, target], ignore_index=True),
        "SERIE_A",
        "SYNTHETIC_30_MATCH_PARITY_ONLY",
    )
    original = add_difference_features(original_rows).iloc[-1]
    manifest_row = build_manifest(prior, [QUOTE])["feature_manifests"][0]
    manifest = manifest_row["features"]

    assert manifest_row["history_coverage"]["home"]["prior_matches_in_frozen_30_match_window"] == 30
    assert manifest_row["history_coverage"]["away"]["prior_matches_in_frozen_30_match_window"] == 30
    assert list(manifest) == list(FEATURE_SETS["ALL_FOOTBALL"])
    for feature in FEATURE_SETS["ALL_FOOTBALL"]:
        expected = original[feature]
        actual = manifest[feature]
        if pd.isna(expected):
            assert actual is None
        else:
            assert actual == pytest.approx(float(expected), abs=1e-12)



def test_asof_manifest_cli_is_retired_before_reading_any_input_files(monkeypatch):
    import sys
    import serie_a_v2_asof_feature_manifest as manifest

    monkeypatch.setattr(
        sys, "argv",
        [
            "serie_a_v2_asof_feature_manifest.py",
            "--existing-history-csv", "must-not-read.csv",
            "--saved-quotes-json", "must-not-read.json",
            "--manifest-json", "must-not-write.json",
            "--audit-json", "must-not-write-audit.json",
        ],
    )
    monkeypatch.setattr(
        manifest.pd, "read_csv",
        lambda *args, **kwargs: pytest.fail("retired CLI read a history file"),
    )
    with pytest.raises(RuntimeError, match="standalone as-of feature-manifest CLI is retired"):
        manifest.main()

@pytest.mark.parametrize(
    "bad_date",
    [
        "2026-10-10",
        "10/10/2025 12:00",
        "10/10/25 12:00",
        "2025-10-10T00:00:00Z",
        "31/02/2025",
        "1/02/2025",
        "01/2/2025",
        "1/2/25",
        "001/02/2025",
        "01/002/2025",
        20251010,
    ],
)
def test_history_rejects_non_date_only_or_noncanonical_date_values(bad_date):
    malformed = history()
    malformed["Date"] = malformed["Date"].astype(object)
    malformed.loc[0, "Date"] = bad_date

    with pytest.raises(
        ValueError,
        match="date-only DD/MM/YY or DD/MM/YYYY",
    ):
        build_manifest(malformed, [QUOTE])


def test_history_accepts_both_supported_football_data_date_only_year_widths():
    four_digit = history()
    two_digit = history()
    two_digit.loc[0, "Date"] = "10/10/25"

    four_digit_features = build_manifest(
        four_digit, [QUOTE]
    )["feature_manifests"][0]["features"]
    two_digit_features = build_manifest(
        two_digit, [QUOTE]
    )["feature_manifests"][0]["features"]

    assert two_digit_features == four_digit_features


@pytest.mark.parametrize(
    ("row_index", "wrong_result"),
    [(2, "H"), (2, "A"), (0, "D")],
)
def test_history_rejects_every_home_draw_away_result_mismatch(row_index, wrong_result):
    malformed = history()
    malformed.loc[row_index, "FTR"] = wrong_result

    with pytest.raises(ValueError, match="result does not match goals"):
        build_manifest(malformed, [QUOTE])


@pytest.mark.parametrize(
    "field",
    ["FTHG", "FTAG", "HC", "AC", "HY", "AY", "HR", "AR"],
)
@pytest.mark.parametrize("bad_value", [1.5, float("inf"), -1])
def test_history_rejects_non_integer_non_finite_or_negative_counts(field, bad_value):
    malformed = history()
    malformed[field] = malformed[field].astype("float64")
    malformed.loc[0, field] = bad_value

    with pytest.raises(ValueError, match="finite nonnegative integer count"):
        build_manifest(malformed, [QUOTE])


def test_history_rejects_team_reused_as_home_in_two_same_day_fixtures():
    base = history()
    extra = base.iloc[[0]].copy()
    extra["AwayTeam"] = "Epsilon"
    malformed = pd.concat([base, extra], ignore_index=True)

    with pytest.raises(ValueError, match="multiple fixtures on same date"):
        build_manifest(malformed, [QUOTE])


def test_history_rejects_team_reused_as_away_in_two_same_day_fixtures():
    base = history()
    extra = base.iloc[[0]].copy()
    extra["HomeTeam"] = "Epsilon"
    malformed = pd.concat([base, extra], ignore_index=True)

    with pytest.raises(ValueError, match="multiple fixtures on same date"):
        build_manifest(malformed, [QUOTE])


def test_history_rejects_same_day_team_collision_after_v2_alias_normalization():
    first = history().iloc[[0]].copy()
    first["HomeTeam"] = "Atalanta BC"
    first["AwayTeam"] = "Gamma"
    second = first.copy()
    second["HomeTeam"] = "Epsilon"
    second["AwayTeam"] = "Atalanta"
    malformed = pd.concat([first, second], ignore_index=True)

    with pytest.raises(ValueError, match="multiple fixtures on same date"):
        build_manifest(malformed, [QUOTE])


def test_history_allows_distinct_teams_to_play_on_the_same_date():
    base = history()
    extra = base.iloc[[0]].copy()
    extra["HomeTeam"] = "Epsilon"
    extra["AwayTeam"] = "Zeta"
    valid = pd.concat([base, extra], ignore_index=True)

    report = build_manifest(valid, [QUOTE])
    assert len(report["feature_manifests"]) == 1
    assert report["feature_count"] == 19
