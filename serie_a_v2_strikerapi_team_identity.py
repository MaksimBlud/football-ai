"""Offline validator for a private StrikerAPI Serie A team-identity snapshot.

This module accepts exact request/response bytes captured by a separate private
client. It performs no HTTP, API-key, filesystem, database, model, or forecast
operations. The response is projected to team IDs and names only; match results,
scores, odds and statistics are rejected if present.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections.abc import Mapping, Sequence
from datetime import datetime, timezone
from typing import Any

from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG


SCHEMA_VERSION = "SERIE_A_V2_STRIKERAPI_TEAM_IDENTITY_V1"
MERGED_SCHEMA_VERSION = "SERIE_A_V2_STRIKERAPI_TEAM_IDENTITY_MERGED_V1"
PROVIDER = "StrikerAPI"
LEAGUE = "seriea"
TEAM_COUNT = 20
REQUEST_METHOD = "POST"
REQUEST_PATH = "/v1/list_teams"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
# Keep this exact map in parity with V2_HISTORICAL_TEAM_ALIASES in
# serie_a_v2_asof_feature_manifest.py. The test suite pins the two maps.
V2_HISTORICAL_TEAM_ALIASES = {"Atalanta BC": "Atalanta"}
_FORBIDDEN_OUTCOME_KEYS = frozenset({
    "score", "result", "goals", "corners", "odds",
    "home_score", "away_score", "home_ml", "draw_ml", "away_ml",
})


class TeamIdentityError(ValueError):
    """Raised when a team-identity snapshot cannot be verified."""


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise TeamIdentityError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> None:
    raise TeamIdentityError(f"non-finite JSON constant is not allowed: {value}")


def _parse_json(raw: bytes, label: str) -> Any:
    try:
        return json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_object,
            parse_constant=_reject_json_constant,
        )
    except TeamIdentityError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TeamIdentityError(f"{label} must be valid UTF-8 JSON") from exc


def _mapping(value: Any, label: str) -> Mapping[str, Any]:
    if not isinstance(value, Mapping):
        raise TeamIdentityError(f"{label} must be an object")
    return value


def _text(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise TeamIdentityError(f"{label} must be a non-empty string or integer")
    result = str(value).strip()
    if not result:
        raise TeamIdentityError(f"{label} must be a non-empty string or integer")
    return result


def _season(value: Any, label: str) -> int:
    text = _text(value, label)
    if not text.isdigit():
        raise TeamIdentityError(f"{label} must be a season-start year")
    return int(text)


def _utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str):
        raw = value.strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(raw)
        except ValueError as exc:
            raise TeamIdentityError(f"{label} must be an ISO-8601 timestamp") from exc
    else:
        raise TeamIdentityError(f"{label} must be an ISO-8601 timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise TeamIdentityError(f"{label} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _iso(value: datetime) -> str:
    return value.astimezone(timezone.utc).isoformat().replace("+00:00", "Z")


def _sha(value: Any, label: str) -> str:
    text = _text(value, label).lower()
    if _SHA256.fullmatch(text) is None:
        raise TeamIdentityError(f"{label} must be a 64-character SHA-256 digest")
    return text


def _canonical_json(value: Any) -> bytes:
    try:
        return json.dumps(
            value,
            sort_keys=True,
            separators=(",", ":"),
            ensure_ascii=False,
            allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise TeamIdentityError("identity manifest is not canonical JSON") from exc


def _digest(value: Any) -> str:
    return hashlib.sha256(_canonical_json(value)).hexdigest()


def canonicalize_serie_a_team_name(value: Any) -> str:
    """Apply the exact existing Serie A runtime aliases plus the V2 Atalanta alias."""
    name = _text(value, "team name")
    known = SERIE_A_RUNTIME_CONFIG.aliases.get(name, name)
    canonical = V2_HISTORICAL_TEAM_ALIASES.get(known, known)
    if not canonical:
        raise TeamIdentityError("canonical team name is empty")
    return canonical


def _reject_outcome_fields(value: Any, path: str = "response") -> None:
    if isinstance(value, Mapping):
        for key, child in value.items():
            normalized = str(key).casefold()
            if normalized in _FORBIDDEN_OUTCOME_KEYS:
                raise TeamIdentityError(
                    f"identity-only response unexpectedly contains outcome/odds field: {path}.{key}"
                )
            _reject_outcome_fields(child, f"{path}.{key}")
    elif isinstance(value, list):
        for index, child in enumerate(value):
            _reject_outcome_fields(child, f"{path}[{index}]")


def validate_strikerapi_team_identity_response(
    raw_request_body: bytes,
    raw_response_body: bytes,
    *,
    expected_request_sha256: str,
    expected_response_sha256: str,
    request_method: str,
    request_path: str,
    request_started_at_utc: datetime | str,
    response_received_at_utc: datetime | str,
    expected_season: str | int,
) -> dict[str, Any]:
    """Validate a captured list_teams request/response and return a safe identity manifest.

    The caller must bind method, path and timestamps to the actual HTTP exchange
    and retain both raw byte strings privately. This function verifies the exact
    request/response hashes and the declared exchange metadata; it cannot
    independently authenticate a network clock or a provider signature.
    """
    if not isinstance(raw_request_body, (bytes, bytearray)) or not raw_request_body:
        raise TeamIdentityError("raw_request_body must be non-empty bytes")
    if not isinstance(raw_response_body, (bytes, bytearray)) or not raw_response_body:
        raise TeamIdentityError("raw_response_body must be non-empty bytes")
    request_bytes = bytes(raw_request_body)
    response_bytes = bytes(raw_response_body)

    request_sha = _sha(expected_request_sha256, "expected_request_sha256")
    response_sha = _sha(expected_response_sha256, "expected_response_sha256")
    actual_request_sha = hashlib.sha256(request_bytes).hexdigest()
    actual_response_sha = hashlib.sha256(response_bytes).hexdigest()
    if actual_request_sha != request_sha:
        raise TeamIdentityError("raw request-body SHA-256 mismatch")
    if actual_response_sha != response_sha:
        raise TeamIdentityError("raw response-body SHA-256 mismatch")

    if request_method != REQUEST_METHOD:
        raise TeamIdentityError("identity request method must be POST")
    if request_path != REQUEST_PATH:
        raise TeamIdentityError("identity request path must be /v1/list_teams")

    expected_year = _season(expected_season, "expected_season")
    request = _mapping(_parse_json(request_bytes, "request body"), "request body")
    if set(request) != {"league", "season"}:
        raise TeamIdentityError("list_teams request body must contain exactly league and season")
    if _text(request.get("league"), "request.league").casefold() != LEAGUE:
        raise TeamIdentityError("list_teams request league must be explicitly seriea")
    if _season(request.get("season"), "request.season") != expected_year:
        raise TeamIdentityError("request season does not match expected_season")

    request_started = _utc(request_started_at_utc, "request_started_at_utc")
    response_received = _utc(response_received_at_utc, "response_received_at_utc")
    if request_started > response_received:
        raise TeamIdentityError("request start cannot be later than response receipt")

    root = _mapping(_parse_json(response_bytes, "response body"), "response body")
    payload = _mapping(root.get("data", root), "response.data")
    _reject_outcome_fields(root)
    if _season(payload.get("season"), "response.season") != expected_year:
        raise TeamIdentityError("response season does not match request season")

    raw_teams = payload.get("teams")
    if not isinstance(raw_teams, list) or len(raw_teams) != TEAM_COUNT:
        raise TeamIdentityError(f"Serie A list_teams must contain exactly {TEAM_COUNT} teams")
    count = payload.get("count")
    if isinstance(count, bool) or not isinstance(count, int) or count != TEAM_COUNT:
        raise TeamIdentityError(f"response count must equal {TEAM_COUNT}")

    teams: list[dict[str, str]] = []
    seen_ids: set[str] = set()
    seen_abbrevs: set[str] = set()
    seen_names: set[str] = set()
    for index, raw_team in enumerate(raw_teams):
        team = _mapping(raw_team, f"response.teams[{index}]")
        team_id = _text(team.get("team_id"), f"teams[{index}].team_id")
        abbrev = _text(team.get("abbrev"), f"teams[{index}].abbrev")
        provider_name = _text(team.get("name"), f"teams[{index}].name")
        canonical_name = canonicalize_serie_a_team_name(provider_name)
        if team_id in seen_ids:
            raise TeamIdentityError("list_teams contains duplicate team IDs")
        if abbrev.casefold() in seen_abbrevs:
            raise TeamIdentityError("list_teams contains duplicate team abbreviations")
        if canonical_name.casefold() in seen_names:
            raise TeamIdentityError("list_teams contains duplicate canonical team names")
        seen_ids.add(team_id)
        seen_abbrevs.add(abbrev.casefold())
        seen_names.add(canonical_name.casefold())
        teams.append({
            "team_id": team_id,
            "abbrev": abbrev,
            "provider_name": provider_name,
            "canonical_name": canonical_name,
        })

    teams.sort(key=lambda item: item["team_id"])
    names_by_id = {item["team_id"]: item["canonical_name"] for item in teams}
    manifest: dict[str, Any] = {
        "schema_version": SCHEMA_VERSION,
        "provider": PROVIDER,
        "league": LEAGUE,
        "season": expected_year,
        "request": {
            "method": REQUEST_METHOD,
            "path": REQUEST_PATH,
            "league": LEAGUE,
            "season": expected_year,
            "request_body_sha256": actual_request_sha,
        },
        "response": {"season": expected_year, "raw_response_sha256": actual_response_sha},
        "source_receipt": {
            "request_started_at_utc": _iso(request_started),
            "response_received_at_utc": _iso(response_received),
            "captured_at_utc": _iso(response_received),
            "identity_only": True,
            "outcome_fields_read": False,
            "odds_fields_read": False,
        },
        "team_count": TEAM_COUNT,
        "teams": teams,
        "team_names_by_id": names_by_id,
        "eligible_for_original_v2_team_identity": True,
    }
    manifest["manifest_sha256"] = _digest(manifest)
    verify_strikerapi_team_identity_manifest(manifest, expected_sha256=manifest["manifest_sha256"])
    return manifest


def verify_strikerapi_team_identity_manifest(
    manifest: Mapping[str, Any],
    *,
    expected_sha256: str | None = None,
    required_team_ids: Sequence[str | int] = (),
    quote_time_utc: datetime | str | None = None,
) -> dict[str, str]:
    """Verify a sanitized identity manifest and return its canonical ID-to-name map."""
    value = _mapping(manifest, "team identity manifest")
    copied = dict(value)
    recorded_sha = _sha(copied.pop("manifest_sha256", None), "manifest_sha256")
    if _digest(copied) != recorded_sha:
        raise TeamIdentityError("team identity manifest SHA-256 mismatch")
    if expected_sha256 is not None and recorded_sha != _sha(expected_sha256, "expected_sha256"):
        raise TeamIdentityError("team identity manifest does not match expected SHA-256")
    if value.get("schema_version") != SCHEMA_VERSION:
        raise TeamIdentityError("unsupported team identity manifest schema")
    if value.get("provider") != PROVIDER or value.get("league") != LEAGUE:
        raise TeamIdentityError("team identity manifest provider or league mismatch")
    if value.get("eligible_for_original_v2_team_identity") is not True:
        raise TeamIdentityError("team identity manifest is not eligible")
    if value.get("team_count") != TEAM_COUNT:
        raise TeamIdentityError(f"team identity manifest must contain exactly {TEAM_COUNT} teams")

    source = _mapping(value.get("source_receipt"), "source_receipt")
    if source.get("identity_only") is not True or source.get("outcome_fields_read") is not False:
        raise TeamIdentityError("source receipt is not identity-only")
    if source.get("odds_fields_read") is not False:
        raise TeamIdentityError("source receipt must attest that odds fields were not read")
    started = _utc(source.get("request_started_at_utc"), "source_receipt.request_started_at_utc")
    received = _utc(source.get("response_received_at_utc"), "source_receipt.response_received_at_utc")
    captured = _utc(source.get("captured_at_utc"), "source_receipt.captured_at_utc")
    if started > received:
        raise TeamIdentityError("request start cannot be later than response receipt")
    if received != captured:
        raise TeamIdentityError("captured_at_utc must equal response_received_at_utc")
    if quote_time_utc is not None and captured >= _utc(quote_time_utc, "quote_time_utc"):
        raise TeamIdentityError("team identity capture must precede the target quote")

    request = _mapping(value.get("request"), "request")
    response = _mapping(value.get("response"), "response")
    if request.get("method") != REQUEST_METHOD or request.get("path") != REQUEST_PATH:
        raise TeamIdentityError("team identity request receipt method/path mismatch")
    if request.get("league") != LEAGUE or _season(request.get("season"), "request.season") != _season(value.get("season"), "manifest.season"):
        raise TeamIdentityError("team identity request receipt season/league mismatch")
    _sha(request.get("request_body_sha256"), "request_body_sha256")
    if _season(response.get("season"), "response.season") != _season(value.get("season"), "manifest.season"):
        raise TeamIdentityError("team identity response receipt season mismatch")
    _sha(response.get("raw_response_sha256"), "raw_response_sha256")

    raw_teams = value.get("teams")
    if not isinstance(raw_teams, list) or len(raw_teams) != TEAM_COUNT:
        raise TeamIdentityError("team identity manifest team list is incomplete")
    names_by_id: dict[str, str] = {}
    seen_abbrevs: set[str] = set()
    seen_names: set[str] = set()
    for index, raw_team in enumerate(raw_teams):
        team = _mapping(raw_team, f"teams[{index}]")
        team_id = _text(team.get("team_id"), f"teams[{index}].team_id")
        abbrev = _text(team.get("abbrev"), f"teams[{index}].abbrev")
        provider_name = _text(team.get("provider_name"), f"teams[{index}].provider_name")
        canonical_name = _text(team.get("canonical_name"), f"teams[{index}].canonical_name")
        if canonicalize_serie_a_team_name(provider_name) != canonical_name:
            raise TeamIdentityError("team identity canonical name differs from frozen V2 alias mapping")
        if team_id in names_by_id or abbrev.casefold() in seen_abbrevs or canonical_name.casefold() in seen_names:
            raise TeamIdentityError("team identity manifest contains duplicate team identity")
        names_by_id[team_id] = canonical_name
        seen_abbrevs.add(abbrev.casefold())
        seen_names.add(canonical_name.casefold())
    declared = _mapping(value.get("team_names_by_id"), "team_names_by_id")
    normalized_declared = {_text(key, "team_names_by_id key"): _text(name, "team_names_by_id value") for key, name in declared.items()}
    if normalized_declared != names_by_id:
        raise TeamIdentityError("team_names_by_id does not match the verified team list")

    required = {_text(team_id, "required_team_ids item") for team_id in required_team_ids}
    missing = required - set(names_by_id)
    if missing:
        raise TeamIdentityError("team identity manifest is missing required team IDs: " + ", ".join(sorted(missing)))
    return dict(sorted(names_by_id.items()))


def merge_strikerapi_team_identity_manifests(
    manifests: Sequence[Mapping[str, Any]],
    *,
    required_team_ids: Sequence[str | int] = (),
    quote_time_utc: datetime | str | None = None,
) -> dict[str, Any]:
    """Merge season-specific identity manifests without silently remapping a team ID."""
    if isinstance(manifests, (str, bytes, bytearray)) or not isinstance(manifests, Sequence) or not manifests:
        raise TeamIdentityError("manifests must be a non-empty sequence")
    by_season: dict[int, tuple[str, dict[str, str]]] = {}
    combined: dict[str, str] = {}
    for manifest in manifests:
        value = _mapping(manifest, "team identity manifest")
        mapping = verify_strikerapi_team_identity_manifest(
            value,
            required_team_ids=(),
            quote_time_utc=quote_time_utc,
        )
        year = _season(value.get("season"), "manifest.season")
        if year in by_season:
            raise TeamIdentityError("duplicate season in team identity manifest set")
        digest = _sha(value.get("manifest_sha256"), "manifest_sha256")
        by_season[year] = (digest, mapping)
        for team_id, canonical_name in mapping.items():
            existing = combined.get(team_id)
            if existing is not None and existing != canonical_name:
                raise TeamIdentityError("provider reused a team ID for a different canonical club")
            combined[team_id] = canonical_name

    required = {_text(team_id, "required_team_ids item") for team_id in required_team_ids}
    missing = required - set(combined)
    if missing:
        raise TeamIdentityError("merged team identity map is missing required team IDs: " + ", ".join(sorted(missing)))

    source_digests = [by_season[year][0] for year in sorted(by_season)]
    source_receipts = []
    for year in sorted(by_season):
        manifest = next(item for item in manifests if _season(item.get("season"), "manifest.season") == year)
        source_receipts.append({
            "season": year,
            "manifest_sha256": by_season[year][0],
            "captured_at_utc": manifest["source_receipt"]["captured_at_utc"],
        })
    merged: dict[str, Any] = {
        "schema_version": MERGED_SCHEMA_VERSION,
        "provider": PROVIDER,
        "league": LEAGUE,
        "seasons": sorted(by_season),
        "team_names_by_id": dict(sorted(combined.items())),
        "source_manifest_sha256s": source_digests,
        "source_receipts": source_receipts,
        "team_count": len(combined),
        "eligible_for_original_v2_team_identity": True,
        "outcome_fields_read": False,
        "odds_fields_read": False,
    }
    merged["manifest_sha256"] = _digest(merged)
    return merged
