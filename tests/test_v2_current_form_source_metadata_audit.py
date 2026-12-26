from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SQL_PATH = ROOT / "research" / "sql" / "v2_current_form_source_metadata_audit.sql"
REPORT_PATH = ROOT / "research" / "V2_CURRENT_FORM_SOURCE_METADATA_PROVENANCE_AUDIT_20261214.md"
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "research-pr-validation.yml"


def sql_statements():
    source = SQL_PATH.read_text(encoding="utf-8")
    source = re.sub(r"/\*.*?\*/", "", source, flags=re.DOTALL)
    source = re.sub(r"(?m)^\s*--.*$", "", source)
    return [part.strip() for part in source.split(";") if part.strip()]


class CurrentFormSourceMetadataAuditTests(unittest.TestCase):
    def test_sql_contains_only_select_statements(self):
        statements = sql_statements()
        self.assertEqual(len(statements), 6)
        for statement in statements:
            self.assertRegex(statement, r"(?is)^(?:SELECT|WITH)\b")
            without_literals = re.sub(r"'(?:''|[^'])*'", "''", statement)
            self.assertNotRegex(
                without_literals,
                r"(?i)\b(?:INSERT|UPDATE|DELETE|TRUNCATE|ALTER|CREATE|DROP|GRANT|REVOKE|CALL|DO|COPY)\b",
            )

    def test_live_row_query_is_limited_to_identity_and_provenance_fields(self):
        source = SQL_PATH.read_text(encoding="utf-8").lower()
        executable = re.sub(r"(?m)^\s*--.*$", "", source)
        self.assertIn("from public.league_finished_results", executable)
        self.assertIn("count(distinct (match_date, home_team, away_team))", executable)
        self.assertIn("source_updated_at_utc", executable)
        self.assertIn("persisted_at_utc", executable)
        for forbidden in ("home_goals", "away_goals", "home_score", "away_score", "result", "odds", "probability"):
            self.assertNotRegex(executable, rf"(?<![a-z0-9_]){re.escape(forbidden)}(?![a-z0-9_])")

    def test_canonical_identity_reconciliation_uses_v2_alias_and_sha256(self):
        source = SQL_PATH.read_text(encoding="utf-8").lower()
        self.assertIn("atalanta bc", source)
        self.assertIn("canonical_unique_fixture_identities", source)
        self.assertIn("alias_duplicate_rows", source)
        self.assertIn("canonical_identity_sha256", source)
        self.assertIn("digest(convert_to", source)
        self.assertIn("'sha256'", source)

    def test_catalog_audit_checks_rls_grants_policies_and_immutability(self):
        source = SQL_PATH.read_text(encoding="utf-8").lower()
        for token in (
            "pg_class",
            "relrowsecurity",
            "relforcerowsecurity",
            "has_table_privilege",
            "information_schema.role_table_grants",
            "pg_policies",
            "pg_trigger",
            "not t.tgisinternal",
        ):
            self.assertIn(token, source)
        for privilege in ("select", "insert", "update", "delete", "truncate", "trigger"):
            self.assertIn(f"'{privilege}'", source)

    def test_column_inventory_is_restricted_to_identity_and_source_metadata(self):
        source = SQL_PATH.read_text(encoding="utf-8").lower()
        self.assertIn("and column_name in", source)
        for column in ("match_date", "home_team", "away_team", "source_updated_at_utc", "persisted_at_utc"):
            self.assertIn(f"'{column}'", source)

    def test_report_preserves_the_provenance_and_human_remediation_boundary(self):
        report = REPORT_PATH.read_text(encoding="utf-8").lower()
        for phrase in (
            "143",
            "140",
            "132 / 143",
            "143 / 143",
            "exact 140/140 source identity reconciliation",
            "alias duplication, not a missing source-fixture set",
            "075b15c8d5b24a0284c65d0e70dcea1e228deee5e2afc367827167520e5b45a1",
            "do not treat the current value as an immutable first-persistence attestation",
            "truncate is not governed by row-level policies",
            "no supabase writes or ddl",
            "no protected 2026/27 outcome was read or scored",
            "evaluation gate remains closed",
        ):
            self.assertIn(phrase, report)

    def test_2026_12_26_followup_is_identity_only_and_keeps_gates_separate(self):
        report = REPORT_PATH.read_text(encoding="utf-8").lower()
        for phrase in (
            "2026-12-26 fresh select-only follow-up",
            "163",
            "canonical unique fixture identities after the existing v2-local atalanta alias | 160",
            "152 / 163",
            "163 / 163",
            "50e789773e7872d9288ab2c205aae9ba70fa0eb6df77cdd660c2fc9b8e23b6da",
            "artifact bytes were not downloaded or opened",
            "matching row counts do not prove matching fixture identities",
            "feature-input gate has 160 completed primary events",
            "separate 30-eligible-prospective-forecast target-outcome evaluation gate, which remains closed",
        ):
            self.assertIn(phrase, report)

    def test_existing_research_validation_runs_the_audit_offline(self):
        workflow = WORKFLOW_PATH.read_text(encoding="utf-8").lower()
        self.assertIn("pull_request:", workflow)
        self.assertIn("branches:", workflow)
        self.assertIn("- main", workflow)
        self.assertNotIn("schedule:", workflow)
        self.assertNotIn("secrets.supabase_url", workflow)
        self.assertNotIn("secrets.supabase_key", workflow)
        self.assertIn("supabase_url: https://example.supabase.co", workflow)
        self.assertIn("supabase_key: research-pr-validation-placeholder", workflow)
        self.assertIn("run v2 current-form source metadata audit tests", workflow)
        self.assertIn("python -m unittest discover", workflow)


if __name__ == "__main__":
    unittest.main()
