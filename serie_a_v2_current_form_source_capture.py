"""Gate-controlled, no-cost current-form source capture for frozen Serie A V2.

The source is used only as lagged features for future fixtures. It does not
read target scores for evaluation, fit/select weights, write Supabase, or call
a paid odds provider. A separate prospective-evaluation gate remains closed
until 30 eligible forecasts from this new forward-only cohort have completed.
"""
from __future__ import annotations

import argparse
import csv
from datetime import date, datetime, timezone
import hashlib
from io import BytesIO
import json
import os
import re
from pathlib import Path
from typing import Any, Mapping

import pandas as pd
import requests
from supabase import create_client

from historical_football_signal_lab import FEATURE_SETS
from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_live_diagnostic_report import PUBLIC_BASE, _source_codes, fetch_public_history

REPOSITORY = "MaksimBlud/football-ai"
WORKFLOW_PATH = ".github/workflows/serie-a-v2-current-form-source-capture.yml"
SCHEMA_VERSION = "SERIE_A_V2_CURRENT_FORM_SOURCE_CAPTURE_V1"
CURRENT_CODE = SERIE_A_RUNTIME_CONFIG.finished_results_source.season_code
CURRENT_SEASON = SERIE_A_RUNTIME_CONFIG.finished_results_source.season
CURRENT_URL = f"{PUBLIC_BASE}/{CURRENT_CODE}/{SERIE_A_RUNTIME_CONFIG.finished_results_source.competition_code}.csv"
CURRENT_FILENAME = f"serie_a_{CURRENT_CODE}.csv"
MANIFEST_FILENAME = "serie_a_v2_current_form_source_manifest.json"
MIN_COMPLETED_FEATURE_SOURCE_EVENTS = 30

LIVE_ACCESS_FLAG = "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"
PROVIDER_RIGHTS_FLAG = "MARKET_ANCHOR_V2_PROVIDER_RIGHTS_CLEARED"
PRIVATE_STORAGE_FLAG = "MARKET_ANCHOR_V2_PRIVATE_STORAGE_CLEARED"


def require_v2_current_form_access() -> dict:
    """Require explicit owner clearance before current-form source or quote I/O."""
    required = (LIVE_ACCESS_FLAG, PROVIDER_RIGHTS_FLAG, PRIVATE_STORAGE_FLAG)
    missing = [
        name for name in required
        if os.environ.get(name, "false").strip().casefold() != "true"
    ]
    if missing:
        raise PermissionError(
            "current-form V2 external access is held; explicit owner clearance is "
            "required for: " + ", ".join(missing)
        )
    return {
        "status": "EXPLICIT_MANUAL_CLEARANCE_PRESENT",
        "live_access_allowed": True,
        "provider_rights_cleared": True,
        "private_storage_cleared": True,
    }


CURRENT_SEASON_START = date(2026, 7, 1)
CURRENT_SEASON_END = date(2027, 6, 30)
MAX_COMPLETED_METADATA_ROWS = 1000
MAX_CURRENT_CSV_BYTES = 2_000_000
REQUIRED_COLUMNS = (
    "Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR",
    "HC", "AC", "HY", "AY", "HR", "AR",
)
NUMERIC_COLUMNS = ("FTHG", "FTAG", "HC", "AC", "HY", "AY", "HR", "AR")
V2_ONLY_ALIASES = {"Atalanta BC": "Atalanta"}

_CURRENT_DATE_TOKEN = re.compile(
    r"(?:0[1-9]|[12][0-9]|3[01])/(?:0[1-9]|1[0-2])/[0-9]{4}"
)
_CURRENT_COUNT_TOKEN = re.compile(r"(?:0|[1-9][0-9]*)")
_MAX_CURRENT_COUNT = 2**63 - 1


def _parse_current_season_date(value: Any) -> date:
    """Accept only the source's fixed-width ASCII date-only DD/MM/YYYY token."""
    if not isinstance(value, str) or _CURRENT_DATE_TOKEN.fullmatch(value) is None:
        raise ValueError("current-season source date must be date-only DD/MM/YYYY")
    try:
        return datetime.strptime(value, "%d/%m/%Y").date()
    except ValueError as exc:
        raise ValueError("current-season source date must be a valid DD/MM/YYYY date") from exc


def _parse_current_season_count(value: Any) -> int | None:
    """Parse an exact canonical nonnegative integer token without float coercion."""
    if not isinstance(value, str) or _CURRENT_COUNT_TOKEN.fullmatch(value) is None:
        return None
    try:
        parsed = int(value, 10)
    except ValueError:
        return None
    if parsed > _MAX_CURRENT_COUNT:
        return None
    return parsed



def _canonical_team(value: Any) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("completed primary event has an empty team identity")
    value = value.strip()
    if any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in value):
        raise ValueError("completed primary event team identity contains control characters")
    known = SERIE_A_RUNTIME_CONFIG.aliases.get(value, value)
    canonical = V2_ONLY_ALIASES.get(known, known)
    if any(ord(char) < 32 or 127 <= ord(char) <= 159 for char in canonical):
        raise ValueError("completed primary event team identity contains control characters")
    return canonical


def _metadata_match_date(value: Any) -> date:
    if isinstance(value, datetime):
        raise ValueError("completed primary event match_date must be date-only, not datetime")
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            parsed = date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError("completed primary event date must be canonical YYYY-MM-DD") from exc
        if parsed.isoformat() != value:
            raise ValueError("completed primary event date must be canonical YYYY-MM-DD")
        return parsed
    raise ValueError("completed primary event metadata lacks a valid date")


def completed_primary_event_identities(
    rows: list[Mapping[str, Any]], *, before_date: date
) -> set[tuple[str, str, str]]:
    """Return unique fixture identities only; never inspect goal/result fields."""
    unique: set[tuple[str, str, str]] = set()
    raw_identities: set[tuple[str, str, str]] = set()
    team_fixture_by_day: dict[tuple[str, str], tuple[str, str, str]] = {}
    allowed_fields = {"match_date", "home_team", "away_team"}
    for row in rows:
        if not isinstance(row, Mapping) or set(row) != allowed_fields:
            raise ValueError("completed primary event metadata is outside the identity-only allowlist")
        parsed_date = _metadata_match_date(row["match_date"])
        if parsed_date >= before_date:
            continue
        if not (CURRENT_SEASON_START <= parsed_date <= CURRENT_SEASON_END):
            raise ValueError("completed primary event metadata date is outside the frozen season")
        raw_home = row["home_team"]
        raw_away = row["away_team"]
        home = _canonical_team(raw_home)
        away = _canonical_team(raw_away)
        raw_identity = (
            parsed_date.isoformat(),
            raw_home.strip().casefold(),
            raw_away.strip().casefold(),
        )
        if raw_identity in raw_identities:
            raise ValueError("completed primary event metadata contains an exact duplicate source identity")
        raw_identities.add(raw_identity)
        if home.casefold() == away.casefold():
            raise ValueError("invalid primary event identity in gate metadata")
        identity = (parsed_date.isoformat(), home, away)
        reversed_identity = (identity[0], away, home)
        if reversed_identity in unique and reversed_identity != identity:
            raise ValueError("completed primary event metadata contains a reversed duplicate identity")
        for team in (home, away):
            team_key = (identity[0], team.casefold())
            previous = team_fixture_by_day.get(team_key)
            if previous is not None and previous != identity:
                raise ValueError("completed primary event metadata contains a team in multiple fixtures on one day")
            team_fixture_by_day[team_key] = identity
        unique.add(identity)
    return unique


def count_unique_completed_primary_events(
    rows: list[Mapping[str, Any]], *, before_date: date
) -> int:
    return len(completed_primary_event_identities(rows, before_date=before_date))


def current_season_event_identities(frame: pd.DataFrame) -> set[tuple[str, str, str]]:
    """Extract canonical completed fixture identities from validated prior-day CSV rows."""
    required = {"Date", "HomeTeam", "AwayTeam"}
    if not isinstance(frame, pd.DataFrame) or not required.issubset(frame.columns):
        raise ValueError("current-season CSV lacks fixture identity fields")
    identities = []
    identity_set: set[tuple[str, str, str]] = set()
    raw_identities = set()
    team_fixture_by_day: dict[tuple[str, str], tuple[str, str, str]] = {}
    for _, row in frame.iterrows():
        match_day = _parse_current_season_date(row["Date"])
        if not (CURRENT_SEASON_START <= match_day <= CURRENT_SEASON_END):
            raise ValueError("current-season CSV identity date is outside the frozen season")
        raw_home = row["HomeTeam"]
        raw_away = row["AwayTeam"]
        home = _canonical_team(raw_home)
        away = _canonical_team(raw_away)
        if home.casefold() == away.casefold():
            raise ValueError("current-season CSV has identical canonical teams")
        raw_identity = (match_day.isoformat(), raw_home.strip().casefold(), raw_away.strip().casefold())
        if raw_identity in raw_identities:
            raise ValueError("current-season CSV contains an exact duplicate source identity")
        raw_identities.add(raw_identity)
        identity = (match_day.isoformat(), home, away)
        if (identity[0], away, home) in identity_set and (identity[0], away, home) != identity:
            raise ValueError("current-season CSV contains a reversed duplicate fixture identity")
        for team in (home, away):
            team_key = (identity[0], team.casefold())
            previous = team_fixture_by_day.get(team_key)
            if previous is not None and previous != identity:
                raise ValueError("current-season CSV contains a team in multiple fixtures on one day")
            team_fixture_by_day[team_key] = identity
        identities.append(identity)
        identity_set.add(identity)
    if len(identity_set) != len(frame):
        raise ValueError("current-season CSV identity set is not unique")
    return identity_set


def event_identity_set_sha256(identities: set[tuple[str, str, str]]) -> str:
    """Hash sorted canonical fixture identities without including outcome fields."""
    payload = json.dumps(sorted(identities), separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("ascii")).hexdigest()


def read_completed_primary_event_identity_set(
    client: Any, *, now: datetime
) -> set[tuple[str, str, str]]:
    """Read only match_date/home_team/away_team metadata from the feature-input gate."""
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("feature-source gate clock must have a real UTC offset")
    at = now.astimezone(timezone.utc)
    cutoff = at.date()
    response = (
        client.table("league_finished_results")
        .select("match_date,home_team,away_team", count="exact")
        .eq("league", "SERIE_A")
        .eq("season", CURRENT_SEASON)
        .gte("match_date", CURRENT_SEASON_START.isoformat())
        .lte("match_date", CURRENT_SEASON_END.isoformat())
        .lt("match_date", cutoff.isoformat())
        .order("match_date")
        .order("home_team")
        .order("away_team")
        .range(0, MAX_COMPLETED_METADATA_ROWS - 1)
        .execute()
    )
    page = getattr(response, "data", None)
    if not isinstance(page, list):
        raise ValueError("Supabase feature-source gate returned malformed event metadata")
    total_rows = getattr(response, "count", None)
    if type(total_rows) is not int or total_rows < 0:
        raise ValueError("Supabase feature-source gate did not return an exact total row count")
    if total_rows > MAX_COMPLETED_METADATA_ROWS:
        raise ValueError("Supabase feature-source gate exceeded the frozen single-response safety bound")
    if len(page) != total_rows:
        raise ValueError("Supabase feature-source gate returned an incomplete or oversized single response")
    for row in page:
        if not isinstance(row, Mapping) or set(row) != {"match_date", "home_team", "away_team"}:
            raise ValueError("Supabase feature-source gate returned fields outside the identity-only allowlist")
        match_day = _metadata_match_date(row["match_date"])
        if not (CURRENT_SEASON_START <= match_day <= CURRENT_SEASON_END) or match_day >= cutoff:
            raise ValueError("Supabase feature-source gate returned a same-day, future, or out-of-season identity")
    return completed_primary_event_identities(page, before_date=cutoff)


def read_completed_primary_event_count(client: Any, *, now: datetime) -> int:
    return len(read_completed_primary_event_identity_set(client, now=now))


def _decode_current_source_field(value: bytes) -> str:
    """Decode one already-bounded identity/date field, never an opaque row tail."""
    return value.decode("utf-8")


def _decode_current_source_header(value: bytes) -> str:
    """Decode the header only; it contains names, not match outcomes."""
    return value.decode("utf-8-sig")


def _decode_current_source_row(value: bytes) -> str:
    """Decode a full row only after its date prefix proves it is prior-day."""
    return value.decode("utf-8")


def _csv_prefix_fields(line: bytes, *, field_count: int) -> list[str]:
    """Parse and decode only the first CSV fields, stopping at the date prefix.

    This byte-level parser deliberately does not decode, tokenize, or pass a
    same-day/future row tail to any text/CSV parser. Football-Data rows are
    physical-line delimited; malformed prefixes fail closed.
    """
    if not isinstance(line, bytes):
        raise ValueError("CSV prefix row must be raw bytes")
    if type(field_count) is not int or field_count < 1:
        raise ValueError("CSV prefix field count must be a positive exact integer")
    fields: list[str] = []
    value = bytearray()
    in_quotes = False
    after_quote = False
    field_started = False
    index = 0
    while index < len(line):
        char = line[index]
        if in_quotes:
            if char == 34:
                if index + 1 < len(line) and line[index + 1] == 34:
                    value.append(34)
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
            if char == 44:
                fields.append(_decode_current_source_field(bytes(value)))
                value = bytearray()
                after_quote = False
                field_started = False
                index += 1
                if len(fields) == field_count:
                    return fields
                continue
            if char in (10, 13):
                break
            raise ValueError("malformed CSV field after closing quote in date prefix")
        if char == 44:
            fields.append(_decode_current_source_field(bytes(value)))
            value = bytearray()
            field_started = False
            index += 1
            if len(fields) == field_count:
                return fields
            continue
        if char == 34:
            if field_started or value:
                raise ValueError("malformed CSV quote in date prefix")
            in_quotes = True
            field_started = True
            index += 1
            continue
        if char in (10, 13):
            break
        value.append(char)
        field_started = True
        index += 1
    if in_quotes:
        raise ValueError("unterminated quoted CSV field in date prefix")
    fields.append(_decode_current_source_field(bytes(value)))
    if len(fields) < field_count:
        raise ValueError("current-season source row lacks fixture date prefix")
    return fields


def validate_current_season_csv(
    raw: bytes, *, captured_at: datetime
) -> tuple[pd.DataFrame, int, int]:
    """Return completed prior-day rows without tokenizing same-day/future row tails.

    The raw bytes are retained unchanged for SHA/provenance. Parsing reads the
    header and date prefix first; result/stat fields are fully parsed only for
    rows strictly before the UTC capture date. The returned frame contains only
    completed prior-day fixtures and the original V2 source columns.
    """
    if (
        not isinstance(captured_at, datetime)
        or captured_at.tzinfo is None
        or captured_at.utcoffset() is None
    ):
        raise ValueError("current-season source capture clock must have a real UTC offset")
    if not isinstance(raw, (bytes, bytearray)) or not raw or len(raw) > MAX_CURRENT_CSV_BYTES:
        raise ValueError("current-season CSV is empty or exceeds size limit")
    try:
        raw_stream = BytesIO(bytes(raw))
        header_line = raw_stream.readline()
        if not header_line:
            raise StopIteration
        header = next(csv.reader([_decode_current_source_header(header_line)], strict=True))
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
    if date_index > 1 or any(column != "Div" for column in header[:date_index]):
        raise ValueError("current-season Date column must follow only the optional Div field")
    if date_index >= len(header) - 1:
        raise ValueError("current-season Date column must precede result/stat fields")

    cutoff = captured_at.astimezone(timezone.utc).date()
    completed_rows: list[dict[str, Any]] = []
    total_source_rows = 0
    for line in raw_stream:
        if not line.strip():
            continue
        total_source_rows += 1
        prefix = _csv_prefix_fields(line, field_count=date_index + 1)
        date_text = prefix[date_index].strip()
        if not date_text:
            raise ValueError("current-season source row has missing fixture date")
        try:
            fixture_day = _parse_current_season_date(date_text)
        except ValueError as exc:
            raise ValueError(
                "current-season source contains an invalid date-only DD/MM/YYYY fixture date"
            ) from exc

        # Do not pass a same-day/future row tail to csv.reader at all. In
        # particular, do not inspect FTR, goals, corners, or cards for those rows.
        if fixture_day >= cutoff:
            continue

        try:
            # Only prior-day rows reach the full UTF-8 decoder and CSV parser.
            decoded_line = _decode_current_source_row(line)
            row = next(csv.reader([decoded_line], strict=True))
        except (csv.Error, StopIteration) as exc:
            raise ValueError("current-season source CSV is malformed") from exc
        if len(row) <= last_required_index:
            raise ValueError("completed current-season source row lacks required V2 fields")
        if row[date_index].strip() != date_text:
            raise ValueError("completed current-season source date prefix is inconsistent")
        result_code = row[positions["FTR"]].strip().upper()
        if result_code not in ("H", "D", "A"):
            populated = any(
                row[positions[field]].strip()
                for field in ("FTHG", "FTAG", "HC", "AC", "HY", "AY", "HR", "AR")
            )
            if populated:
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
        parsed_counts = completed[field].map(_parse_current_season_count)
        if parsed_counts.isna().any():
            raise ValueError(
                "completed current-season match has missing/invalid "
                + field
                + "; expected an exact nonnegative integer token"
            )
        completed[field] = parsed_counts.astype("int64")
    if ((completed["FTHG"] > completed["FTAG"]) != (completed["FTR"] == "H")).any() or (
        (completed["FTHG"] < completed["FTAG"]) != (completed["FTR"] == "A")
    ).any():
        raise ValueError("current-season result does not match full-time goals")
    identities = []
    for _, row in completed.iterrows():
        home = _canonical_team(row["HomeTeam"])
        away = _canonical_team(row["AwayTeam"])
        if home == away:
            raise ValueError("current-season fixture has identical canonical teams")
        identities.append((row["_parsed_date"].isoformat(), home, away))
    if len(identities) != len(set(identities)):
        raise ValueError("current-season source has duplicate fixture identities")
    completed["Date"] = completed["_parsed_date"].map(
        lambda value: value.strftime("%d/%m/%Y")
    )
    result = completed.loc[:, list(REQUIRED_COLUMNS)].copy()
    excluded_rows = total_source_rows - len(result)
    return result, excluded_rows, total_source_rows


def _validate_current_source_response(response: Any) -> None:
    """Require the exact source URL and an unredirected HTTP 200 response."""
    history = getattr(response, "history", None)
    if (
        getattr(response, "status_code", None) != 200
        or getattr(response, "url", None) != CURRENT_URL
        or not isinstance(history, (list, tuple))
        or history
    ):
        raise ValueError("current-season source response must be exact HTTP 200 without redirects")


def _read_bounded_current_source_response(response: Any) -> bytes:
    """Read only identity-encoded bytes under the fixed source-size limit."""
    headers = getattr(response, "headers", {})
    if not isinstance(headers, Mapping):
        raise ValueError("current-season source response headers are malformed")
    content_encoding = headers.get("Content-Encoding")
    if content_encoding is not None:
        encoding_token = str(content_encoding).strip().lower()
        if encoding_token not in ("", "identity"):
            raise ValueError("current-season source response has unsupported Content-Encoding")

    declared_length = headers.get("Content-Length")
    expected_length: int | None = None
    if declared_length is not None:
        length_token = str(declared_length).strip()
        if not length_token.isascii() or not length_token.isdecimal():
            raise ValueError("current-season source response has invalid Content-Length")
        expected_length = int(length_token)
        if expected_length > MAX_CURRENT_CSV_BYTES:
            raise ValueError("current-season source response exceeds byte limit")

    iter_content = getattr(response, "iter_content", None)
    if not callable(iter_content):
        raise ValueError("current-season source response does not support bounded streaming")
    body = bytearray()
    for chunk in iter_content(chunk_size=64 * 1024):
        if not chunk:
            continue
        if not isinstance(chunk, (bytes, bytearray)):
            raise ValueError("current-season source response chunk is not bytes")
        if len(body) + len(chunk) > MAX_CURRENT_CSV_BYTES:
            raise ValueError("current-season source response exceeds byte limit")
        body.extend(chunk)
    if not body:
        raise ValueError("current-season source response is empty")
    if expected_length is not None and len(body) != expected_length:
        raise ValueError("current-season source response Content-Length does not match received bytes")
    return bytes(body)


def capture_source_archive(
    *,
    output_dir: Path,
    client: Any,
    now: datetime,
    get=requests.get,
    history_fetch=fetch_public_history,
    clock=lambda: datetime.now(timezone.utc),
) -> dict:
    """Capture the ten frozen historical seasons plus the gated current-season source."""
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("source capture clock must have a real UTC offset")
    at = now.astimezone(timezone.utc)
    metadata_identities = read_completed_primary_event_identity_set(client, now=at)
    gate_count = len(metadata_identities)
    if gate_count < MIN_COMPLETED_FEATURE_SOURCE_EVENTS:
        raise RuntimeError(
            "current-form feature-source gate closed: "
            f"{gate_count} completed primary events < {MIN_COMPLETED_FEATURE_SOURCE_EVENTS}; "
            "no current-season source request was made"
        )
    response = get(
        CURRENT_URL,
        timeout=30,
        allow_redirects=False,
        stream=True,
        headers={"Accept-Encoding": "identity"},
    )
    try:
        _validate_current_source_response(response)
        raw = _read_bounded_current_source_response(response)
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            close()
    observed_raw = clock()
    if not isinstance(observed_raw, datetime) or observed_raw.tzinfo is None or observed_raw.utcoffset() is None:
        raise ValueError("current-season source observation clock must have a real UTC offset")
    observed_at = observed_raw.astimezone(timezone.utc)
    if observed_at < at:
        raise ValueError("current-season source observation time predates feature-source gate check")
    current_rows, excluded_rows, total_source_rows = validate_current_season_csv(raw, captured_at=observed_at)
    if len(current_rows) < MIN_COMPLETED_FEATURE_SOURCE_EVENTS:
        raise RuntimeError(
            "public current-season source has fewer completed prior-day matches than the feature-source gate"
        )
    csv_identities = current_season_event_identities(current_rows)
    if metadata_identities != csv_identities:
        missing_from_csv = len(metadata_identities - csv_identities)
        extra_in_csv = len(csv_identities - metadata_identities)
        raise RuntimeError(
            "current-form source fixture identity mismatch: "
            f"{missing_from_csv} Supabase metadata fixtures absent from CSV; "
            f"{extra_in_csv} CSV fixtures absent from Supabase metadata"
        )
    metadata_identity_sha256 = event_identity_set_sha256(metadata_identities)
    csv_identity_sha256 = event_identity_set_sha256(csv_identities)

    output_dir = Path(output_dir)
    if output_dir.is_symlink():
        raise ValueError("source archive output directory cannot be a symlink")
    if output_dir.exists() and (not output_dir.is_dir() or any(output_dir.iterdir())):
        raise ValueError("source archive output directory must be empty")
    output_dir.mkdir(parents=True, exist_ok=True)
    old_history, old_audit = history_fetch(get=get, capture_dir=output_dir)
    if old_history.empty or len(old_audit) != len(_source_codes()):
        raise ValueError("original frozen historical source archive incomplete")
    current_source_sha256 = hashlib.sha256(raw).hexdigest()
    archived_current_csv = current_rows.to_csv(index=False, lineterminator="\n").encode("utf-8")
    if tuple(current_rows.columns) != REQUIRED_COLUMNS or not archived_current_csv:
        raise ValueError("current-form safe archive serialization failed")
    archived_current_sha256 = hashlib.sha256(archived_current_csv).hexdigest()
    audits = list(old_audit) + [{
        "season_code": CURRENT_CODE,
        "season": CURRENT_SEASON,
        "source_url": CURRENT_URL,
        "archived_source_name": CURRENT_FILENAME,
        "csv_sha256": archived_current_sha256,
        "source_response_sha256": current_source_sha256,
        "source_response_bytes": len(raw),
        "raw_source_response_archived": False,
        "same_day_or_future_result_fields_archived": False,
        "archived_rows": len(current_rows),
        "source_observed_at_utc": observed_at.isoformat(),
        "completed_source_rows": len(current_rows),
        "total_source_rows": total_source_rows,
        "excluded_incomplete_same_day_or_future_rows": excluded_rows,
        "parser_mode": "DATE_PREFIX_ONLY_BEFORE_FULL_ROW_PARSE",
        "same_day_or_future_row_tails_tokenized": False,
    }]
    if any(item["season_code"] == CURRENT_CODE for item in old_audit):
        raise ValueError("current season unexpectedly appeared in frozen old-season source list")
    archive_created_raw = clock()
    if not isinstance(archive_created_raw, datetime) or archive_created_raw.tzinfo is None or archive_created_raw.utcoffset() is None:
        raise ValueError("source archive creation clock must have a real UTC offset")
    archive_created_at = archive_created_raw.astimezone(timezone.utc)
    if archive_created_at < observed_at:
        raise ValueError("source archive creation time predates current-season source observation")
    current_path = output_dir / CURRENT_FILENAME
    current_path.write_bytes(archived_current_csv)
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
        "current_season_source_sha256": current_source_sha256,
        "current_season_source_response_bytes": len(raw),
        "current_season_raw_source_response_archived": False,
        "current_season_same_day_or_future_result_fields_archived": False,
        "current_season_archive_policy": "COMPLETED_PRIOR_DAY_ROWS_ONLY",
        "current_season_archived_csv_sha256": archived_current_sha256,
        "current_season_archived_csv_rows": len(current_rows),
        "current_season_parser_mode": "DATE_PREFIX_ONLY_BEFORE_FULL_ROW_PARSE",
        "same_day_or_future_result_fields_tokenized": False,
        "current_season_source_observed_at_utc": observed_at.isoformat(),
        "current_season_completed_prior_day_rows": len(current_rows),
        "current_season_total_csv_rows": total_source_rows,
        "current_season_excluded_incomplete_same_day_or_future_rows": excluded_rows,
        "feature_source_gate": {
            "type": "CURRENT_FORM_FEATURE_INPUT_ONLY",
            "primary_league": "SERIE_A",
            "season": CURRENT_SEASON,
            "minimum_completed_primary_events": MIN_COMPLETED_FEATURE_SOURCE_EVENTS,
            "observed_completed_primary_events": gate_count,
            "checked_at_utc": at.isoformat(),
            "metadata_fields_read": ["match_date", "home_team", "away_team"],
            "score_or_result_fields_selected_for_gate": False,
            "metadata_event_identity_sha256": metadata_identity_sha256,
            "csv_event_identity_sha256": csv_identity_sha256,
            "gate_fixture_identity_count": gate_count,
            "gate_fixture_identity_sha256": metadata_identity_sha256,
            "event_identity_sets_match": True,
            "passed": True,
        },
        "feature_policy": {
            "use_current_season_matches_only_as_lagged_features": True,
            "same_calendar_day_matches_excluded": True,
            "future_or_unplayed_fixtures_used": False,
            "same_day_or_future_result_fields_tokenized": False,
            "same_day_or_future_result_fields_archived": False,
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


def main() -> None:
    require_v2_current_form_access()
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
        output_dir=args.output_dir, client=client, now=datetime.now(timezone.utc)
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
