from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
SQL_PATH = ROOT / "research" / "sql" / "v2_current_form_source_metadata_audit.sql"
REPORT_PATH = ROOT / "research" / "V2_CURRENT_FORM_SOURCE_METADATA_PROVENANCE_AUDIT_20261214.md"
WORKFLOW_PATH = ROOT / ".github" / "workflows" / "v2-current-form-source-metadata-audit.yml"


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
            self.assertRegex(statement, r"(?is)^SELECT\b")
            without_literals = re.sub(r"'(?:''|[^'])*'", "''", statement)
            self.assertNotRegex(
                without_literals,
                r"(?i)\b(?:INSERT|UPDATE|DELETE|TRUNCATE|ALTER|CREATE|DROP|GRANT|REVOKE|CALL|DO|COPY)\b",
            )

    def test_live_row_query_is_limited_to_identity_and_provenance_fields(self):
        source = SQL_PATH.read_text(encoding="utf-8").lower()
        executable = re.sub(r"(?m)^\\s*--.*$", "", source)
        self.assertIn("from public.league_finished_results", executable)
        self.assertIn("count(distinct (match_date, home_team, away_team))", executable)
        self.assertIn("source_updated_at_utc", executable)
        self.assertIn("persisted_at_utc", executable)
        for forbidden in ("home_goals", "away_goals", "home_score", "away_score", "result", "odds", "probability"):
            self.assertNotRegex(executable, rf"(?<![a-z0-9_]){re.escape(forbidden)}(?![a-z0-9_])")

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
        self.assertIn("'match_date'", source)
        self.assertIn("'home_team'", source)
        self.assertIn("'away_team'", source)
        self.assertIn("'source_updated_at_utc'", source)
        self.assertIn("'persisted_at_utc'", source)

    def test_report_preserves_the_provenance_and_human_remediation_boundary(self):
        report = REPORT_PATH.read_text(encoding="utf-8").lower()
        for phrase in (
            "143",
            "132 / 143",
            "143 / 143",
            "not an immutable first-persistence attestation",
            "truncate is not governed by row-level policies",
            "no supabase writes or ddl",
            "no protected 2026/27 outcome read",
            "evaluation gate remains closed",
        ):
            self.assertIn(phrase, report)

    def test_workflow_is_pr_only_offline_and_secret_free(self):
        workflow = WORKFLOW_PATH.read_text(encoding="utf-8").lower()
        self.assertIn("pull_request:", workflow)
        self.assertIn("branches:", workflow)
        self.assertIn("- main", workflow)
        self.assertNotIn("schedule:", workflow)
        self.assertNotIn("workflow_dispatch:", workflow)
        self.assertNotIn("push:", workflow)
        self.assertNotIn("supabase_url", workflow)
        self.assertNotIn("supabase_key", workflow)
        self.assertNotIn("the odds api", workflow)
        self.assertIn("actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683", workflow)
        self.assertIn("actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065", workflow)
        self.assertIn("python -m unittest discover", workflow)


if __name__ == "__main__":
    unittest.main()
