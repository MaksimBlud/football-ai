"""Gate-controlled, no-cost current-form source capture for frozen Serie A V2.

The source is used only as lagged features for future fixtures. It does not
read target scores for evaluation, fit/select weights, write Supabase, or call
a paid odds provider. A separate prospective-evaluation gate remains closed
until 30 eligible forecasts from this new forward-only cohort have completed.
"""
from __future__ import annotations

import argparse
from datetime import date, datetime, timezone
import hashlib
from io import BytesIO
import json
import os
import tempfile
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
WORKFLOW_PATH = ".github/workflows/serie-a-v2-current-form-source-capture.yml"
SCHEMA_VERSION = "SERIE_A_V2_CURRENT_FORM_SOURCE_CAPTURE_V1"
CURRENT_CODE = SERIE_A_RUNTIME_CONFIG.finished_results_source.season_code
CURRENT_SEASON = SERIE_A_RUNTIME_CONFIG.finished_results_source.season
CURRENT_URL = f"{PUBLIC_BASE}/{CURRENT_CODE}/{SERIE_A_RUNTIME_CONFIG.finished_results_source.competition_code}.csv"
CURRENT_FILENAME = f"serie_a_{CURRENT_CODE}.csv"
MANIFEST_FILENAME = "serie_a_v2_current_form_source_manifest.json"
PROTOCOL_PATH = Path(__file__).resolve().parent / "experiments" / "market_anchor_1x2_v2_protocol.json"
PREREGISTERED_PROTOCOL_BLOB_SHA1 = "65729e9639720e67624c1481190aa22ae606f151"
MIN_COMPLETED_FEATURE_SOURCE_EVENTS = FIRST_OUTCOME_READ_GATE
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


def event_identity_set_sha256(identities: set[tuple[str, str, str]]) -> str:
    """Hash sorted date/home/away identities without storing outcome fields."""
    payload = json.dumps(sorted(identities), separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(payload.encode("ascii")).hexdigest()


def current_season_event_identities(frame: pd.DataFrame) -> set[tuple[str, str, str]]:
    """Extract only date/team identity from an already validated completed CSV frame."""
    required = {"Date", "HomeTeam", "AwayTeam"}
    if not required.issubset(frame.columns):
        raise ValueError("current-season CSV lacks fixture identity fields")
    identities: set[tuple[str, str, str]] = set()
    for _, row in frame.iterrows():
        parsed_date = pd.to_datetime(
            row["Date"], dayfirst=True, format="%d/%m/%Y", errors="raise"
        ).date()
        home = _canonical_team(row["HomeTeam"])
        away = _canonical_team(row["AwayTeam"])
        if home == away:
            raise ValueError("current-season CSV has identical canonical teams")
        identities.add((parsed_date.isoformat(), home, away))
    if len(identities) != len(frame):
        raise ValueError("current-season CSV identity set is not unique")
    return identities


def _read_completed_primary_event_metadata_unchecked(
    client: Any, *, now: datetime, _authorization: object | None = None
) -> list[dict[str, Any]]:
    """Read one bounded identity-only response; requires the capture capability."""
    _require_source_capture_internal_authority(_authorization)
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("feature-source gate clock must have a real UTC offset")
    captured = now.astimezone(timezone.utc)
    cutoff = captured.date()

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

    allowed_fields = {"match_date", "home_team", "away_team"}
    for row in page:
        if not isinstance(row, Mapping) or set(row) != allowed_fields:
            raise ValueError("Supabase feature-source gate returned fields outside the identity-only allowlist")
        match_day = _metadata_match_date(row["match_date"])
        if not (CURRENT_SEASON_START <= match_day <= CURRENT_SEASON_END) or match_day >= cutoff:
            raise ValueError("Supabase feature-source gate returned a same-day, future, or out-of-season identity")
    completed_primary_event_identities(page, before_date=cutoff)
    return page

def _read_completed_primary_event_count_unchecked(
    client: Any, *, now: datetime, _authorization: object | None = None
) -> int:
    """Compatibility count helper; never selects scores or result fields."""
    rows = _read_completed_primary_event_metadata_unchecked(
        client, now=now, _authorization=_authorization
    )
    return len(completed_primary_event_identities(rows, before_date=now.astimezone(timezone.utc).date()))


def _read_completed_primary_event_count(client: Any, *, now: datetime) -> int:
    """Guard direct metadata reads before touching the supplied client."""
    _require_current_form_source_capture_access()
    return _read_completed_primary_event_count_unchecked(
        client, now=now, _authorization=_SOURCE_CAPTURE_INTERNAL_AUTHORITY
    )


def read_completed_primary_event_metadata(client: Any, *, now: datetime) -> list[dict[str, Any]]:
    """Read only fixture identity metadata after owner hold and provider rights checks."""
    _require_current_form_source_capture_access()
    return _read_completed_primary_event_metadata_unchecked(
        client, now=now, _authorization=_SOURCE_CAPTURE_INTERNAL_AUTHORITY
    )


def read_completed_primary_event_count(client: Any, *, now: datetime) -> int:
    """Read only fixture metadata after owner hold and provider source-capture clearance."""
    rows = read_completed_primary_event_metadata(client, now=now)
    return len(completed_primary_event_identities(rows, before_date=now.astimezone(timezone.utc).date()))


def validate_current_season_csv(raw: bytes, *, captured_at: datetime) -> tuple[pd.DataFrame, int]:
    """Return only completed, fully observed rows strictly before capture day.

    Football-Data is date-only. Same-day results are excluded because no reliable
    kickoff clock is available. Unplayed future rows may exist in the CSV but
    are never converted to features. The returned frame contains no incomplete
    fixtures and exactly the original V2 builder's required columns.
    """
    if captured_at.tzinfo is None:
        raise ValueError("current-season source capture clock must be timezone-aware")
    if not raw or len(raw) > MAX_CURRENT_CSV_BYTES:
        raise ValueError("current-season CSV is empty or exceeds size limit")
    frame = pd.read_csv(BytesIO(raw), low_memory=False)
    missing = set(REQUIRED_COLUMNS) - set(frame.columns)
    if missing:
        raise ValueError("current-season source lacks required original V2 statistics: "
                         + ", ".join(sorted(missing)))
    nonblank_dates = frame["Date"].notna()
    parsed_dates = pd.to_datetime(frame["Date"], dayfirst=True, format="mixed", errors="coerce")
    if parsed_dates.loc[nonblank_dates].isna().any():
        raise ValueError("current-season source contains an unparseable fixture date")
    frame = frame.loc[nonblank_dates].copy()
    frame["_parsed_date"] = parsed_dates.loc[nonblank_dates].dt.date
    cutoff = captured_at.astimezone(timezone.utc).date()
    ftr = frame["FTR"].fillna("").astype(str).str.strip().str.upper()
    valid_result = ftr.isin(("H", "D", "A"))
    future_completed = frame["_parsed_date"].gt(cutoff) & valid_result
    if future_completed.any():
        raise ValueError("current-season source contains a completed result after capture date")
    completed = frame.loc[frame["_parsed_date"].lt(cutoff) & valid_result].copy()
    completed["FTR"] = ftr.loc[completed.index]
    if completed.empty:
        raise ValueError("current-season source has no completed prior-day matches")
    for field in NUMERIC_COLUMNS:
        completed[field] = pd.to_numeric(completed[field], errors="coerce")
        if completed[field].isna().any() or (completed[field] < 0).any():
            raise ValueError("completed current-season match has missing/invalid " + field)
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
    return result, len(frame) - len(completed)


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

    metadata_rows = _read_completed_primary_event_metadata_unchecked(
        client, now=at, _authorization=_SOURCE_CAPTURE_INTERNAL_AUTHORITY
    )
    metadata_identities = completed_primary_event_identities(
        metadata_rows, before_date=at.date()
    )
    gate_count = len(metadata_identities)
    if not outcome_read_permitted(gate_count):
        raise RuntimeError(
            "current-form feature-source gate closed by preregistered V2 outcome-read gate: "
            f"{gate_count} completed primary events < {FIRST_OUTCOME_READ_GATE}; "
            "no current-season source request was made"
        )

    # Stage beside the destination so the final directory rename is atomic.
    # Current CSV identity equality is checked before any historical CSV download.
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
            metadata_identities=metadata_identities,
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
    metadata_identities: set[tuple[str, str, str]],
    access: Mapping[str, Any],
    get=requests.get,
    history_fetch=fetch_public_history,
    clock=lambda: datetime.now(timezone.utc),
    _authorization: object | None = None,
) -> dict:
    """Build source bytes only when called with the orchestrator capability."""
    _require_source_capture_internal_authority(_authorization)
    if len(metadata_identities) != gate_count or gate_count < MIN_COMPLETED_FEATURE_SOURCE_EVENTS:
        raise ValueError("current-form metadata identity set differs from its frozen gate count")

    response = get(CURRENT_URL, timeout=30, allow_redirects=False)
    response.raise_for_status()
    if response.status_code != 200:
        raise RuntimeError("current-season source requires HTTP 200 without redirects")
    if getattr(response, "url", None) != CURRENT_URL:
        raise ValueError("current-season source response URL differs from configured URL")
    raw = response.content
    observed_at = _clock_utc(clock, field="current-season source observation clock")
    current_rows, excluded_rows = validate_current_season_csv(raw, captured_at=observed_at)
    csv_identities = current_season_event_identities(current_rows)
    if metadata_identities != csv_identities:
        missing_from_csv = len(metadata_identities - csv_identities)
        extra_in_csv = len(csv_identities - metadata_identities)
        raise RuntimeError(
            "current-form source fixture identity mismatch: "
            f"{missing_from_csv} Supabase metadata fixtures absent from CSV; "
            f"{extra_in_csv} CSV fixtures absent from Supabase metadata"
        )
    if len(current_rows) < MIN_COMPLETED_FEATURE_SOURCE_EVENTS:
        raise RuntimeError(
            "public current-season source has fewer completed prior-day matches than the feature-source gate"
        )
    metadata_identity_sha256 = event_identity_set_sha256(metadata_identities)
    csv_identity_sha256 = event_identity_set_sha256(csv_identities)

    # Historical downloads are deliberately after exact identity reconciliation.
    output_dir.mkdir(parents=True, exist_ok=True)
    old_history, old_audit = history_fetch(get=get, capture_dir=output_dir)
    if old_history.empty or len(old_audit) != len(_source_codes()):
        raise ValueError("original frozen historical source archive incomplete")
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
        "total_source_rows": int(pd.read_csv(BytesIO(raw), low_memory=False).shape[0]),
        "excluded_incomplete_or_same_day_rows": excluded_rows,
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
        "current_season_total_csv_rows": audits[-1]["total_source_rows"],
        "current_season_excluded_incomplete_or_same_day_rows": excluded_rows,
        "preregistered_outcome_read_gate": {
            **preregistered_gate,
            "observed_completed_primary_events": gate_count,
            "checked_at_utc": at.isoformat(),
            "metadata_fields_read": ["match_date", "home_team", "away_team"],
            "score_or_result_fields_selected_for_gate": False,
            "passed": outcome_read_permitted(gate_count),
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
            "metadata_event_identity_sha256": metadata_identity_sha256,
            "csv_event_identity_sha256": csv_identity_sha256,
            "matched_event_identity_count": len(metadata_identities),
            "gate_fixture_identity_count": len(metadata_identities),
            "gate_fixture_identities": [list(identity) for identity in sorted(metadata_identities)],
            "gate_fixture_identity_sha256": metadata_identity_sha256,
            "event_identity_sets_match": metadata_identities == csv_identities,
            "uses_exact_preregistered_outcome_read_gate": True,
            "protocol_blob_sha1": preregistered_gate["protocol_blob_sha1"],
            "passed": outcome_read_permitted(gate_count),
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
    """Capture only after provider source rights and private artifact storage are verified."""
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
