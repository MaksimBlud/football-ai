from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
SQL_PATH = ROOT / "research" / "sql" / "v2_odds_snapshot_integrity_audit.sql"
REPORT_PATH = ROOT / "research" / "V2_ODDS_SNAPSHOT_STORAGE_INTEGRITY_AUDIT_20261214.md"


def _sql_statements():
    source = SQL_PATH.read_text(encoding="utf-8")
    source = re.sub(r"/\*.*?\*/", "", source, flags=re.DOTALL)
    source = re.sub(r"(?m)^\s*--.*$", "", source)
    return [part.strip() for part in source.split(";") if part.strip()]


def test_audit_sql_contains_only_select_statements():
    statements = _sql_statements()
    assert len(statements) == 6
    for statement in statements:
        assert re.match(r"^SELECT\b", statement, flags=re.IGNORECASE)
        without_literals = re.sub(r"'(?:''|[^'])*'", "''", statement)
        assert not re.search(
            r"\b(?:INSERT|UPDATE|DELETE|TRUNCATE|ALTER|CREATE|DROP|GRANT|REVOKE|CALL|DO|COPY)\b",
            without_literals,
            flags=re.IGNORECASE,
        )


def test_audit_queries_catalog_metadata_not_odds_rows():
    source = SQL_PATH.read_text(encoding="utf-8").lower()
    assert "c.relname = 'odds_snapshots'" in source
    assert "n.nspname = 'public'" in source
    assert "pg_class" in source
    assert "pg_policies" in source
    assert "pg_trigger" in source
    assert "information_schema.role_table_grants" in source
    assert "information_schema.columns" in source
    assert "pg_roles" in source
    assert "rolbypassrls" in source
    assert "has_table_privilege" in source
    assert "from public.odds_snapshots" not in source


def test_audit_explicitly_checks_the_risk_relevant_privileges():
    source = SQL_PATH.read_text(encoding="utf-8").lower()
    for privilege in ("select", "insert", "update", "delete", "truncate", "trigger"):
        assert f"'{privilege}'" in source
    assert "'authenticated'" in source
    assert "'anon'" in source


def test_column_inventory_is_not_narrowed_to_time_fields():
    source = SQL_PATH.read_text(encoding="utf-8").lower()
    assert "order by ordinal_position" in source
    assert "and column_name in" not in source


def test_report_preserves_the_human_only_remediation_boundary():
    report = REPORT_PATH.read_text(encoding="utf-8").lower()
    assert "no supabase writes, ddl" in report
    assert "authenticated_truncate=true" in report
    assert "does **not** prove" in report
    assert "owner-reviewed" in report


def test_december_20_followup_records_only_pre_match_metadata_and_current_privileges():
    report = REPORT_PATH.read_text(encoding="utf-8").lower()
    for phrase in (
        "2026-12-20 fresh select-only confirmation",
        "625",
        "63",
        "620",
        "snapshot_time_utc >= commence_time_utc",
        "created_at >= commence_time_utc",
        "created_at <= snapshot_time_utc",
        "future events with a strict pre-kickoff quote",
        "2026-10-13 14:48:53.157404 utc",
        "authenticated",
        "truncate",
        "anon",
        "no non-internal trigger",
        "source_run_id",
        "source_artifact_id",
        "source_sha256",
        "no supabase writes or ddl",
        "no odds values or protected outcomes read",
    ):
        assert phrase in report



def test_role_bypass_audit_distinguishes_authenticated_grants_from_service_role():
    source = SQL_PATH.read_text(encoding="utf-8").lower()
    assert "role.rolname in ('anon', 'authenticated', 'service_role', 'postgres')" in source
    assert "role.rolbypassrls as role_bypasses_rls" in source
    report = REPORT_PATH.read_text(encoding="utf-8").lower()
    assert "role-bypass clarification" in report
    assert "no `authenticated` policy exists" in report
    assert "ordinary authenticated postgrest request" in report
    assert "service_role" in report
    assert "supabase_key" in report
    assert "does not claim which database role that secret represents" in report
    assert "no row was changed" in report
