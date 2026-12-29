from __future__ import annotations

import ast
import json
from pathlib import Path
import tempfile
import unittest

import serie_a_v2_strikerapi_at_time_quote_capture as at_time
import serie_a_v2_strikerapi_list_games_capture as list_games
import serie_a_v2_strikerapi_private_capture as private_capture
import serie_a_v2_strikerapi_rights_gate as gate
import serie_a_v2_strikerapi_target_quote_capture as target_quote


def manifest(*, decision="ALLOW", source=True, frozen=True, training=True):
    return {
        "schema_version": "MARKET_ANCHOR_V2_SOURCE_CANDIDATE_V1",
        "provider": "StrikerAPI",
        "decision": decision,
        "source_capture_allowed": source,
        "frozen_inference_allowed": frozen,
        "project_model_training_allowed": training,
        "license": {
            "project_specific_upstream_rights_clearance": True,
            "terms_explicitly_allow_research": True,
            "terms_explicitly_allow_model_training": True,
            "terms_explicitly_allow_storage_while_account_active": True,
            "raw_data_dataset_feed_or_api_redistribution": "PROHIBITED",
            "raw_odds_bulk_redistribution": "PROHIBITED",
        },
        "source_time": {
            "local_received_at_utc_required": True,
            "exact_raw_response_sha256_required": True,
            "immutable_private_archive_required": True,
            "source_artifact_created_at_utc_required": True,
            "source_workflow_completed_at_utc_required": True,
            "quote_snapshot_time_utc_required": True,
            "strict_source_before_quote_required": True,
            "strict_point_in_time_odds_require_nonnull_captured_at": True,
            "strict_point_in_time_odds_require_minutes_before_scheduled_start_gt_zero": True,
            "get_line_at_time_prices_contract_consistent": True,
            "get_line_at_time_live_response_verified": True,
        },
        "credit_budget": {
            "paid_topups_or_paid_plan_allowed": False,
        },
        "endpoint_selection": {
            "selected_match_detail_endpoint": "POST /v1/get_game",
            "required_match_index_endpoint": "POST /v1/list_games",
            "selected_quote_endpoint": "POST /v1/get_line_at_time",
        },
        "coverage": {
            "per_fixture_team_stats_completeness_confirmed": True,
            "per_field_null_rate_for_2026_27_confirmed": True,
            "second_yellow_card_accounting_confirmed": True,
            "red_card_count_semantics_confirmed": True,
        },
    }


def encoded(document):
    return json.dumps(
        document,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")


class CountingSession:
    def __init__(self):
        self.posts = 0

    def post(self, *args, **kwargs):
        self.posts += 1
        raise AssertionError("provider HTTP call must remain blocked in this test")


class StrikerApiRightsGateTests(unittest.TestCase):
    def validate(self, document, *, endpoint, purpose):
        raw = encoded(document)
        return gate.validate_strikerapi_rights_manifest_bytes(
            raw,
            endpoint_path=endpoint,
            purpose=purpose,
            expected_git_blob_sha1=gate.git_blob_sha1(raw),
        )

    def test_git_blob_sha_uses_git_object_header(self):
        raw = b"{}"
        self.assertEqual(gate.git_blob_sha1(raw), "9e26dfeeb6e641a33dae4961196235bdb965b21b")
        self.assertEqual(len(gate.git_blob_sha1(raw)), 40)

    def test_source_only_clearance_allows_only_the_two_reviewed_source_endpoints(self):
        document = manifest(
            decision="ALLOW_SOURCE_ONLY",
            source=True,
            frozen=False,
            training=False,
        )
        result = self.validate(document, endpoint="POST /v1/get_game", purpose="source")
        self.assertEqual(result["purpose"], "source")
        self.assertEqual(result["endpoint_path"], "POST /v1/get_game")
        self.assertEqual(
            self.validate(document, endpoint="POST /v1/list_games", purpose="source")["decision"],
            "ALLOW_SOURCE_ONLY",
        )
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "not ALLOW"):
            self.validate(document, endpoint="POST /v1/get_line_at_time", purpose="quote")

    def test_full_quote_clearance_requires_exact_at_time_endpoint_and_complete_evidence(self):
        document = manifest()
        result = self.validate(document, endpoint="POST /v1/get_line_at_time", purpose="quote")
        self.assertEqual(result["decision"], "ALLOW")
        self.assertEqual(result["manifest_git_blob_sha1"], gate.git_blob_sha1(encoded(document)))

    def test_legacy_get_line_movement_is_not_an_authorized_quote_endpoint(self):
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "only the explicitly reviewed"):
            self.validate(manifest(), endpoint="POST /v1/get_line_movement", purpose="quote")

    def test_missing_upstream_rights_clearance_blocks_source_capture(self):
        document = manifest(decision="ALLOW_SOURCE_ONLY", frozen=False, training=False)
        document["license"]["project_specific_upstream_rights_clearance"] = False
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "upstream rights clearance"):
            self.validate(document, endpoint="POST /v1/get_game", purpose="source")

    def test_paid_plan_or_top_up_authorization_is_never_accepted(self):
        document = manifest(decision="ALLOW_SOURCE_ONLY", frozen=False, training=False)
        document["credit_budget"]["paid_topups_or_paid_plan_allowed"] = True
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "paid StrikerAPI"):
            self.validate(document, endpoint="POST /v1/get_game", purpose="source")

    def test_quote_requires_all_original_nineteen_feature_source_semantics(self):
        document = manifest()
        document["coverage"]["second_yellow_card_accounting_confirmed"] = False
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "second_yellow_card"):
            self.validate(document, endpoint="POST /v1/get_line_at_time", purpose="quote")

    def test_quote_requires_consistent_at_time_wire_contract(self):
        document = manifest()
        document["source_time"]["get_line_at_time_prices_contract_consistent"] = False
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "prices_contract_consistent"):
            self.validate(document, endpoint="POST /v1/get_line_at_time", purpose="quote")

    def test_quote_requires_each_point_in_time_attestation_flag(self):
        required_flags = (
            "strict_point_in_time_odds_require_nonnull_captured_at",
            "strict_point_in_time_odds_require_minutes_before_scheduled_start_gt_zero",
            "get_line_at_time_prices_contract_consistent",
            "get_line_at_time_live_response_verified",
        )
        for key in required_flags:
            with self.subTest(key=key):
                document = manifest()
                document["source_time"][key] = False
                with self.assertRaisesRegex(gate.StrikerApiRightsGateError, key):
                    self.validate(
                        document,
                        endpoint="POST /v1/get_line_at_time",
                        purpose="quote",
                    )

    def test_hold_manifest_is_rejected_even_when_its_own_sha_is_correct(self):
        document = manifest(
            decision="HOLD_PER_FIXTURE_COMPLETENESS_CARD_SEMANTICS_AND_POINT_IN_TIME_UNVERIFIED",
            source=False,
            frozen=False,
            training=False,
        )
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "decision is not allowed"):
            self.validate(document, endpoint="POST /v1/get_game", purpose="source")

    def test_changed_manifest_is_rejected_by_pinned_git_blob_sha(self):
        raw = encoded(manifest())
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "SHA-1 mismatch"):
            gate.validate_strikerapi_rights_manifest_bytes(
                raw,
                endpoint_path="POST /v1/get_game",
                purpose="source",
                expected_git_blob_sha1="0" * 40,
            )

    def test_duplicate_json_keys_are_rejected(self):
        raw = b'{"schema_version":"MARKET_ANCHOR_V2_SOURCE_CANDIDATE_V1","schema_version":"tampered"}'
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "strict UTF-8 JSON"):
            gate.validate_strikerapi_rights_manifest_bytes(
                raw,
                endpoint_path="POST /v1/get_game",
                purpose="source",
                expected_git_blob_sha1=gate.git_blob_sha1(raw),
            )

    def test_non_finite_json_values_are_rejected(self):
        raw = b'{"value":NaN}'
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "strict UTF-8 JSON"):
            gate.validate_strikerapi_rights_manifest_bytes(
                raw,
                endpoint_path="POST /v1/get_game",
                purpose="source",
                expected_git_blob_sha1=gate.git_blob_sha1(raw),
            )

    def test_runtime_manifest_is_missing_and_default_gate_fails_closed(self):
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "manifest is missing"):
            gate.require_strikerapi_source_capture_authorized("POST /v1/get_game")
        with self.assertRaisesRegex(gate.StrikerApiRightsGateError, "manifest is missing"):
            gate.require_strikerapi_quote_capture_authorized("POST /v1/get_line_at_time")

    def test_all_provider_capture_entrypoints_block_before_any_http_post(self):
        session = CountingSession()
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaisesRegex(private_capture.PrivateCaptureError, "rights gate denied"):
                private_capture.capture_strikerapi_prequote_batch(
                    [],
                    expected_games={},
                    api_key="test-key",
                    private_dir=temp,
                    session=session,
                )
            with self.assertRaisesRegex(target_quote.TargetQuoteCaptureError, "rights gate denied"):
                target_quote.capture_strikerapi_target_quote(
                    "missing-source-bundle",
                    "target-game",
                    api_key="test-key",
                    private_dir=temp,
                    session=session,
                )
            with self.assertRaisesRegex(at_time.AtTimeQuoteError, "rights gate denied"):
                at_time.capture_strikerapi_at_time_market_quote(
                    "target-game",
                    at_utc="2026-12-29T10:00:00Z",
                    target_kickoff_utc="2026-12-29T18:00:00Z",
                    expected_home_abbrev="HOM",
                    expected_away_abbrev="AWY",
                    source_archive_bytes=b"source",
                    expected_source_archive_sha256="0" * 64,
                    source_archive_captured_at_utc="2026-12-29T09:00:00Z",
                    api_key="test-key",
                    private_dir=temp,
                    session=session,
                )
            with self.assertRaisesRegex(list_games.ListGamesCaptureError, "rights gate denied"):
                list_games.capture_strikerapi_list_games_schedule(
                    "missing-source-bundle",
                    "target-game",
                    source_witness_comment_id=1,
                    github_token="test-token",
                    github_session=object(),
                    repository="MaksimBlud/football-ai",
                    issue_number=1,
                    expected_author="MaksimBlud",
                    api_key="test-key",
                    private_dir=temp,
                    session=session,
                )
        self.assertEqual(session.posts, 0)


if __name__ == "__main__":
    unittest.main()


class StrikerApiProviderClientInventoryTests(unittest.TestCase):
    def test_every_direct_provider_post_is_in_the_closed_guarded_inventory(self):
        root = Path(__file__).resolve().parents[1]
        expected = {
            "serie_a_v2_strikerapi_private_capture.py": "require_strikerapi_source_capture_authorized",
            "serie_a_v2_strikerapi_list_games_capture.py": "require_strikerapi_source_capture_authorized",
            "serie_a_v2_strikerapi_at_time_quote_capture.py": "require_strikerapi_quote_capture_authorized",
            "serie_a_v2_strikerapi_target_quote_capture.py": "require_strikerapi_quote_capture_authorized",
        }
        provider_files = {
            path.name: path.read_text(encoding="utf-8")
            for path in root.glob("serie_a_v2_strikerapi_*.py")
            if "https://mcp.strikerapi.com/v1/" in path.read_text(encoding="utf-8")
        }
        self.assertEqual(set(provider_files), set(expected))

        class PostVisitor(ast.NodeVisitor):
            def __init__(self):
                self.functions = []
                self.posts = []

            def visit_FunctionDef(self, node):
                self.functions.append(node)
                self.generic_visit(node)
                self.functions.pop()

            visit_AsyncFunctionDef = visit_FunctionDef

            def visit_Call(self, node):
                if isinstance(node.func, ast.Attribute) and node.func.attr == "post":
                    owner = self.functions[-1] if self.functions else None
                    self.posts.append((owner, node.lineno))
                self.generic_visit(node)

        def walk_scope(node, *, root_scope=False):
            if not root_scope and isinstance(
                node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)
            ):
                return
            yield node
            for child in ast.iter_child_nodes(node):
                yield from walk_scope(child)

        for filename, source in provider_files.items():
            visitor = PostVisitor()
            visitor.visit(ast.parse(source, filename=filename))
            self.assertTrue(visitor.posts, f"{filename} declares a provider URL but no auditable POST")
            expected_gate = expected[filename]
            for owner, post_line in visitor.posts:
                self.assertIsNotNone(owner, f"{filename}:{post_line} provider POST is outside a function")
                gate_lines = [
                    node.lineno
                    for node in walk_scope(owner, root_scope=True)
                    if isinstance(node, ast.Call)
                    and isinstance(node.func, ast.Name)
                    and node.func.id == expected_gate
                ]
                self.assertTrue(
                    any(gate_line < post_line for gate_line in gate_lines),
                    f"{filename}:{post_line} has no earlier {expected_gate} call in the same function",
                )
