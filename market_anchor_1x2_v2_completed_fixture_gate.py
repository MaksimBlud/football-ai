"""Read-only builder for the frozen V2 completed-fixture identity attestation.

This adapter queries only match_date/home_team/away_team. It never selects or
returns target outcomes. The pure prospective evaluator remains database-free;
callers can pass this result to it after collecting eligible forecast records.
"""
from __future__ import annotations

from datetime import date, datetime, timezone
from typing import Any, Mapping

from market_anchor_1x2_v2_prospective_evaluator import (
    COMPLETED_FIXTURE_GATE_COLUMNS,
    COMPLETED_FIXTURE_GATE_QUERY_CONTRACT_ID,
    COMPLETED_FIXTURE_GATE_QUERY_CONTRACT_SHA256,
    COMPLETED_FIXTURE_GATE_SCHEMA,
    COMPLETED_FIXTURE_GATE_SOURCE_TABLE,
    PRIMARY_LEAGUE,
    PRIMARY_SEASON_END,
    PRIMARY_SEASON_START,
    _sha_fixture_set,
)
from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG

V2_ONLY_ALIASES = {"Atalanta BC": "Atalanta"}


def _canonical_team(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("completed-fixture metadata has an empty team identity")
    value = value.strip()
    if any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in value):
        raise ValueError("completed-fixture metadata team identity contains control characters")
    known = SERIE_A_RUNTIME_CONFIG.aliases.get(value, value)
    canonical = V2_ONLY_ALIASES.get(known, known)
    if any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in canonical):
        raise ValueError("completed-fixture metadata team identity contains control characters")
    return canonical

PAGE_SIZE = 1000
MAX_ROWS = 10000


def _capture_utc(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError("completed-fixture metadata clock must have a real UTC offset")
    return value.astimezone(timezone.utc)


def _match_date(value: Any) -> date:
    if isinstance(value, datetime):
        raise ValueError("completed-fixture metadata match_date must be date-only, not datetime")
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            parsed = date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("completed-fixture metadata date must be canonical YYYY-MM-DD") from exc
        if parsed.isoformat() != value:
            raise ValueError("completed-fixture metadata date must be canonical YYYY-MM-DD")
        return parsed
    raise ValueError("completed-fixture metadata row lacks a valid match_date")


def _now_utc() -> datetime:
    """Return the real current UTC clock used by the production-facing gate reader."""
    return datetime.now(timezone.utc)


def read_completed_fixture_gate(
    client: Any,
) -> tuple[set[tuple[str, str, str]], dict[str, Any]]:
    """Read the identity-only gate using the actual current UTC clock.

    The public runtime API intentionally does not accept a caller-supplied
    timestamp, so a stale or future cutoff cannot be injected by its caller.
    """
    return _read_completed_fixture_gate_at(client, captured_at=_now_utc())


def _read_completed_fixture_gate_at(
    client: Any, *, captured_at: datetime
) -> tuple[set[tuple[str, str, str]], dict[str, Any]]:
    """Testable implementation; production callers use read_completed_fixture_gate().

    The attestation is computed from the actual rows returned by this query,
    rather than accepted from a caller-provided count or digest. Exact row-key
    validation also fails closed if a mocked, proxy, or changed response adds a
    result/score field despite the frozen select list.
    """
    captured = _capture_utc(captured_at)
    cutoff = captured.date()
    query = (
        client.table("league_finished_results")
        .select(",".join(COMPLETED_FIXTURE_GATE_COLUMNS), count="exact")
        .eq("league", PRIMARY_LEAGUE)
        .eq("season", "2026-2027")
        .gte("match_date", PRIMARY_SEASON_START.isoformat())
        .lt("match_date", cutoff.isoformat())
        .order("match_date")
        .order("home_team")
        .order("away_team")
    )

    identities: set[tuple[str, str, str]] = set()
    raw_identities: set[tuple[str, str, str]] = set()
    team_fixture_by_day: dict[tuple[str, str], tuple[str, str, str]] = {}
    start = 0
    expected_total_rows: int | None = None
    while True:
        response = query.range(start, start + PAGE_SIZE - 1).execute()
        rows = getattr(response, "data", None)
        if not isinstance(rows, list):
            raise ValueError("completed-fixture metadata query returned a malformed row page")
        page_total = getattr(response, "count", None)
        if type(page_total) is not int or page_total < 0:
            raise ValueError("completed-fixture metadata query did not return an exact total row count")
        if expected_total_rows is None:
            expected_total_rows = page_total
            if expected_total_rows > MAX_ROWS:
                raise ValueError("completed-fixture metadata pagination exceeded the frozen safety bound")
        elif page_total != expected_total_rows:
            raise ValueError("completed-fixture metadata total row count changed during pagination")
        expected_page_rows = min(PAGE_SIZE, expected_total_rows - start)
        if len(rows) != expected_page_rows:
            raise ValueError("completed-fixture metadata pagination returned an incomplete or oversized page")
        for row in rows:
            if not isinstance(row, Mapping) or set(row) != set(COMPLETED_FIXTURE_GATE_COLUMNS):
                raise ValueError("completed-fixture query returned fields outside the frozen identity-only allowlist")
            match_day = _match_date(row["match_date"])
            if not (PRIMARY_SEASON_START <= match_day <= PRIMARY_SEASON_END):
                raise ValueError("completed-fixture metadata contains an identity outside the frozen primary season")
            if match_day >= cutoff:
                raise ValueError("completed-fixture metadata contains a same-day or future identity")
            raw_home = row["home_team"]
            raw_away = row["away_team"]
            home = _canonical_team(raw_home)
            away = _canonical_team(raw_away)
            raw_identity = (
                match_day.isoformat(),
                raw_home.strip().casefold(),
                raw_away.strip().casefold(),
            )
            if raw_identity in raw_identities:
                raise ValueError(
                    "completed-fixture metadata contains an exact duplicate source identity"
                )
            raw_identities.add(raw_identity)
            if home.casefold() == away.casefold():
                raise ValueError("completed-fixture metadata contains identical canonical teams")
            identity = (match_day.isoformat(), home, away)
            reversed_identity = (identity[0], away, home)
            if reversed_identity in identities and reversed_identity != identity:
                raise ValueError("completed-fixture metadata contains a reversed duplicate identity")
            for team in (home, away):
                team_key = (identity[0], team.casefold())
                previous_fixture = team_fixture_by_day.get(team_key)
                if previous_fixture is not None and previous_fixture != identity:
                    raise ValueError(
                        "completed-fixture metadata contains a team in multiple fixtures on the same day"
                    )
                team_fixture_by_day[team_key] = identity
            identities.add(identity)
        start += len(rows)
        if start >= expected_total_rows:
            break

    if not identities:
        raise ValueError("completed-fixture metadata query returned no eligible primary identities")

    attestation: dict[str, Any] = {
        "schema_version": COMPLETED_FIXTURE_GATE_SCHEMA,
        "source_table": COMPLETED_FIXTURE_GATE_SOURCE_TABLE,
        "selected_columns": list(COMPLETED_FIXTURE_GATE_COLUMNS),
        "league": PRIMARY_LEAGUE,
        "season": "2026-2027",
        "query_contract_id": COMPLETED_FIXTURE_GATE_QUERY_CONTRACT_ID,
        "query_contract_sha256": COMPLETED_FIXTURE_GATE_QUERY_CONTRACT_SHA256,
        "captured_at_utc": captured.isoformat().replace("+00:00", "Z"),
        "cutoff_date_exclusive_utc": cutoff.isoformat(),
        "completed_fixture_identity_count": len(identities),
        "completed_fixture_identity_sha256": _sha_fixture_set(identities),
        "outcome_columns_selected": False,
        "target_outcomes_read": False,
    }
    return identities, attestation
