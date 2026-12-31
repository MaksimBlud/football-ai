"""Offline-only rights and frozen-contract checks for Soccer Data source audit."""
from __future__ import annotations

import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "research" / "source_rights" / "soccer_data_co_20261127.json"
CANDIDATE_PATH = ROOT / "research" / "models" / "market_anchor_v2_serie_a_frozen_candidate.json"
PROTOCOL_PATH = ROOT / "experiments" / "market_anchor_1x2_v2_protocol.json"
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "market-anchor-v2-soccer-data-source-audit.yml"

FROZEN_SHA = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"
PROTOCOL_BLOB_SHA1 = "65729e9639720e67624c1481190aa22ae606f151"


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise AssertionError(f"{path.name} must contain a JSON object")
    return value


def git_blob_sha1(raw: bytes) -> str:
    return hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest()


class SoccerDataSourceAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.manifest = load_json(MANIFEST_PATH)

    def test_source_remains_hold_and_no_live_access_was_performed(self) -> None:
        self.assertEqual(self.manifest["decision"], "HOLD_NO_INTEGRATION")
        self.assertIs(self.manifest["integration_authorized"], False)
        self.assertEqual(self.manifest["provider_api_requests_made"], 0)
        self.assertIs(self.manifest["api_key_created"], False)
        self.assertEqual(self.manifest["source_downloads"], 0)
        self.assertIs(self.manifest["raw_archive_created"], False)
        self.assertIs(self.manifest["supabase_accessed"], False)
        self.assertEqual(self.manifest["supabase_writes"], 0)
        self.assertEqual(self.manifest["supabase_ddl"], 0)
        self.assertIs(self.manifest["feature_calculation_performed"], False)
        self.assertIs(self.manifest["inference_performed"], False)
        self.assertIs(self.manifest["target_outcomes_read"], False)
        self.assertEqual(self.manifest["paid_provider_calls"], 0)
        self.assertEqual(self.manifest["paid_odds_calls"], 0)
        self.assertIs(self.manifest["production_pkl_changed"], False)
        original = self.manifest["original_v2"]
        self.assertEqual(original["outcome_read_gate_required_completed_primary_events"], 30)
        self.assertEqual(original["eligible_completed_primary_forecasts_observed"], 0)
        self.assertIs(original["outcome_read_gate_open"], False)
        self.assertIs(original["outcome_read_before_gate"], False)

    def test_free_plan_scope_and_quota_are_not_misrepresented(self) -> None:
        free = self.manifest["free_plan"]
        self.assertEqual(free["price_usd_per_month"], 0)
        self.assertIs(free["free_plan_exists_in_terms"], True)
        self.assertIs(free["new_account_starts_free_in_terms"], True)
        self.assertIs(free["pricing_page_lists_free_plan"], False)
        self.assertIs(free["about_faq_says_no_free_plan"], True)
        self.assertIs(free["free_plan_feature_entitlement_documented"], False)
        self.assertIsNone(free["requests_per_day"])
        self.assertIsNone(free["requests_per_day_before_email_confirmation"])
        self.assertIsNone(free["requests_per_day_after_email_confirmation"])
        self.assertIs(free["requests_per_day_documented_in_current_pricing"], False)
        self.assertIs(free["requests_per_day_documented_in_current_terms"], False)
        self.assertIs(free["previous_50_request_claim_currently_corroborated"], False)
        self.assertIsNone(free["history_scope"])
        self.assertIs(free["history_scope_documented"], False)
        self.assertEqual(free["fields"], [])
        self.assertIs(free["all_stats_endpoints_claimed_for_all_plans"], False)
        self.assertIs(free["stats_endpoints_available_on_listed_paid_plans"], True)
        self.assertIs(free["free_stats_access_implied_by_pricing"], False)
        self.assertIs(free["free_stats_access_authenticated"], False)
        self.assertIsNone(free["per_match_team_statistics"])
        self.assertIsNone(free["corner_kicks"])
        self.assertIsNone(free["yellow_cards"])
        self.assertIsNone(free["red_cards"])
        self.assertIs(free["bookmaker_odds"], False)
        self.assertIsNone(free["paid_keys_add_match_statistics"])
        self.assertIs(free["paid_keys_add_closing_odds"], True)
        self.assertIs(free["coverage_endpoint_available_all_plans"], False)
        self.assertIs(free["coverage_endpoint_available_on_listed_paid_plans"], True)
        self.assertIs(free["potentially_complete_frozen_v2_feature_set_if_coverage_sufficient"], False)
        self.assertIs(free["actual_frozen_v2_feature_coverage_verified"], False)
        self.assertEqual(free["current_season_cache_minutes"], 5)
        self.assertIs(free["pre_match_odds_available"], False)
        self.assertIs(free["live_odds_available"], False)
        self.assertIs(free["serie_a_2026_27_field_coverage_authenticated"], False)
        self.assertIs(free["per_match_stats_endpoint"], True)
        self.assertIsNone(free["per_match_stats_free_access"])
        self.assertIs(free["bulk_match_stats_endpoint_documented"], False)

    def test_football_charts_fields_are_not_contaminated_into_soccer_data_manifest(self) -> None:
        free = self.manifest["free_plan"]
        self.assertNotIn("public_model_probabilities", free.get("fields", []))
        self.assertNotIn("current_and_previous", free.get("seasons"))
        self.assertNotIn("requests_per_day_before_email_confirmation", free)
        self.assertNotIn("requests_per_day_after_email_confirmation", free)
        self.assertEqual(free.get("fields"), [])
        self.assertIsNone(free.get("seasons"))
        self.assertIsNone(free.get("requests_per_day_before_email_confirmation"))
        self.assertIsNone(free.get("requests_per_day_after_email_confirmation"))

    def test_legacy_soccerdataapi_is_separate_from_soccer_data_co(self) -> None:
        legacy = self.manifest["legacy_service_separation"]
        self.assertEqual(legacy["domain"], "soccerdataapi.com")
        self.assertEqual(legacy["operator_in_legacy_terms"], "Sports API LLC d/b/a Soccerdata API")
        self.assertEqual(legacy["legacy_terms_effective_and_updated"], "2023-09-01")
        self.assertEqual(legacy["legacy_free_requests_per_day_claim"], 75)
        self.assertEqual(legacy["legacy_historical_data_claim"], "up to 7 years")
        self.assertEqual(legacy["current_migration_notice"], "SoccerdataAPI has moved to StatPal API")
        self.assertEqual(legacy["existing_customer_access_cutoff"], "2027-01-01")
        self.assertEqual(legacy["statpal_domain"], "statpal.io")
        self.assertIs(legacy["relationship_to_soccer_data_co_verified"], False)
        self.assertIs(legacy["legacy_rights_or_quota_transfer_to_soccer_data_co"], False)

    def test_rights_do_not_claim_unverified_model_or_retention_permission(self) -> None:
        rights = self.manifest["rights"]
        self.assertIs(rights["upstream_provider_identity_disclosed"], False)
        self.assertIs(rights["upstream_rights_confirmed"], False)
        self.assertIs(rights["cache_and_store_permitted_while_account_and_plan_active"], True)
        self.assertIs(rights["publish_derived_model_outputs_permitted_while_active"], True)
        self.assertIs(rights["terms_explicitly_mention_model_outputs"], True)
        self.assertIs(rights["official_blog_explicitly_mentions_machine_learning"], True)
        self.assertIs(rights["model_training_explicitly_permitted_by_terms_text"], False)
        self.assertIs(rights["machine_learning_use_claimed_in_official_blog"], True)
        self.assertIs(rights["raw_feed_redistribution_permitted"], False)
        self.assertIs(rights["license_ends_when_account_or_terms_end"], True)
        self.assertIs(rights["retention_after_paid_plan_end_while_account_open_permitted"], True)
        self.assertIs(rights["retention_after_account_termination_permitted"], False)
        self.assertIs(rights["upstream_provider_identity_disclosed"], False)
        self.assertIs(rights["upstream_rights_confirmed"], False)
        self.assertIs(rights["private_archive_scope_explicitly_documented"], True)

    def test_documented_fields_are_not_mistaken_for_frozen_feature_parity(self) -> None:
        fields = self.manifest["documented_stats_fields"]
        self.assertIs(fields["corner_kicks"], True)
        self.assertIs(fields["yellow_cards"], True)
        self.assertIs(fields["red_cards"], True)
        self.assertIs(fields["exact_frozen_v2_semantics_verified"], False)
        self.assertIs(fields["per_field_coverage_verified"], False)

    def test_source_before_quote_requires_local_receipt_and_raw_sha(self) -> None:
        provenance = self.manifest["provenance"]
        self.assertIs(provenance["api_source_observation_timestamp_documented"], False)
        self.assertIs(provenance["per_field_correction_timestamp_documented"], False)
        self.assertIs(provenance["local_utc_receipt_time_required"], True)
        self.assertIs(provenance["raw_response_sha256_required"], True)
        self.assertIs(provenance["source_before_quote_proven"], False)
        self.assertIs(provenance["source_before_quote_can_be_proven_by_future_local_capture"], True)
        self.assertIs(provenance["source_side_first_seen_or_correction_history_proven"], False)

    def test_original_candidate_and_protocol_are_unchanged(self) -> None:
        candidate = load_json(CANDIDATE_PATH)
        self.assertEqual(candidate["artifact_sha256"], FROZEN_SHA)
        self.assertEqual(len(candidate["features"]), 19)
        self.assertEqual(len(candidate["weights"]), 20)
        self.assertTrue(all(len(row) == 2 for row in candidate["weights"]))
        self.assertEqual(candidate["active_lambda"], 0.0)
        self.assertEqual(candidate["shadow_residual_lambda"], 1.0)
        self.assertIs(candidate["stability_gate_passed"], False)
        raw_protocol = PROTOCOL_PATH.read_bytes()
        self.assertEqual(git_blob_sha1(raw_protocol), PROTOCOL_BLOB_SHA1)
        protocol = json.loads(raw_protocol)
        self.assertEqual(protocol["first_outcome_read_gate"]["completed_primary_events"], 30)
        self.assertIs(protocol["first_outcome_read_gate"]["outcome_read_before_gate"], False)
        self.assertIs(candidate["opened_2026_27_outcomes_used"], False)
        self.assertEqual(self.manifest["original_v2"]["candidate_sha256"], FROZEN_SHA)
        self.assertEqual(self.manifest["original_v2"]["feature_count"], 19)
        self.assertEqual(self.manifest["original_v2"]["weight_matrix_shape"], [20, 2])
        self.assertEqual(self.manifest["original_v2"]["active_lambda"], 0)
        self.assertEqual(self.manifest["original_v2"]["shadow_residual_lambda"], 1)

    def test_audit_workflow_is_offline_read_only_and_has_no_schedule_or_secrets(self) -> None:
        workflow = WORKFLOW_PATH.read_text(encoding="utf-8")
        self.assertIn("permissions:\n  contents: read", workflow)
        self.assertIn("actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683", workflow)
        self.assertIn("persist-credentials: false", workflow)
        self.assertIn("actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065", workflow)
        self.assertNotIn("schedule:", workflow)
        self.assertNotIn("secrets.", workflow)
        self.assertNotIn("SUPABASE", workflow)
        self.assertNotIn("The Odds API", workflow)
        self.assertNotIn("upload-artifact", workflow)
        self.assertIn("python -m unittest discover", workflow)


if __name__ == "__main__":
    unittest.main()
