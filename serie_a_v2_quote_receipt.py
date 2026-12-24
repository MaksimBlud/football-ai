"""Collector-side immutable receipt for original V2 pre-match quote rows.

The receipt contains identities, timestamps and SHA-256 commitments only; it never
contains odds, probabilities, provider payloads or match outcomes.
"""
from __future__ import annotations

from datetime import datetime, timezone
from io import BytesIO
import hashlib
import json
import math
from pathlib import Path
import re
from typing import Any, Mapping
import zipfile

SCHEMA_VERSION = "SERIE_A_V2_IMMUTABLE_QUOTE_RECEIPT_V2"
ARTIFACT_NAME = "serie-a-quote-capture-receipt"
FILENAME = "serie_a_quote_receipt.json"
MAX_ARCHIVE_BYTES = 1_000_000
MAX_JSON_BYTES = 500_000
MAX_ROWS = 5_000

ROW_FIELDS = (
    "created_at",
    "event_id",
    "league",
    "home_team",
    "away_team",
    "commence_time_utc",
    "snapshot_time_utc",
    "home_odds",
    "draw_odds",
    "away_odds",
)
ENTRY_FIELDS = {
    "event_id",
    "snapshot_time_utc",
    "commence_time_utc",
    "created_at",
    "provider_last_update_min_utc",
    "provider_last_update_max_utc",
    "provider_bookmaker_count",
    "provider_updates",
    "provider_update_manifest_sha256",
    "row_sha256",
}
PROVIDER_UPDATE_FIELDS = {"provider_updates", "provider_update_manifest_sha256"}
PROVIDER_UPDATE_ENTRY_FIELDS = {"bookmaker_key", "last_update_utc"}
PROVIDER_NAME = "THE_ODDS_API"
MAX_PROVIDER_UPDATES_PER_EVENT = 100
RECEIPT_FIELDS = {
    "schema_version",
    "collector_run_id",
    "collector_run_attempt",
    "collector_head_sha",
    "row_count",
    "rows",
    "receipt_sha256",
}
FORBIDDEN_FIELDS = {
    "home_goals", "away_goals", "home_score", "away_score", "score",
    "result", "outcome", "settled_at", "settlement", "profit", "pnl",
}


def _canonical_json(value: Any) -> str:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    )


def _parse_utc(value: Any) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("quote receipt timestamp must be a non-empty string")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("quote receipt timestamps must be offset-aware")
    return parsed.astimezone(timezone.utc)


def _iso(value: Any) -> str:
    return _parse_utc(value).isoformat()


def _text(row: Mapping[str, Any], key: str) -> str:
    value = row.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"quote receipt row has invalid {key}")
    return value.strip()


def _price(row: Mapping[str, Any], key: str) -> float:
    value = row.get(key)
    if isinstance(value, bool) or value is None:
        raise ValueError(f"quote receipt row has invalid {key}")
    number = float(value)
    if not math.isfinite(number) or number <= 1:
        raise ValueError(f"quote receipt row has invalid {key}")
    return number


def _parse_provider_update_utc(value: Any) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ValueError("provider last_update must be an explicit-offset timestamp")
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError as exc:
        raise ValueError("provider last_update must be an explicit-offset timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("provider last_update must be an explicit-offset timestamp")
    return parsed.astimezone(timezone.utc)


def _provider_update_projection(
    metadata: Mapping[str, Any],
    *,
    event_id: str,
    snapshot: datetime,
    kickoff: datetime,
) -> dict[str, Any]:
    """Normalize and verify the metadata-only market-level update manifest."""
    if not isinstance(metadata, Mapping) or set(metadata) != PROVIDER_UPDATE_FIELDS:
        raise ValueError("quote receipt provider update metadata fields are not exact")
    updates = metadata.get("provider_updates")
    if (
        not isinstance(updates, list)
        or not updates
        or len(updates) > MAX_PROVIDER_UPDATES_PER_EVENT
    ):
        raise ValueError("quote receipt provider update list is empty or oversized")

    normalized = []
    seen = set()
    for item in updates:
        if not isinstance(item, Mapping) or set(item) != PROVIDER_UPDATE_ENTRY_FIELDS:
            raise ValueError("quote receipt provider update entry schema is malformed")
        key = _text(item, "bookmaker_key")
        if key in seen:
            raise ValueError("quote receipt provider update contains duplicate bookmakers")
        seen.add(key)
        updated_at = _parse_provider_update_utc(item.get("last_update_utc"))
        if updated_at > snapshot or updated_at >= kickoff:
            raise ValueError("provider last_update is after the local snapshot or kickoff")
        normalized.append({
            "bookmaker_key": key,
            "last_update_utc": updated_at.isoformat(),
        })
    normalized.sort(key=lambda item: (item["bookmaker_key"], item["last_update_utc"]))

    manifest = {
        "provider": PROVIDER_NAME,
        "market_key": "h2h",
        "event_id": event_id,
        "updates": normalized,
    }
    digest = hashlib.sha256(_canonical_json(manifest).encode("utf-8")).hexdigest()
    claimed = metadata.get("provider_update_manifest_sha256")
    if not isinstance(claimed, str) or not re.fullmatch(r"[0-9a-f]{64}", claimed):
        raise ValueError("quote receipt provider update manifest SHA-256 is malformed")
    if claimed != digest:
        raise ValueError("quote receipt provider update manifest SHA-256 mismatch")

    update_times = [_parse_utc(item["last_update_utc"]) for item in normalized]
    return {
        "provider_updates": normalized,
        "provider_update_manifest_sha256": digest,
        "provider_last_update_min_utc": min(update_times).isoformat(),
        "provider_last_update_max_utc": max(update_times).isoformat(),
        "provider_bookmaker_count": len(normalized),
    }


def _projection(row: Mapping[str, Any]) -> dict[str, Any]:
    if not isinstance(row, Mapping):
        raise ValueError("quote receipt row must be an object")
    if FORBIDDEN_FIELDS.intersection(row):
        raise ValueError("quote receipt must never contain outcome fields")
    missing = set(ROW_FIELDS).difference(row)
    if missing:
        raise ValueError(f"quote receipt row is missing fields: {sorted(missing)}")
    if _text(row, "league") != "SERIE_A":
        raise ValueError("quote receipt accepts Serie A rows only")
    event_id = _text(row, "event_id")
    home = _text(row, "home_team")
    away = _text(row, "away_team")
    if home.casefold() == away.casefold():
        raise ValueError("quote receipt row has identical home and away teams")
    snapshot = _iso(row["snapshot_time_utc"])
    created = _iso(row["created_at"])
    kickoff = _iso(row["commence_time_utc"])
    if not _parse_utc(snapshot) < _parse_utc(created) < _parse_utc(kickoff):
        raise ValueError("quote receipt row must satisfy snapshot < created_at < kickoff")
    return {
        "created_at": created,
        "event_id": event_id,
        "league": "SERIE_A",
        "home_team": home,
        "away_team": away,
        "commence_time_utc": kickoff,
        "snapshot_time_utc": snapshot,
        "home_odds": _price(row, "home_odds"),
        "draw_odds": _price(row, "draw_odds"),
        "away_odds": _price(row, "away_odds"),
    }


def quote_row_sha256(row: Mapping[str, Any]) -> str:
    """Hash the exact safe quote projection used by the original V2 forward reader."""
    payload = _canonical_json(_projection(row)).encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def build_quote_receipt(
    persisted_rows: list[Mapping[str, Any]],
    *,
    run_id: int,
    run_attempt: int,
    head_sha: str,
    provider_update_metadata_by_event: Mapping[str, Mapping[str, Any]],
) -> dict[str, Any]:
    """Bind persisted quote rows to market-level provider update timestamps."""
    if not isinstance(persisted_rows, list) or not persisted_rows:
        raise ValueError("quote receipt requires persisted rows returned by Supabase")
    if len(persisted_rows) > MAX_ROWS:
        raise ValueError("quote receipt row count exceeds safety limit")
    if type(run_id) is not int or run_id <= 0:
        raise ValueError("quote receipt collector run id is invalid")
    if type(run_attempt) is not int or run_attempt <= 0:
        raise ValueError("quote receipt collector run attempt is invalid")
    if not isinstance(head_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", head_sha):
        raise ValueError("quote receipt collector head SHA is invalid")
    if not isinstance(provider_update_metadata_by_event, Mapping):
        raise ValueError("quote receipt requires provider update metadata by event")

    entries = []
    seen = set()
    batch_snapshot = None
    for row in persisted_rows:
        projected = _projection(row)
        if batch_snapshot is None:
            batch_snapshot = projected["snapshot_time_utc"]
        elif projected["snapshot_time_utc"] != batch_snapshot:
            raise ValueError("quote receipt rows must belong to one collector snapshot batch")
        key = (projected["event_id"], projected["snapshot_time_utc"])
        if key in seen:
            raise ValueError("quote receipt contains duplicate event observations")
        seen.add(key)
        provider_metadata = provider_update_metadata_by_event.get(projected["event_id"])
        provider = _provider_update_projection(
            provider_metadata,
            event_id=projected["event_id"],
            snapshot=_parse_utc(projected["snapshot_time_utc"]),
            kickoff=_parse_utc(projected["commence_time_utc"]),
        )
        entries.append({
            "event_id": projected["event_id"],
            "snapshot_time_utc": projected["snapshot_time_utc"],
            "commence_time_utc": projected["commence_time_utc"],
            "created_at": projected["created_at"],
            "provider_last_update_min_utc": provider["provider_last_update_min_utc"],
            "provider_last_update_max_utc": provider["provider_last_update_max_utc"],
            "provider_bookmaker_count": provider["provider_bookmaker_count"],
            "provider_updates": provider["provider_updates"],
            "provider_update_manifest_sha256": provider["provider_update_manifest_sha256"],
            "row_sha256": hashlib.sha256(
                _canonical_json(projected).encode("utf-8")
            ).hexdigest(),
        })
    row_event_ids = {item[0] for item in seen}
    if set(provider_update_metadata_by_event) != row_event_ids:
        raise ValueError("provider update metadata event identities do not exactly match persisted quote rows")
    entries.sort(key=lambda item: (item["event_id"], item["snapshot_time_utc"]))
    payload = {
        "schema_version": SCHEMA_VERSION,
        "collector_run_id": run_id,
        "collector_run_attempt": run_attempt,
        "collector_head_sha": head_sha,
        "row_count": len(entries),
        "rows": entries,
    }
    payload["receipt_sha256"] = hashlib.sha256(
        _canonical_json(payload).encode("utf-8")
    ).hexdigest()
    return payload


def write_quote_receipt(
    receipt: Mapping[str, Any],
    *,
    output_path: Path = Path("artifacts") / FILENAME,
) -> Path:
    if not isinstance(receipt, Mapping):
        raise ValueError("quote receipt must be an object")
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    temporary = output_path.with_name(output_path.name + ".tmp")
    temporary.write_text(
        json.dumps(receipt, sort_keys=True, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    temporary.replace(output_path)
    return output_path


def verify_quote_receipt_archive(
    archive_bytes: bytes,
    *,
    artifact_digest: str,
    expected_run_id: int,
    expected_run_attempt: int,
    expected_head_sha: str,
    artifact_created_at: datetime,
    job_started_at: datetime,
    job_completed_at: datetime,
    source_parent_completed_at: datetime,
) -> dict[str, Any]:
    """Verify GitHub artifact digest, collector identity, receipt hash and all clocks."""
    if not isinstance(archive_bytes, bytes) or not archive_bytes:
        raise ValueError("quote receipt artifact is empty")
    if len(archive_bytes) > MAX_ARCHIVE_BYTES:
        raise ValueError("quote receipt artifact exceeds byte limit")
    if not isinstance(artifact_digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", artifact_digest):
        raise ValueError("quote receipt GitHub artifact digest is invalid")
    if hashlib.sha256(archive_bytes).hexdigest() != artifact_digest.split(":", 1)[1]:
        raise ValueError("quote receipt GitHub artifact digest mismatch")
    if type(expected_run_id) is not int or expected_run_id <= 0:
        raise ValueError("expected quote receipt run id is invalid")
    if type(expected_run_attempt) is not int or expected_run_attempt <= 0:
        raise ValueError("expected quote receipt run attempt is invalid")
    if not isinstance(expected_head_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", expected_head_sha):
        raise ValueError("expected quote receipt head SHA is invalid")

    clocks = (artifact_created_at, job_started_at, job_completed_at, source_parent_completed_at)
    if any(not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None for value in clocks):
        raise ValueError("quote receipt verification clocks must be timezone-aware")
    artifact_at, job_started, job_completed, source_completed = (
        value.astimezone(timezone.utc) for value in clocks
    )
    if not job_started < artifact_at <= job_completed:
        raise ValueError("quote receipt artifact must be created inside the completed collector job")

    try:
        with zipfile.ZipFile(BytesIO(archive_bytes), "r") as archive:
            infos = archive.infolist()
            allowed_names = {FILENAME, f"artifacts/{FILENAME}"}
            if len(infos) != 1 or infos[0].filename not in allowed_names:
                raise ValueError("quote receipt archive must contain exactly one frozen receipt file")
            if infos[0].file_size <= 0 or infos[0].file_size > MAX_JSON_BYTES:
                raise ValueError("quote receipt JSON size is invalid")
            raw = archive.read(infos[0])
    except zipfile.BadZipFile as exc:
        raise ValueError("quote receipt artifact is not a valid ZIP") from exc
    if len(raw) > MAX_JSON_BYTES:
        raise ValueError("quote receipt JSON exceeds byte limit")
    try:
        receipt = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ValueError("quote receipt is not valid UTF-8 JSON") from exc
    if not isinstance(receipt, dict) or set(receipt) != RECEIPT_FIELDS:
        raise ValueError("quote receipt schema fields are not exact")
    if receipt.get("schema_version") != SCHEMA_VERSION:
        raise ValueError("quote receipt schema version mismatch")
    if type(receipt.get("collector_run_id")) is not int or receipt["collector_run_id"] != expected_run_id:
        raise ValueError("quote receipt run id mismatch")
    if type(receipt.get("collector_run_attempt")) is not int or receipt["collector_run_attempt"] != expected_run_attempt:
        raise ValueError("quote receipt run attempt mismatch")
    if receipt.get("collector_head_sha") != expected_head_sha:
        raise ValueError("quote receipt head SHA mismatch")
    rows = receipt.get("rows")
    if (
        not isinstance(rows, list)
        or type(receipt.get("row_count")) is not int
        or receipt["row_count"] != len(rows)
        or not rows
        or len(rows) > MAX_ROWS
    ):
        raise ValueError("quote receipt row count is malformed")
    claimed_receipt_sha = receipt.get("receipt_sha256")
    if not isinstance(claimed_receipt_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", claimed_receipt_sha):
        raise ValueError("quote receipt SHA-256 is malformed")
    body = {key: value for key, value in receipt.items() if key != "receipt_sha256"}
    actual_receipt_sha = hashlib.sha256(_canonical_json(body).encode("utf-8")).hexdigest()
    if actual_receipt_sha != claimed_receipt_sha:
        raise ValueError("quote receipt SHA-256 mismatch")

    rows_by_key = {}
    ordered_keys = []
    for entry in rows:
        if not isinstance(entry, dict) or set(entry) != ENTRY_FIELDS:
            raise ValueError("quote receipt row entry schema is malformed")
        event_id = entry.get("event_id")
        if not isinstance(event_id, str) or not event_id.strip():
            raise ValueError("quote receipt row event id is invalid")
        snapshot = _parse_utc(entry.get("snapshot_time_utc"))
        created = _parse_utc(entry.get("created_at"))
        kickoff = _parse_utc(entry.get("commence_time_utc"))
        row_sha = entry.get("row_sha256")
        if not isinstance(row_sha, str) or not re.fullmatch(r"[0-9a-f]{64}", row_sha):
            raise ValueError("quote receipt row SHA-256 is malformed")
        if not (
            source_completed < job_started < snapshot < created < artifact_at
            and snapshot < kickoff
            and created < kickoff
        ):
            raise ValueError("quote receipt row violates source/job/snapshot/persistence/artifact chronology")
        provider = _provider_update_projection(
            {
                "provider_updates": entry.get("provider_updates"),
                "provider_update_manifest_sha256": entry.get("provider_update_manifest_sha256"),
            },
            event_id=event_id.strip(),
            snapshot=snapshot,
            kickoff=kickoff,
        )
        if (
            entry.get("provider_last_update_min_utc") != provider["provider_last_update_min_utc"]
            or entry.get("provider_last_update_max_utc") != provider["provider_last_update_max_utc"]
            or type(entry.get("provider_bookmaker_count")) is not int
            or entry.get("provider_bookmaker_count") != provider["provider_bookmaker_count"]
        ):
            raise ValueError("quote receipt provider update summary does not match its manifest")
        if not source_completed < _parse_utc(provider["provider_last_update_min_utc"]):
            raise ValueError("provider market last_update is not strictly after the source archive job")
        key = (event_id.strip(), snapshot.isoformat())
        if key in rows_by_key:
            raise ValueError("quote receipt contains duplicate event observations")
        ordered_keys.append(key)
        rows_by_key[key] = dict(
            entry,
            snapshot_time_utc=snapshot.isoformat(),
            created_at=created.isoformat(),
            commence_time_utc=kickoff.isoformat(),
            provider_updates=provider["provider_updates"],
            provider_last_update_min_utc=provider["provider_last_update_min_utc"],
            provider_last_update_max_utc=provider["provider_last_update_max_utc"],
            provider_bookmaker_count=provider["provider_bookmaker_count"],
            provider_update_manifest_sha256=provider["provider_update_manifest_sha256"],
        )
    if ordered_keys != sorted(ordered_keys):
        raise ValueError("quote receipt rows are not in canonical identity order")
    if len({key[1] for key in ordered_keys}) != 1:
        raise ValueError("quote receipt rows span multiple collector snapshot batches")
    return {
        "receipt_sha256": actual_receipt_sha,
        "row_count": len(rows_by_key),
        "rows_by_key": rows_by_key,
        "artifact_digest": artifact_digest,
        "artifact_created_at_utc": artifact_at.isoformat(),
    }


def verify_saved_quote_row(row: Mapping[str, Any], receipt_rows_by_key: Mapping[tuple[str, str], Mapping[str, Any]]) -> dict[str, Any]:
    """Require the current Supabase row to match the collector-time immutable commitment."""
    projected = _projection(row)
    key = (projected["event_id"], projected["snapshot_time_utc"])
    entry = receipt_rows_by_key.get(key)
    if not isinstance(entry, Mapping):
        raise ValueError("saved quote row has no matching collector receipt entry")
    actual = hashlib.sha256(_canonical_json(projected).encode("utf-8")).hexdigest()
    if actual != entry.get("row_sha256"):
        raise ValueError("saved quote row differs from immutable collector receipt")
    if (
        projected["commence_time_utc"] != entry.get("commence_time_utc")
        or projected["created_at"] != entry.get("created_at")
    ):
        raise ValueError("saved quote row timestamps differ from immutable collector receipt")
    return dict(entry)
