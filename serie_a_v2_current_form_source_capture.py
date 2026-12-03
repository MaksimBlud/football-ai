"""Gate-controlled, no-cost current-form source capture for frozen Serie A V2.

The source is used only as lagged features for future fixtures. It does not
read target scores for evaluation, fit/select weights, write Supabase, or call
a paid odds provider. A separate prospective-evaluation gate remains closed
until 30 eligible forecasts from this new forward-only cohort have completed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import os
import re
import tempfile
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from io import StringIO
from pathlib import Path
from typing import Any, Mapping

import pandas as pd
import requests

from historical_football_signal_lab import FEATURE_SETS
from market_anchor_1x2_v2_shadow import FIRST_OUTCOME_READ_GATE, outcome_read_permitted
from market_anchor_v2_direct_access import require_v2_source_capture_access
from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_live_diagnostic_report import PUBLIC_BASE, _source_codes, fetch_public_history


def create_client(url: str, key: str) -> Any:
    """Import Supabase only after the CLI has passed its live/provider-rights preflight."""
    from supabase import create_client as create_supabase_client

    return create_supabase_client(url, key)


REPOSITORY = "MaksimBlud/football-ai"


def require_current_form_source_main_context() -> None:
    """Reject current-form source capture outside the canonical repository main ref."""
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("current-form source capture must run in the original GitHub repository")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("current-form source capture must run from refs/heads/main")
WORKFLOW_PATH = ".github/workflows/serie-a-v2-current-form-source-capture.yml"
SCHEMA_VERSION = "SERIE_A_V2_CURRENT_FORM_SOURCE_CAPTURE_V2"
CURRENT_CODE = SERIE_A_RUNTIME_CONFIG.finished_results_source.season_code
CURRENT_SEASON = SERIE_A_RUNTIME_CONFIG.finished_results_source.season
CURRENT_URL = f"{PUBLIC_BASE}/{CURRENT_CODE}/{SERIE_A_RUNTIME_CONFIG.finished_results_source.competition_code}.csv"
CURRENT_FILENAME = f"serie_a_{CURRENT_CODE}.csv"
MANIFEST_FILENAME = "serie_a_v2_current_form_source_manifest.json"
PROTOCOL_PATH = Path(__file__).resolve().parent / "experiments" / "market_anchor_1x2_v2_protocol.json"
PREREGISTERED_PROTOCOL_BLOB_SHA1 = "65729e9639720e67624c1481190aa22ae606f151"
MIN_COMPLETED_FEATURE_SOURCE_EVENTS = FIRST_OUTCOME_READ_GATE
MAX_CURRENT_CSV_BYTES = 2_000_000
REQUIRED_COLUMNS = (
    "Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR",
    "HC", "AC", "HY", "AY", "HR", "AR",
)
NUMERIC_COLUMNS = ("FTHG", "FTAG", "HC", "AC", "HY", "AY", "HR", "AR")
V2_ONLY_ALIASES = {"Atalanta BC": "Atalanta"}


def _parse_nonnegative_count(value: Any) -> int | None:
    """Parse a count exactly, without float coercion or int64 precision loss."""
    raw = str(value).strip()
    # Keep the raw CSV token grammar aligned with the historical V2 reader.
    if re.fullmatch(r"[0-9]+(?:\.0+)?", raw) is None:
        return None
    try:
        number = Decimal(raw)
    except (InvalidOperation, TypeError, ValueError):
        return None
    if not number.is_finite() or number != number.to_integral_value():
        return None
    if number < 0 or number > Decimal(2**63 - 1):
        return None
    return int(number)

_SOURCE_CAPTURE_INTERNAL_AUTHORITY = object()


def _require_source_capture_internal_authority(authorization: object | None) -> None:
    if authorization is not _SOURCE_CAPTURE_INTERNAL_AUTHORITY:
        raise PermissionError(
            "unchecked current-form source helper is internal; use guarded capture_source_archive"
        )


def _require_current_form_source_capture_access() -> dict:
    """Require the owner live-access hold and the provider's separate capture grant."""
    from serie_a_v2_forward_capture import require_v2_live_access
    require_v2_live_access()
    return require_v2_source_capture_access()


def _clock_utc(clock, *, field: str) -> datetime:
    """Require an explicit timezone before persisting source-provenance timestamps."""
    value = clock()
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{field} must return a timezone-aware datetime")
    return value.astimezone(timezone.utc)


def _archive_creation_utc(clock, *, observed_at: datetime) -> datetime:
    """Do not write an archive timestamp that predates the source observation."""
    if observed_at.tzinfo is None or observed_at.utcoffset() is None:
        raise ValueError("source observation timestamp must be timezone-aware")
    observed = observed_at.astimezone(timezone.utc)
    created = _clock_utc(clock, field="source archive creation clock")
    if created < observed:
        raise ValueError("source archive creation clock precedes source observation")
    return created



def validate_preregistered_outcome_read_gate() -> dict[str, Any]:
    """Fail closed unless the exact frozen V2 protocol still declares the 30-event gate."""
    try:
        raw = PROTOCOL_PATH.read_bytes()
    except OSError as exc:
        raise RuntimeError("preregistered V2 outcome-read protocol is unavailable") from exc
    git_blob_header = b"blob " + str(len(raw)).encode("ascii") + bytes([0])
    git_blob = hashlib.sha1(git_blob_header + raw).hexdigest()
    if git_blob != PREREGISTERED_PROTOCOL_BLOB_SHA1:
        raise RuntimeError("preregistered V2 outcome-read protocol blob changed")
    try:
        protocol = json.loads(raw)
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise RuntimeError("preregistered V2 outcome-read protocol is malformed") from exc
    if not isinstance(protocol, dict):
        raise RuntimeError("preregistered V2 outcome-read protocol is malformed")
    gate = protocol.get("first_outcome_read_gate")
    cohort = protocol.get("primary_cohort")
    if (
        not isinstance(gate, dict)
        or not isinstance(cohort, dict)
        or gate.get("completed_primary_events") != FIRST_OUTCOME_READ_GATE
        or gate.get("outcome_read_before_gate") is not False
        or cohort.get("league") != "SERIE_A"
        or cohort.get("other_leagues_count_toward_gate") is not False
    ):
        raise RuntimeError("preregistered V2 outcome-read gate contract mismatch")
    return {
        "protocol_path": "experiments/market_anchor_1x2_v2_protocol.json",
        "protocol_blob_sha1": git_blob,
        "required_completed_primary_events": FIRST_OUTCOME_READ_GATE,
        "primary_league": "SERIE_A",
    }


def _canonical_team(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("completed primary event has an empty team identity")
    value = value.strip()
    known = SERIE_A_RUNTIME_CONFIG.aliases.get(value, value)
    return V2_ONLY_ALIASES.get(known, known)


def _fixture_identity_set_sha256(identities: set[tuple[str, str, str]]) -> str:
    payload = json.dumps(
        {
            "schema": "SERIE_A_V2_CANONICAL_FIXTURE_IDENTITIES_V1",
            "identities": sorted(identities),
        },
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def summarize_completed_primary_events(
    rows: list[Mapping[str, Any]], *, before_date: date
) -> dict[str, Any]:
    """Return a deterministic metadata-only identity count and SHA-256."""
    unique: set[tuple[str, str, str]] = set()
    orientation_by_pair: dict[tuple[str, str, str], tuple[str, str]] = {}
    teams_by_date: dict[str, set[str]] = {}
    for row in rows:
        match_date = row.get("match_date")
        # A SQL DATE must remain date-only. Accepting datetimes would allow two
        # timestamps on the same calendar day to masquerade as separate fixtures.
        if isinstance(match_date, datetime):
            raise ValueError("primary event date metadata must be date-only")
        if isinstance(match_date, date):
            parsed_date = match_date
        elif isinstance(match_date, str):
            try:
                parsed_date = date.fromisoformat(match_date)
            except ValueError as exc:
                raise ValueError(
                    "primary event date metadata must be canonical ISO date-only"
                ) from exc
            if parsed_date.isoformat() != match_date:
                raise ValueError(
                    "primary event date metadata must be canonical ISO date-only"
                )
        else:
            raise ValueError("missing primary event date in gate metadata")
        if parsed_date >= before_date:
            continue
        home = _canonical_team(row.get("home_team"))
        away = _canonical_team(row.get("away_team"))
        if home == away:
            raise ValueError("invalid primary event identity in gate metadata")
        identity = (parsed_date.isoformat(), home, away)
        unordered_pair = (parsed_date.isoformat(), *sorted((home, away)))
        previous_orientation = orientation_by_pair.get(unordered_pair)
        if previous_orientation is not None and previous_orientation != (home, away):
            raise ValueError("reversed duplicate primary event identity in gate metadata")
        orientation_by_pair[unordered_pair] = (home, away)
        # Exact duplicate rows remain a single fixture, as before. Distinct
        # fixtures cannot reuse either canonical team on the same date.
        if identity in unique:
            continue
        teams_for_date = teams_by_date.setdefault(parsed_date.isoformat(), set())
        if home in teams_for_date or away in teams_for_date:
            raise ValueError(
                "multiple fixtures for a team on the same date in gate metadata"
            )
        teams_for_date.update((home, away))
        unique.add(identity)
    return {
        "canonical_unique_fixture_identities": len(unique),
        "canonical_fixture_identity_set_sha256": _fixture_identity_set_sha256(unique),
    }


def count_unique_completed_primary_events(
    rows: list[Mapping[str, Any]], *, before_date: date
) -> int:
    """Count fixture identities only; never request or inspect goal/result fields."""
    return summarize_completed_primary_events(
        rows, before_date=before_date
    )["canonical_unique_fixture_identities"]


def _read_completed_primary_event_summary_unchecked(
    client: Any, *, now: datetime, _authorization: object | None = None
) -> dict[str, Any]:
    """Internal metadata query; requires the capture orchestrator capability."""
    _require_source_capture_internal_authority(_authorization)
    if now.tzinfo is None:
        raise ValueError("feature-source gate clock must be timezone-aware")
    cutoff = now.astimezone(timezone.utc).date().isoformat()
    rows: list[dict[str, Any]] = []
    start = 0
    page_size = 1000
    while True:
        response = (
            client.table("league_finished_results")
            .select("match_date,home_team,away_team")
            .eq("league", "SERIE_A")
            .eq("season", CURRENT_SEASON)
            .gte("match_date", "2026-07-01")
            .lt("match_date", cutoff)
            .range(start, start + page_size - 1)
            .execute()
        )
        page = response.data or []
        if not isinstance(page, list):
            raise ValueError("Supabase feature-source gate returned malformed event metadata")
        rows.extend(page)
        if len(page) < page_size:
            break
        start += page_size
        if start > 10000:
            raise ValueError("Supabase feature-source gate pagination exceeded safety bound")
    return summarize_completed_primary_events(
        rows, before_date=now.astimezone(timezone.utc).date()
    )


def _read_completed_primary_event_count_unchecked(
    client: Any, *, now: datetime, _authorization: object | None = None
) -> int:
    return _read_completed_primary_event_summary_unchecked(
        client, now=now, _authorization=_authorization
    )["canonical_unique_fixture_identities"]


def read_completed_primary_event_summary(client: Any, *, now: datetime) -> dict[str, Any]:
    """Guard direct metadata reads before touching the supplied client."""
    _require_current_form_source_capture_access()
    return _read_completed_primary_event_summary_unchecked(
        client, now=now, _authorization=_SOURCE_CAPTURE_INTERNAL_AUTHORITY
    )


def _read_completed_primary_event_count(client: Any, *, now: datetime) -> int:
    """Compatibility wrapper; the canonical gate is the full identity summary."""
    return read_completed_primary_event_summary(
        client, now=now
    )["canonical_unique_fixture_identities"]


def read_completed_primary_event_count(client: Any, *, now: datetime) -> int:
    """Read only fixture metadata after owner hold and provider source-capture clearance."""
    _require_current_form_source_capture_access()
    return _read_completed_primary_event_count_unchecked(
        client, now=now, _authorization=_SOURCE_CAPTURE_INTERNAL_AUTHORITY
    )


def _csv_prefix_fields(line: str, *, field_count: int) -> list[str]:
    """Parse only the first CSV fields, stopping immediately after the requested prefix.

    This deliberately does not pass a same-day/future row's remaining columns to
    csv.reader. The Football-Data Date field is early in the schema; only the
    fields through Date are scanned before deciding whether the row is eligible.
    """
    if field_count < 1:
        raise ValueError("CSV prefix field count must be positive")
    fields: list[str] = []
    value: list[str] = []
    in_quotes = False
    after_quote = False
    field_started = False
    index = 0
    while index < len(line):
        char = line[index]
        if in_quotes:
            if char == '"':
                if index + 1 < len(line) and line[index + 1] == '"':
                    value.append('"')
                    index += 2
                    continue
                in_quotes = False
                after_quote = True
                index += 1
                continue
            value.append(char)
            index += 1
            continue
        if after_quote:
            if char == ",":
                fields.append("".join(value))
                value = []
                after_quote = False
                field_started = False
                index += 1
                if len(fields) == field_count:
                    return fields
                continue
            if char in "\r\n":
                break
            raise ValueError("malformed CSV field after closing quote in date prefix")
        if char == ",":
            fields.append("".join(value))
            value = []
            field_started = False
            index += 1
            if len(fields) == field_count:
                return fields
            continue
        if char == '"':
            if field_started or value:
                raise ValueError("malformed CSV quote in date prefix")
            in_quotes = True
            field_started = True
            index += 1
            continue
        if char in "\r\n":
            break
        value.append(char)
        field_started = True
        index += 1
    if in_quotes:
        raise ValueError("unterminated quoted CSV field in date prefix")
    fields.append("".join(value))
    if len(fields) < field_count:
        raise ValueError("current-season source row lacks fixture date prefix")
    return fields


def validate_current_season_csv(raw: bytes, *, captured_at: datetime) -> tuple[pd.DataFrame, int, int]:
    """Return completed prior-day rows without tokenizing same-day/future result fields.

    Football-Data is date-only. The parser reads only the CSV prefix through
    Date for each row. Same-day/future row tails are not passed to csv.reader,
    validated, converted, or admitted to the feature frame. Only completed
    prior-day rows are fully parsed as lagged V2 inputs. Raw source bytes remain
    unchanged for the separate SHA/provenance archive.
    """
    if captured_at.tzinfo is None:
        raise ValueError("current-season source capture clock must be timezone-aware")
    if not raw or len(raw) > MAX_CURRENT_CSV_BYTES:
        raise ValueError("current-season CSV is empty or exceeds size limit")
    try:
        text_stream = StringIO(raw.decode("utf-8-sig"), newline="")
        header_line = text_stream.readline()
        if not header_line:
            raise StopIteration
        header = next(csv.reader([header_line], strict=True))
    except (UnicodeDecodeError, csv.Error, StopIteration) as exc:
        raise ValueError("current-season source CSV header is malformed") from exc
    if len(header) != len(set(header)):
        raise ValueError("current-season source contains duplicate column names")
    missing = set(REQUIRED_COLUMNS) - set(header)
    if missing:
        raise ValueError(
            "current-season source lacks required original V2 statistics: "
            + ", ".join(sorted(missing))
        )
    positions = {field: header.index(field) for field in REQUIRED_COLUMNS}
    date_index = positions["Date"]
    last_required_index = max(positions.values())
    # Football-Data's only permitted pre-Date field is the optional division code.
    # Reject any reordered schema that would force the prefix scanner to inspect
    # team, score, result, or statistic cells before it can establish the date.
    if date_index > 1 or any(column != "Div" for column in header[:date_index]):
        raise ValueError("current-season Date column must follow only the optional Div field")
    if date_index >= len(header) - 1:
        raise ValueError("current-season Date column must precede result/stat fields")
    cutoff = captured_at.astimezone(timezone.utc).date()
    completed_rows: list[dict[str, Any]] = []
    total_source_rows = 0
    dated_source_rows = 0
    for line in text_stream:
        if not line.strip():
            continue
        total_source_rows += 1
        prefix = _csv_prefix_fields(line, field_count=date_index + 1)
        date_text = prefix[date_index].strip()
        if not date_text:
            continue
        dated_source_rows += 1
        try:
            fixture_day = datetime.strptime(date_text, "%d/%m/%Y").date()
        except ValueError as exc:
            raise ValueError(
                "current-season source fixture date must be canonical DD/MM/YYYY date-only"
            ) from exc
        if fixture_day.strftime("%d/%m/%Y") != date_text:
            raise ValueError(
                "current-season source fixture date must be canonical DD/MM/YYYY date-only"
            )
        # Crucially, the unparsed row tail is discarded for same-day/future
        # fixtures. No result/stat cell is sent to csv.reader or accessed.
        if fixture_day >= cutoff:
            continue
        try:
            row = next(csv.reader([line], strict=True))
        except (csv.Error, StopIteration) as exc:
            raise ValueError("current-season source CSV is malformed") from exc
        if len(row) <= last_required_index:
            raise ValueError("completed current-season source row lacks required V2 fields")
        if row[date_index].strip() != date_text:
            raise ValueError("completed current-season source date prefix is inconsistent")
        result_code = row[positions["FTR"]].strip().upper()
        if result_code not in ("H", "D", "A"):
            # A prior-day row with every score/stat cell blank is a legitimate
            # incomplete/postponed fixture and is excluded. If any count is
            # populated, silently skipping it would hide a malformed completed
            # source row and change rolling V2 history without an audit failure.
            if any(row[positions[field]].strip() for field in NUMERIC_COLUMNS):
                raise ValueError(
                    "prior-day source row has populated score/stat fields but no valid H/D/A result"
                )
            continue
        record = {
            field: row[index].strip()
            for field, index in positions.items()
        }
        record["FTR"] = result_code
        record["_parsed_date"] = fixture_day
        completed_rows.append(record)
    if not completed_rows:
        raise ValueError("current-season source has no completed prior-day matches")
    completed = pd.DataFrame(completed_rows)
    for field in NUMERIC_COLUMNS:
        parsed = completed[field].map(_parse_nonnegative_count)
        if parsed.isna().any():
            raise ValueError(
                "completed current-season match has missing/invalid "
                + field
                + "; expected a finite nonnegative integer count"
            )
        completed[field] = parsed.astype("int64")
    expected_result = pd.Series("D", index=completed.index, dtype="object")
    expected_result.loc[completed["FTHG"] > completed["FTAG"]] = "H"
    expected_result.loc[completed["FTHG"] < completed["FTAG"]] = "A"
    if not expected_result.eq(completed["FTR"]).all():
        raise ValueError("current-season result does not match full-time goals")
    identities: set[tuple[str, str, str]] = set()
    orientation_by_pair: dict[tuple[str, str, str], tuple[str, str]] = {}
    teams_by_date: dict[str, set[str]] = {}
    for _, row in completed.iterrows():
        home = _canonical_team(row["HomeTeam"])
        away = _canonical_team(row["AwayTeam"])
        if home == away:
            raise ValueError("current-season fixture has identical canonical teams")
        match_date = row["_parsed_date"].isoformat()
        identity = (match_date, home, away)
        unordered_pair = (match_date, *sorted((home, away)))
        previous_orientation = orientation_by_pair.get(unordered_pair)
        if previous_orientation is not None and previous_orientation != (home, away):
            raise ValueError(
                "current-season source has reversed duplicate fixture identities"
            )
        if identity in identities:
            raise ValueError("current-season source has duplicate fixture identities")
        teams_for_date = teams_by_date.setdefault(match_date, set())
        if home in teams_for_date or away in teams_for_date:
            raise ValueError(
                "current-season source has multiple fixtures for a team on the same date"
            )
        teams_for_date.update((home, away))
        orientation_by_pair[unordered_pair] = (home, away)
        identities.add(identity)
    completed["Date"] = completed["_parsed_date"].map(
        lambda value: value.strftime("%d/%m/%Y")
    )
    result = completed.loc[:, list(REQUIRED_COLUMNS)].copy()
    excluded_rows = dated_source_rows - len(result)
    return result, excluded_rows, total_source_rows

def _current_season_fixture_identity_audit(frame: pd.DataFrame) -> dict[str, Any]:
    """Hash the exact canonical date/home/away identities in validated current-season rows."""
    identities: set[tuple[str, str, str]] = set()
    for row in frame.itertuples(index=False):
        match_date = datetime.strptime(str(row.Date), "%d/%m/%Y").date().isoformat()
        home = _canonical_team(row.HomeTeam)
        away = _canonical_team(row.AwayTeam)
        if home == away:
            raise ValueError("current-season source has identical canonical teams")
        identities.add((match_date, home, away))
    if len(identities) != len(frame):
        raise ValueError("current-season source identity audit found duplicate fixtures")
    return {
        "canonical_unique_fixture_identities": len(identities),
        "canonical_fixture_identity_set_sha256": _fixture_identity_set_sha256(identities),
    }


def _capture_source_archive(
    *,
    output_dir: Path,
    client: Any,
    now: datetime,
    access: Mapping[str, Any],
    get=requests.get,
    history_fetch=fetch_public_history,
    clock=lambda: datetime.now(timezone.utc),
) -> dict:
    """Compatibility wrapper; caller-supplied access metadata is never trusted."""
    return capture_source_archive(
        output_dir=output_dir,
        client=client,
        now=now,
        get=get,
        history_fetch=history_fetch,
        clock=clock,
    )


def _capture_source_archive_unchecked(
    *,
    output_dir: Path,
    client: Any,
    now: datetime,
    access: Mapping[str, Any],
    get=requests.get,
    history_fetch=fetch_public_history,
    clock=lambda: datetime.now(timezone.utc),
    _authorization: object | None = None,
) -> dict:
    """Publish only after the guarded public orchestrator grants an internal capability."""
    _require_source_capture_internal_authority(_authorization)
    at = _clock_utc(lambda: now, field="source capture clock")
    preregistered_gate = validate_preregistered_outcome_read_gate()
    output_dir = Path(output_dir)
    if output_dir.is_symlink():
        raise ValueError("source archive output directory cannot be a symlink")
    if output_dir.exists() and (
        not output_dir.is_dir() or any(output_dir.iterdir())
    ):
        raise FileExistsError("source archive output directory must be absent or empty")

    gate_identity_audit = _read_completed_primary_event_summary_unchecked(
        client, now=at, _authorization=_SOURCE_CAPTURE_INTERNAL_AUTHORITY
    )
    gate_count = gate_identity_audit["canonical_unique_fixture_identities"]
    if not outcome_read_permitted(gate_count):
        raise RuntimeError(
            "current-form feature-source gate closed by preregistered V2 outcome-read gate: "
            f"{gate_count} completed primary events < {FIRST_OUTCOME_READ_GATE}; "
            "no current-season source request was made"
        )

    # Stage beside the destination so the final directory rename is atomic.
    # Any failure after historical files are written discards the whole staging tree.
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(
        prefix=f".{output_dir.name}.staging-",
        dir=output_dir.parent,
    ) as temporary_directory:
        staged_dir = Path(temporary_directory)
        report = _capture_source_archive_contents_unchecked(
            output_dir=staged_dir,
            at=at,
            preregistered_gate=preregistered_gate,
            gate_count=gate_count,
            gate_identity_audit=gate_identity_audit,
            access=access,
            get=get,
            history_fetch=history_fetch,
            clock=clock,
            _authorization=_SOURCE_CAPTURE_INTERNAL_AUTHORITY,
        )
        os.replace(staged_dir, output_dir)
        return report


def _capture_source_archive_contents(
    *,
    output_dir: Path,
    at: datetime,
    preregistered_gate: Mapping[str, Any],
    gate_count: int,
    access: Mapping[str, Any],
    gate_identity_audit: Mapping[str, Any] | None = None,
    get=requests.get,
    history_fetch=fetch_public_history,
    clock=lambda: datetime.now(timezone.utc),
) -> dict:
    """Reject direct staging calls: only the gated archive orchestrator may publish bytes."""
    _require_current_form_source_capture_access()
    raise PermissionError(
        "current-form source staging helper is internal; use capture_source_archive so the live metadata gate is recomputed"
    )


def _capture_source_archive_contents_unchecked(
    *,
    output_dir: Path,
    at: datetime,
    preregistered_gate: Mapping[str, Any],
    gate_count: int,
    access: Mapping[str, Any],
    gate_identity_audit: Mapping[str, Any] | None = None,
    get=requests.get,
    history_fetch=fetch_public_history,
    clock=lambda: datetime.now(timezone.utc),
    _authorization: object | None = None,
) -> dict:
    """Build source bytes only when called with the orchestrator capability."""
    _require_source_capture_internal_authority(_authorization)
    if not isinstance(gate_identity_audit, Mapping):
        raise ValueError("current-form source capture requires the canonical metadata identity audit")
    output_dir.mkdir(parents=True, exist_ok=True)
    old_history, old_audit = history_fetch(get=get, capture_dir=output_dir)
    if old_history.empty or len(old_audit) != len(_source_codes()):
        raise ValueError("original frozen historical source archive incomplete")
    response = get(CURRENT_URL, timeout=30, allow_redirects=False)
    response.raise_for_status()
    if response.status_code != 200:
        raise RuntimeError("current-season source requires HTTP 200 without redirects")
    if getattr(response, "url", None) != CURRENT_URL:
        raise ValueError("current-season source response URL differs from configured URL")
    raw = response.content
    observed_at = _clock_utc(clock, field="current-season source observation clock")
    current_rows, excluded_rows, total_source_rows = validate_current_season_csv(
        raw, captured_at=observed_at
    )
    current_identity_audit = _current_season_fixture_identity_audit(current_rows)
    if (
        current_identity_audit["canonical_unique_fixture_identities"] != gate_count
        or current_identity_audit["canonical_fixture_identity_set_sha256"]
        != gate_identity_audit.get("canonical_fixture_identity_set_sha256")
    ):
        raise ValueError(
            "current-season source fixture identity set does not match completed-event gate metadata"
        )
    if len(current_rows) < MIN_COMPLETED_FEATURE_SOURCE_EVENTS:
        raise RuntimeError(
            "public current-season source has fewer completed prior-day matches than the feature-source gate"
        )
    current_path = output_dir / CURRENT_FILENAME
    current_path.write_bytes(raw)
    audits = list(old_audit) + [{
        "season_code": CURRENT_CODE,
        "season": CURRENT_SEASON,
        "source_url": CURRENT_URL,
        "archived_source_name": CURRENT_FILENAME,
        "csv_sha256": hashlib.sha256(raw).hexdigest(),
        "source_observed_at_utc": observed_at.isoformat(),
        "completed_source_rows": len(current_rows),
        "current_season_source_identity_audit": current_identity_audit,
        "total_source_rows": total_source_rows,
        "excluded_incomplete_or_same_day_rows": excluded_rows,
        "future_dated_rows_excluded_by_date_only": True,
    }]
    if any(item["season_code"] == CURRENT_CODE for item in old_audit):
        raise ValueError("current season unexpectedly appeared in frozen old-season source list")
    archive_created_at = _archive_creation_utc(clock, observed_at=observed_at)
    report = {
        "schema_version": SCHEMA_VERSION,
        "experiment_id": "MARKET_ANCHOR_1X2_V2_CURRENT_FORM_FORWARD_ONLY",
        "mode": "RESEARCH_ONLY_CURRENT_FORM_SOURCE_ARCHIVE",
        "repository": REPOSITORY,
        "workflow_path": WORKFLOW_PATH,
        "git_sha": os.environ.get("GITHUB_SHA", ""),
        "workflow_run_id": os.environ.get("GITHUB_RUN_ID", ""),
        "source_archive_created_at_utc": archive_created_at.isoformat(),
        "frozen_candidate_sha256": FROZEN_SHA,
        "original_feature_builder_git_blob_sha1": "401b3a0893371bfa4a488ec92a4a54af2678c8f7",
        "feature_count": len(FEATURE_SETS["ALL_FOOTBALL"]),
        "historical_season_codes": list(_source_codes()),
        "current_season_code": CURRENT_CODE,
        "current_season": CURRENT_SEASON,
        "current_season_source_url": CURRENT_URL,
        "current_season_source_sha256": hashlib.sha256(raw).hexdigest(),
        "current_season_source_observed_at_utc": observed_at.isoformat(),
        "current_season_completed_prior_day_rows": len(current_rows),
        "current_season_source_identity_audit": current_identity_audit,
        "current_season_total_csv_rows": audits[-1]["total_source_rows"],
        "current_season_excluded_incomplete_or_same_day_rows": excluded_rows,
        "preregistered_outcome_read_gate": {
            **preregistered_gate,
            "observed_completed_primary_events": gate_count,
            "checked_at_utc": at.isoformat(),
            "metadata_fields_read": ["match_date", "home_team", "away_team"],
            "score_or_result_fields_selected_for_gate": False,
            "passed": outcome_read_permitted(gate_count),
            "identity_audit": dict(gate_identity_audit),
        },
        "source_capture_access": {
            "scope": access["access_scope"],
            "provider": access["rights"]["provider"],
            "provider_rights_status": access["rights"]["scope_status"],
            "rights_manifest_sha256": access["rights"]["rights_manifest_sha256"],
            "authorization_evidence_sha256": access["rights"]["authorization_evidence_sha256"],
            "artifact_repository": access["artifact_privacy"]["repository"],
            "artifact_repository_private": access["artifact_privacy"]["private"],
            "artifact_storage_policy": access["artifact_privacy"]["storage_policy"],
        },
        "feature_source_gate": {
            "type": "CURRENT_FORM_FEATURE_INPUT_ONLY",
            "primary_league": "SERIE_A",
            "season": CURRENT_SEASON,
            "minimum_completed_primary_events": FIRST_OUTCOME_READ_GATE,
            "observed_completed_primary_events": gate_count,
            "checked_at_utc": at.isoformat(),
            "metadata_fields_read": ["match_date", "home_team", "away_team"],
            "score_or_result_fields_selected_for_gate": False,
            "uses_exact_preregistered_outcome_read_gate": True,
            "protocol_blob_sha1": preregistered_gate["protocol_blob_sha1"],
            "passed": outcome_read_permitted(gate_count),
            "identity_audit": dict(gate_identity_audit),
        },
        "feature_policy": {
            "use_current_season_matches_only_as_lagged_features": True,
            "completed_current_season_match_results_read_for_lagged_features": True,
            "same_calendar_day_matches_excluded": True,
            "future_or_unplayed_fixtures_used": False,
            "model_weights_or_feature_definitions_changed": False,
            "model_refit": False,
            "model_selection": False,
        },
        "target_outcome_evaluation_gate": {
            "minimum_completed_eligible_prospective_forecasts": 30,
            "outcomes_read_for_evaluation": False,
            "outcome_gate_open": False,
            "purpose_after_gate": "diagnostic review only; no fitting, selection, or promotion",
        },
        "source_files": audits,
        "historical_old_season_file_count": len(old_audit),
        "source_file_count": len(audits),
        "eligible_for_frozen_old_season_cohort": False,
        "eligible_for_current_form_forward_shadow": False,
        "eligible_for_product_publication": False,
        "no_bet": True,
        "paid_provider_calls": 0,
        "supabase_reads": 1,
        "supabase_writes": 0,
        "current_season_completed_match_results_read_for_lagged_features": True,
        "future_dated_current_season_result_fields_used_as_features": False,
        "future_dated_current_season_rows_used_as_features": 0,
        "target_outcomes_read_for_evaluation": False,
        "target_outcomes_read_scope": (
            "legacy target_outcomes_read means evaluation targets only; completed prior "
            "2026/27 matches are separately read as lagged feature sources after the "
            "preregistered 30-primary-event gate"
        ),
        "target_outcomes_read": False,
        "target_outcomes_scored": False,
        "model_refit_or_promotion": False,
    }
    manifest_path = output_dir / MANIFEST_FILENAME
    manifest_path.write_text(
        json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def capture_source_archive(
    *,
    output_dir: Path,
    client: Any,
    now: datetime,
    get=requests.get,
    history_fetch=fetch_public_history,
    clock=lambda: datetime.now(timezone.utc),
) -> dict:
    """Capture only from canonical main after owner and provider source-rights preflight."""
    require_current_form_source_main_context()
    access = _require_current_form_source_capture_access()
    return _capture_source_archive_unchecked(
        output_dir=output_dir,
        client=client,
        now=now,
        access=access,
        get=get,
        history_fetch=history_fetch,
        clock=clock,
        _authorization=_SOURCE_CAPTURE_INTERNAL_AUTHORITY,
    )


def main() -> None:
    require_current_form_source_main_context()
    if os.environ.get("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "false").strip().lower() != "true":
        raise PermissionError("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED must be true before current-form source capture")
    _require_current_form_source_capture_access()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("current-form source capture must run in the original GitHub repository")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("current-form V2 source/forecast workflow must run from main")
    url, key = os.environ.get("SUPABASE_URL", ""), os.environ.get("SUPABASE_KEY", "")
    if not url or not key:
        raise RuntimeError("Supabase read-only source gate credentials are missing")
    client = create_client(url, key)
    report = capture_source_archive(
        output_dir=args.output_dir,
        client=client,
        now=datetime.now(timezone.utc),
    )
    print(json.dumps({
        "mode": report["mode"],
        "current_season": report["current_season"],
        "feature_source_gate_passed": report["feature_source_gate"]["passed"],
        "completed_primary_events": report["feature_source_gate"]["observed_completed_primary_events"],
        "current_season_completed_prior_day_rows": report["current_season_completed_prior_day_rows"],
        "historical_old_season_file_count": report["historical_old_season_file_count"],
        "source_file_count": report["source_file_count"],
        "candidate_sha256": report["frozen_candidate_sha256"],
        "paid_provider_calls": report["paid_provider_calls"],
        "supabase_writes": report["supabase_writes"],
        "target_outcomes_scored": report["target_outcomes_scored"],
        "no_bet": report["no_bet"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
