"""Offline-only rights, coverage and frozen-contract checks for GOAL API audit."""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research" / "source_rights" / "goal_api_20261128.json"
CANDIDATE_PATH = ROOT / "research" / "models" / "market_anchor_v2_serie_a_frozen_candidate.json"
PROTOCOL_PATH = ROOT / "experiments" / "market_anchor_1x2_v2_protocol.json"
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "market-anchor-v2-goal-api-source-audit.yml"

FROZEN_SHA = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
PROTOCOL_BLOB_SHA1 = "65729e9639720e67624c1481190aa22ae606f151"
EXPECTED_FEATURES = [
    "diff_points_5",
    "diff_points_10",
    "diff_points_venue5",
    "diff_goals_for_5",
    "diff_goals_for_10",
    "diff_goals_against_5",
    "diff_goals_against_10",
    "diff_corners_for_5",
    "diff_corners_for_10",
    "diff_corners_against_5",
    "diff_corners_against_10",
    "diff_yellow_5",
    "diff_yellow_10",
    "diff_red_5",
    "diff_red_10",
    "diff_goals_for_venue5",
    "diff_goals_against_venue5",
    "diff_corners_for_venue5",
    "diff_corners_against_venue5",
]


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise AssertionError(f"{path.name} must contain a JSON object")
    return value


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(
        b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw
    ).hexdigest()


class GoalApiSourceAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = load_json(MANIFEST_PATH)

    def test_source_remains_hold_and_no_live_access_was_performed(self) -> None:
        self.assertEqual(
            self.manifest["decision"],
            "HOLD_INCOMPLETE_FEATURE_COVERAGE_AND_UPSTREAM_RIGHTS",
        )
        self.assertIs(self.manifest["integration_authorized"], False)
        self.assertIs(self.manifest["account_created"], False)
        self.assertIs(self.manifest["api_key_created"], False)
        self.assertEqual(self.manifest["provider_api_requests_made"], 0)
        self.assertEqual(self.manifest["source_downloads"], 0)
        self.assertIs(self.manifest["raw_archive_created"], False)
        self.assertIs(self.manifest["supabase_accessed"], False)
        self.assertEqual(self.manifest["supabase_writes"], 0)
        self.assertEqual(self.manifest["supabase_ddl"], 0)
        self.assertIs(self.manifest["feature_calculation_performed"], False)
        self.assertIs(self.manifest["inference_performed"], False)
        self.assertIs(self.manifest["training_performed"], False)
        self.assertIs(self.manifest["target_outcomes_read"], False)
        self.assertEqual(self.manifest["paid_provider_calls"], 0)
        self.assertEqual(self.manifest["paid_odds_calls"], 0)
        self.assertIs(self.manifest["production_pkl_changed"], False)
        self.assertIs(self.manifest["original_v2_contract_changed"], False)

    def test_free_plan_does_not_invent_a_quota_or_include_paid_odds(self) -> None:
        free = self.manifest["free_plan"]
        self.assertIs(free["free_plan_available"], True)
        self.assertIs(free["credit_card_required"], False)
        self.assertIs(free["same_endpoints_as_paid_claimed"], True)
        self.assertIs(free["lower_daily_allowance_claimed"], True)
        self.assertIs(free["exact_daily_request_limit_published"], False)
        self.assertIsNone(free["exact_daily_request_limit"])
        self.assertIs(free["odds_endpoints_require_paid_plan"], True)
        self.assertIs(free["predictions_endpoints_require_paid_plan"], True)
        self.assertEqual(free["free_websocket_concurrent_match_subscriptions"], 0)

    def test_serie_a_statistics_coverage_is_not_complete(self) -> None:
        coverage = self.manifest["serie_a_coverage"]
        self.assertEqual(coverage["total_matches"], 4736)
        self.assertEqual(coverage["finished_matches"], 4475)
        self.assertEqual(coverage["upcoming_matches"], 261)
        self.assertEqual(coverage["match_statistics_matches"], 1520)
        self.assertAlmostEqual(
            coverage["match_statistics_finished_coverage_fraction"],
            1520 / 4475,
            places=12,
        )
        self.assertAlmostEqual(
            coverage["match_statistics_finished_coverage_pct_rounded"],
            34.0,
            places=1,
        )
        self.assertIs(coverage["per_season_breakdown_published"], False)
        self.assertIs(coverage["per_field_coverage_published"], False)
        self.assertIs(
            coverage["current_2026_27_match_statistics_coverage_authenticated"],
            False,
        )

    def test_statistics_schema_does_not_prove_corner_feature_parity(self) -> None:
        schema = self.manifest["statistics_schema"]
        self.assertEqual(schema["endpoint"], "GET /fixtures/{id}/statistics")
        self.assertEqual(schema["statistic_row_fields"], ["type", "home", "away"])
        self.assertIs(schema["statistic_row_values_are_strings"], True)
        self.assertIs(schema["statistic_type_enum_published"], False)
        self.assertIs(schema["corner_kicks_documented"], False)
        self.assertIs(schema["shots_on_target_documented"], False)
        self.assertIs(schema["team_level_feature_semantics_verified"], False)
        self.assertEqual(schema["response_source_values"], ["cache", "database"])
        self.assertIs(schema["source_observed_timestamp_documented"], False)
        self.assertIs(schema["per_field_correction_timestamp_documented"], False)

    def test_rights_do_not_claim_underlying_or_model_permissions(self) -> None:
        rights = self.manifest["rights"]
        self.assertIs(rights["data_is_licensed_from_third_party_providers"], True)
        self.assertIs(rights["upstream_provider_identity_disclosed"], False)
        self.assertIs(rights["license_to_underlying_sports_data_granted"], False)
        self.assertIs(rights["user_responsible_for_own_authorizations"], True)
        self.assertIs(rights["commercial_rights_over_competitions_granted"], False)
        self.assertIs(rights["raw_feed_redistribution_permitted"], False)
        self.assertIs(rights["internal_model_training_explicitly_permitted"], False)
        self.assertIs(rights["internal_model_inference_explicitly_permitted"], False)
        self.assertIs(rights["private_raw_archive_retention_explicitly_permitted"], False)

    def test_provenance_does_not_claim_source_before_quote(self) -> None:
        provenance = self.manifest["provenance"]
        self.assertIs(provenance["fixture_updated_at_is_not_source_first_observed_time"], True)
        self.assertIs(provenance["api_source_observation_timestamp_documented"], False)
        self.assertIs(provenance["per_field_correction_timestamp_documented"], False)
        self.assertIs(provenance["raw_response_sha256_from_provider_documented"], False)
        self.assertIs(provenance["local_utc_receipt_time_required_for_any_future_authorized_test"], True)
        self.assertIs(provenance["raw_response_sha256_required_for_any_future_authorized_test"], True)
        self.assertIs(provenance["source_before_quote_proven"], False)
        self.assertIs(provenance["source_side_first_seen_or_correction_history_proven"], False)

    def test_original_candidate_and_protocol_are_unchanged(self) -> None:
        candidate = load_json(CANDIDATE_PATH)
        self.assertEqual(candidate["artifact_sha256"], FROZEN_SHA)
        self.assertEqual(candidate["features"], EXPECTED_FEATURES)
        self.assertEqual(len(candidate["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in candidate["weights"]))
        self.assertEqual(candidate["active_lambda"], 0.0)
        self.assertEqual(candidate["shadow_residual_lambda"], 1.0)
        self.assertIs(candidate["stability_gate_passed"], False)
        self.assertEqual(
            self.manifest["original_v2"]["candidate_sha256"], FROZEN_SHA
        )
        self.assertEqual(self.manifest["original_v2"]["features"], EXPECTED_FEATURES)
        self.assertEqual(self.manifest["original_v2"]["feature_count"], 19)
        self.assertEqual(self.manifest["original_v2"]["weight_matrix_shape"], [20, 2])
        self.assertEqual(self.manifest["original_v2"]["active_lambda"], 0)
        self.assertEqual(self.manifest["original_v2"]["shadow_residual_lambda"], 1)
        raw_protocol = PROTOCOL_PATH.read_bytes()
        self.assertEqual(git_blob_sha1(raw_protocol), PROTOCOL_BLOB_SHA1)
        protocol = json.loads(raw_protocol)
        gate = protocol["first_outcome_read_gate"]
        self.assertEqual(gate["completed_primary_events"], 30)
        self.assertIs(gate["outcome_read_before_gate"], False)
        self.assertIs(candidate["opened_2026_27_outcomes_used"], False)
        self.assertEqual(
            self.manifest["original_v2"]["eligible_completed_primary_forecasts_observed"],
            0,
        )
        self.assertIs(
            self.manifest["original_v2"]["outcome_read_gate_open"], False
        )

    def test_audit_workflow_is_offline_read_only_and_has_no_schedule_or_secrets(self) -> None:
        workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
        self.assertIn("permissions:\n  contents: read", workflow)
        self.assertIn(
            "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683",
            workflow,
        )
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn(
            "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065",
            workflow,
        )
        self.assertNotIn("schedule:", workflow)
        self.assertNotIn("secrets.", workflow)
        self.assertNotIn("SUPABASE", workflow)
        self.assertNotIn("GOAL_API", workflow)
        self.assertNotIn("goal-api.com", workflow)
        self.assertNotIn("The Odds API", workflow)
        self.assertNotIn("upload-artifact", workflow)
        self.assertNotIn("contents: write", workflow)
        self.assertIn("git diff --exit-code origin/main -- '*.pkl'", workflow)
        self.assertIn("python -m unittest discover", workflow)


if __name__ == "__main__":
    unittest.main()
