"""Bind a pinned official Serie A schedule receipt to an existing V2 source witness.

This is a sidecar provenance layer. It never mutates the immutable private source
bundle, reads odds, calls a provider, accesses Supabase, or reads target outcomes.
The caller must first verify the PDF with the official schedule parser and verify
the source witness with serie_a_v2_github_timestamp_witness.verify_witness_comment.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import unicodedata
from datetime import datetime, timezone
from typing import Any, Mapping

from research.serie_a_v2_official_schedule_receipt import (
    EXPECTED_PDF_SHA256,
    SOURCE_URL,
)
from serie_a_v2_github_timestamp_witness import (
    SCHEMA_VERSION as GITHUB_WITNESS_SCHEMA_VERSION,
    verify_witness_comment,
)

API_BASE = "https://api.github.com"
SCHEMA_VERSION = "MARKET_ANCHOR_V2_SCHEDULE_SOURCE_BINDING_V1"
MARKER = "<!-- MARKET_ANCHOR_V2_SCHEDULE_SOURCE_BINDING_V1 -->"
SCHEDULE_RECEIPT_SCHEMA = "MARKET_ANCHOR_V2_OFFICIAL_SCHEDULE_RECEIPT_V1"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_PROVIDER_FIXTURE_FIELDS = frozenset({
    "game_id", "home_team_id", "away_team_id",
    "home_team", "away_team", "kickoff_utc",
})
_WITNESS_FIXTURE_FIELDS = frozenset({
    "game_id", "home_team_id", "away_team_id", "kickoff_utc",
})


class ScheduleSourceBindingError(ValueError):
    """Raised when an official schedule cannot be bound to a V2 source witness."""


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ScheduleSourceBindingError("binding payload must be finite canonical JSON") from exc


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ScheduleSourceBindingError(f"duplicate JSON key: {key}")
        result[key] = value
    return result


def _parse_float(value: str) -> float:
    number = float(value)
    if not math.isfinite(number):
        raise ScheduleSourceBindingError("non-finite JSON number is forbidden")
    return number


def _reject_constant(value: str) -> None:
    raise ScheduleSourceBindingError(f"non-standard JSON constant is forbidden: {value}")


def _strict_json(raw: bytes, label: str) -> dict[str, Any]:
    if not isinstance(raw, bytes) or not raw:
        raise ScheduleSourceBindingError(f"{label} bytes are required")
    try:
        value = json.loads(
            raw.decode("utf-8"),
            object_pairs_hook=_unique_pairs,
            parse_constant=_reject_constant,
            parse_float=_parse_float,
        )
    except ScheduleSourceBindingError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
        raise ScheduleSourceBindingError(f"{label} is not strict UTF-8 JSON") from exc
    if not isinstance(value, dict):
        raise ScheduleSourceBindingError(f"{label} must be a JSON object")
    return value


def _utc(value: Any, label: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise ScheduleSourceBindingError(f"{label} must be an ISO-8601 timestamp")
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError as exc:
        raise ScheduleSourceBindingError(f"{label} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ScheduleSourceBindingError(f"{label} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _sha(value: Any, label: str) -> str:
    if not isinstance(value, str) or _SHA256.fullmatch(value) is None:
        raise ScheduleSourceBindingError(f"{label} must be a lowercase SHA-256")
    return value


def _identifier(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise ScheduleSourceBindingError(f"{label} must be a non-empty string or integer ID")
    result = str(value).strip()
    if not result or "\r" in result or "\n" in result:
        raise ScheduleSourceBindingError(f"{label} must be non-empty")
    return result


def _team_name(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ScheduleSourceBindingError(f"{label} must be a non-empty team name")
    normalized = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    normalized = re.sub(r"[^A-Za-z0-9]+", "", normalized).casefold()
    if not normalized:
        raise ScheduleSourceBindingError(f"{label} has no comparable characters")
    return normalized


def _provider_fixture(value: Any) -> dict[str, str]:
    if not isinstance(value, Mapping) or set(value) != _PROVIDER_FIXTURE_FIELDS:
        raise ScheduleSourceBindingError("provider fixture must contain exactly six identity fields")
    if not isinstance(value["home_team"], str) or not isinstance(value["away_team"], str):
        raise ScheduleSourceBindingError("provider team names must be strings")
    result = {
        "game_id": _identifier(value["game_id"], "provider game_id"),
        "home_team_id": _identifier(value["home_team_id"], "provider home_team_id"),
        "away_team_id": _identifier(value["away_team_id"], "provider away_team_id"),
        "home_team": value["home_team"].strip(),
        "away_team": value["away_team"].strip(),
        "kickoff_utc": _utc(value["kickoff_utc"], "provider kickoff").isoformat(),
    }
    _team_name(result["home_team"], "provider home team")
    _team_name(result["away_team"], "provider away team")
    if result["home_team_id"] == result["away_team_id"]:
        raise ScheduleSourceBindingError("provider home and away team IDs must differ")
    if _team_name(result["home_team"], "provider home team") == _team_name(result["away_team"], "provider away team"):
        raise ScheduleSourceBindingError("provider home and away team names must differ")
    return result


def _verified_source_witness(
    source_witness: Mapping[str, Any],
    *,
    repository: str,
    issue_number: int,
    provider_fixture: Mapping[str, str],
) -> dict[str, Any]:
    if not isinstance(source_witness, Mapping):
        raise ScheduleSourceBindingError("a verified source witness is required")
    payload = source_witness.get("payload")
    if not isinstance(payload, Mapping):
        raise ScheduleSourceBindingError("source witness payload is missing")
    if (payload.get("schema_version") != GITHUB_WITNESS_SCHEMA_VERSION
            or payload.get("kind") != "SOURCE_BUNDLE"
            or set(payload) != {
                "schema_version", "kind", "repository", "issue_number",
                "bundle_manifest_sha256", "target_fixture",
            }):
        raise ScheduleSourceBindingError("source witness must be a verified exact-field SOURCE_BUNDLE witness")
    if payload.get("repository") != repository or payload.get("issue_number") != issue_number:
        raise ScheduleSourceBindingError("source witness belongs to another repository or issue")
    if not isinstance(repository, str) or _REPOSITORY.fullmatch(repository) is None:
        raise ScheduleSourceBindingError("repository must be owner/name")
    if type(issue_number) is not int or issue_number <= 0:
        raise ScheduleSourceBindingError("issue number must be positive")
    _sha(payload.get("bundle_manifest_sha256"), "source bundle manifest SHA-256")
    fixture = payload.get("target_fixture")
    if not isinstance(fixture, Mapping) or set(fixture) != _WITNESS_FIXTURE_FIELDS:
        raise ScheduleSourceBindingError("source witness target fixture is malformed")
    expected = {
        "game_id": provider_fixture["game_id"],
        "home_team_id": provider_fixture["home_team_id"],
        "away_team_id": provider_fixture["away_team_id"],
        "kickoff_utc": provider_fixture["kickoff_utc"],
    }
    actual = {
        "game_id": _identifier(fixture.get("game_id"), "source witness game_id"),
        "home_team_id": _identifier(fixture.get("home_team_id"), "source witness home_team_id"),
        "away_team_id": _identifier(fixture.get("away_team_id"), "source witness away_team_id"),
        "kickoff_utc": _utc(fixture.get("kickoff_utc"), "source witness kickoff").isoformat(),
    }
    if actual != expected:
        raise ScheduleSourceBindingError("source witness target fixture differs from provider fixture")
    digest = hashlib.sha256(_canonical(dict(payload))).hexdigest()
    if digest != source_witness.get("payload_sha256"):
        raise ScheduleSourceBindingError("source witness payload SHA-256 mismatch")
    comment_id = source_witness.get("comment_id")
    if type(comment_id) is not int or comment_id <= 0:
        raise ScheduleSourceBindingError("source witness comment ID is invalid")
    created = _utc(source_witness.get("created_at_utc"), "source witness server time")
    return {
        "comment_id": comment_id,
        "created_at": created,
        "payload": dict(payload),
        "payload_sha256": digest,
    }


def _schedule_receipt(
    receipt_bytes: bytes,
    pdf_bytes: bytes,
    *,
    provider_fixture: Mapping[str, str],
) -> dict[str, Any]:
    receipt = _strict_json(receipt_bytes, "official schedule receipt")
    if receipt.get("schema_version") != SCHEDULE_RECEIPT_SCHEMA:
        raise ScheduleSourceBindingError("unsupported official schedule receipt schema")
    if receipt.get("source_name") != "Lega Serie A official match program":
        raise ScheduleSourceBindingError("schedule receipt source name is not the official Serie A program")
    if receipt.get("source_url") != SOURCE_URL:
        raise ScheduleSourceBindingError("schedule receipt URL differs from the pinned official PDF")
    pdf_sha = _sha(receipt.get("pdf_sha256"), "official PDF SHA-256")
    if pdf_sha != EXPECTED_PDF_SHA256:
        raise ScheduleSourceBindingError("official PDF SHA differs from the preregistered pin")
    if not isinstance(pdf_bytes, bytes) or not pdf_bytes:
        raise ScheduleSourceBindingError("exact official PDF bytes are required")
    if hashlib.sha256(pdf_bytes).hexdigest() != pdf_sha:
        raise ScheduleSourceBindingError("official PDF bytes do not match the schedule receipt SHA-256")
    if receipt.get("page_number") != 10 or receipt.get("fixture_count") != 10:
        raise ScheduleSourceBindingError("official schedule receipt page or fixture count changed")
    if receipt.get("server_time_attested") is not False:
        raise ScheduleSourceBindingError("schedule receipt must not self-assert server-time attestation")
    if receipt.get("schedule_receipt_eligible_for_quote") is not False:
        raise ScheduleSourceBindingError("schedule receipt must remain non-eligible until independently bound")
    if receipt.get("target_outcomes_read") is not False:
        raise ScheduleSourceBindingError("target outcomes must remain unread")
    target = receipt.get("target_fixture")
    if not isinstance(target, Mapping):
        raise ScheduleSourceBindingError("schedule receipt target fixture is missing")
    home = target.get("home")
    away = target.get("away")
    kickoff = _utc(target.get("kickoff_utc"), "official schedule kickoff")
    if _team_name(home, "official schedule home team") != _team_name(provider_fixture["home_team"], "provider home team"):
        raise ScheduleSourceBindingError("official schedule home team differs from provider fixture")
    if _team_name(away, "official schedule away team") != _team_name(provider_fixture["away_team"], "provider away team"):
        raise ScheduleSourceBindingError("official schedule away team differs from provider fixture")
    if kickoff.isoformat() != provider_fixture["kickoff_utc"]:
        raise ScheduleSourceBindingError("official schedule kickoff differs from provider fixture")
    printed = _utc(receipt.get("document_printed_at_utc"), "official document print time")
    if not printed < kickoff:
        raise ScheduleSourceBindingError("official document print time is not before kickoff")
    fixtures = receipt.get("fixtures")
    if not isinstance(fixtures, list) or len(fixtures) != 10:
        raise ScheduleSourceBindingError("official schedule fixture table is incomplete")
    matches = [
        row for row in fixtures
        if isinstance(row, Mapping)
        and _team_name(row.get("home"), "fixture home team") == _team_name(home, "target home team")
        and _team_name(row.get("away"), "fixture away team") == _team_name(away, "target away team")
        and _utc(row.get("kickoff_utc"), "fixture kickoff") == kickoff
    ]
    if len(matches) != 1:
        raise ScheduleSourceBindingError("target fixture is not uniquely present in the official schedule table")
    return {
        "receipt_sha256": hashlib.sha256(receipt_bytes).hexdigest(),
        "pdf_sha256": pdf_sha,
        "printed_at": printed,
        "kickoff": kickoff,
        "home": str(home).strip().upper(),
        "away": str(away).strip().upper(),
    }


def build_schedule_source_binding_payload(
    schedule_receipt_bytes: bytes,
    pdf_bytes: bytes,
    source_witness: Mapping[str, Any],
    provider_fixture: Mapping[str, Any],
    *,
    repository: str,
    issue_number: int,
) -> dict[str, Any]:
    if not isinstance(repository, str) or _REPOSITORY.fullmatch(repository) is None:
        raise ScheduleSourceBindingError("repository must be owner/name")
    if type(issue_number) is not int or issue_number <= 0:
        raise ScheduleSourceBindingError("issue number must be positive")
    fixture = _provider_fixture(provider_fixture)
    source = _verified_source_witness(
        source_witness, repository=repository, issue_number=issue_number,
        provider_fixture=fixture,
    )
    schedule = _schedule_receipt(schedule_receipt_bytes, pdf_bytes, provider_fixture=fixture)
    if not schedule["printed_at"] < source["created_at"] < schedule["kickoff"]:
        raise ScheduleSourceBindingError(
            "official schedule publication, source witness and kickoff are not chronologically ordered"
        )
    return {
        "schema_version": SCHEMA_VERSION,
        "kind": "SCHEDULE_SOURCE_BINDING",
        "repository": repository,
        "issue_number": issue_number,
        "schedule_receipt_sha256": schedule["receipt_sha256"],
        "schedule_pdf_sha256": schedule["pdf_sha256"],
        "source_bundle_manifest_sha256": source["payload"]["bundle_manifest_sha256"],
        "source_witness_comment_id": source["comment_id"],
        "source_witness_payload_sha256": source["payload_sha256"],
        "target_fixture": {
            "game_id": fixture["game_id"],
            "home_team_id": fixture["home_team_id"],
            "away_team_id": fixture["away_team_id"],
            "kickoff_utc": fixture["kickoff_utc"],
        },
        "official_target_fixture": {
            "home": schedule["home"],
            "away": schedule["away"],
            "kickoff_utc": schedule["kickoff"].isoformat(),
        },
    }


def render_schedule_binding_body(payload: Mapping[str, Any]) -> str:
    expected_fields = {
        "schema_version", "kind", "repository", "issue_number",
        "schedule_receipt_sha256", "schedule_pdf_sha256",
        "source_bundle_manifest_sha256", "source_witness_comment_id",
        "source_witness_payload_sha256", "target_fixture", "official_target_fixture",
    }
    if (not isinstance(payload, Mapping) or set(payload) != expected_fields
            or payload.get("schema_version") != SCHEMA_VERSION
            or payload.get("kind") != "SCHEDULE_SOURCE_BINDING"):
        raise ScheduleSourceBindingError("schedule binding payload schema or fields are invalid")
    return MARKER + "\n" + _canonical(dict(payload)).decode("utf-8")


def verify_schedule_binding_comment(
    comment: Mapping[str, Any],
    *,
    schedule_receipt_bytes: bytes,
    pdf_bytes: bytes,
    source_witness: Mapping[str, Any],
    provider_fixture: Mapping[str, Any],
    repository: str,
    issue_number: int,
    expected_author: str,
) -> dict[str, Any]:
    if not isinstance(repository, str) or _REPOSITORY.fullmatch(repository) is None:
        raise ScheduleSourceBindingError("repository must be owner/name")
    if type(issue_number) is not int or issue_number <= 0:
        raise ScheduleSourceBindingError("issue number must be positive")
    if not isinstance(expected_author, str) or expected_author.casefold() != repository.split("/", 1)[0].casefold():
        raise ScheduleSourceBindingError("expected author must be the repository owner")
    if not isinstance(comment, Mapping) or not isinstance(comment.get("user"), Mapping):
        raise ScheduleSourceBindingError("GitHub schedule binding comment is malformed")
    if comment["user"].get("login") != expected_author:
        raise ScheduleSourceBindingError("schedule binding comment author is not the repository owner")
    comment_id = comment.get("id")
    if type(comment_id) is not int or comment_id <= 0:
        raise ScheduleSourceBindingError("schedule binding comment ID is invalid")
    if comment.get("issue_url") != f"{API_BASE}/repos/{repository}/issues/{issue_number}":
        raise ScheduleSourceBindingError("schedule binding comment belongs to another issue")
    if comment.get("updated_at") != comment.get("created_at"):
        raise ScheduleSourceBindingError("schedule binding comment was edited")
    created = _utc(comment.get("created_at"), "schedule binding server time")
    expected = build_schedule_source_binding_payload(
        schedule_receipt_bytes, pdf_bytes, source_witness, provider_fixture,
        repository=repository, issue_number=issue_number,
    )
    body = comment.get("body")
    if not isinstance(body, str) or not body.startswith(MARKER + "\n"):
        raise ScheduleSourceBindingError("schedule binding marker is missing")
    raw_json = body[len(MARKER) + 1:]
    actual = _strict_json(raw_json.encode("utf-8"), "schedule binding comment")
    if actual != expected or _canonical(actual).decode("utf-8") != raw_json:
        raise ScheduleSourceBindingError("schedule binding comment does not match the exact verified inputs")
    source_time = _utc(source_witness.get("created_at_utc"), "source witness server time")
    kickoff = _utc(expected["target_fixture"]["kickoff_utc"], "target kickoff")
    if not source_time < created < kickoff:
        raise ScheduleSourceBindingError("schedule binding server time must follow source witness and precede kickoff")
    return {
        "comment_id": comment_id,
        "created_at_utc": created.isoformat(),
        "payload": expected,
        "payload_sha256": hashlib.sha256(_canonical(expected)).hexdigest(),
    }


def _fetch_verified_source_witness(
    session: Any,
    *,
    token: str,
    source_witness: Mapping[str, Any],
    repository: str,
    issue_number: int,
    expected_author: str,
) -> dict[str, Any]:
    """Re-fetch and authenticate the owner-authored source comment before binding it."""
    if not callable(getattr(session, "get", None)):
        raise ScheduleSourceBindingError("an explicit GitHub HTTP session with get() is required")
    if not isinstance(source_witness, Mapping) or set(source_witness) != {
        "comment_id", "created_at_utc", "payload", "payload_sha256",
    }:
        raise ScheduleSourceBindingError("source witness must have the exact verified witness fields")
    comment_id = source_witness.get("comment_id")
    if type(comment_id) is not int or comment_id <= 0:
        raise ScheduleSourceBindingError("source witness comment ID is invalid")
    payload = source_witness.get("payload")
    if not isinstance(payload, Mapping):
        raise ScheduleSourceBindingError("source witness payload is malformed")
    manifest_sha256 = payload.get("bundle_manifest_sha256")
    target_fixture = payload.get("target_fixture")
    url = f"{API_BASE}/repos/{repository}/issues/comments/{comment_id}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    response = None
    try:
        response = session.get(
            url, headers=headers, timeout=(5, 20), allow_redirects=False,
        )
        if (
            getattr(response, "status_code", None) != 200
            or getattr(response, "history", None)
            or getattr(response, "url", url) != url
        ):
            raise ScheduleSourceBindingError(
                "GitHub source-bundle witness could not be fetched without redirects"
            )
        response_headers = getattr(response, "headers", None)
        if not isinstance(response_headers, Mapping):
            raise ScheduleSourceBindingError("GitHub source-witness response headers are malformed")
        content_type = ""
        for key, value in response_headers.items():
            if str(key).casefold() == "content-type":
                content_type = str(value).split(";", 1)[0].strip().casefold()
                break
        if content_type != "application/json":
            raise ScheduleSourceBindingError("GitHub source-witness response must be JSON")
        comment = response.json()
        if not isinstance(comment, Mapping) or comment.get("id") != comment_id:
            raise ScheduleSourceBindingError("GitHub returned a different source-witness comment")
        try:
            verified = verify_witness_comment(
                comment,
                repository=repository,
                issue_number=issue_number,
                expected_author=expected_author,
                kind="SOURCE_BUNDLE",
                manifest_sha256=manifest_sha256,
                target_fixture=target_fixture,
            )
        except Exception as exc:
            raise ScheduleSourceBindingError(
                "GitHub source-bundle witness comment is invalid"
            ) from exc
        if (
            verified.get("comment_id") != comment_id
            or verified.get("payload") != dict(payload)
            or verified.get("payload_sha256") != source_witness.get("payload_sha256")
            or _utc(verified.get("created_at_utc"), "verified source-witness time")
            != _utc(source_witness.get("created_at_utc"), "supplied source-witness time")
        ):
            raise ScheduleSourceBindingError(
                "supplied source witness does not match the owner-authored source witness comment"
            )
        return verified
    except ScheduleSourceBindingError:
        raise
    except Exception as exc:
        raise ScheduleSourceBindingError("GitHub source-bundle witness fetch failed") from exc
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass


def create_schedule_source_binding_witness(
    session: Any,
    *,
    token: str,
    schedule_receipt_bytes: bytes,
    pdf_bytes: bytes,
    source_witness: Mapping[str, Any],
    provider_fixture: Mapping[str, Any],
    repository: str,
    issue_number: int,
    expected_author: str,
) -> dict[str, Any]:
    """Post only hashes and fixture identity, then re-read GitHub's server timestamp."""
    if not isinstance(token, str) or not token.strip() or "\r" in token or "\n" in token:
        raise ScheduleSourceBindingError("an explicit GitHub token is required")
    if not isinstance(repository, str) or _REPOSITORY.fullmatch(repository) is None:
        raise ScheduleSourceBindingError("repository must be owner/name")
    if type(issue_number) is not int or issue_number <= 0:
        raise ScheduleSourceBindingError("issue number must be positive")
    if not isinstance(expected_author, str) or expected_author.casefold() != repository.split("/", 1)[0].casefold():
        raise ScheduleSourceBindingError("expected author must be the repository owner")
    verified_source_witness = _fetch_verified_source_witness(
        session,
        token=token,
        source_witness=source_witness,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
    )
    payload = build_schedule_source_binding_payload(
        schedule_receipt_bytes, pdf_bytes, verified_source_witness, provider_fixture,
        repository=repository, issue_number=issue_number,
    )
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "Content-Type": "application/json",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    create_url = f"{API_BASE}/repos/{repository}/issues/{issue_number}/comments"
    try:
        created = session.post(
            create_url, json={"body": render_schedule_binding_body(payload)},
            headers=headers, timeout=(5, 20), allow_redirects=False,
        )
        if (created.status_code != 201 or getattr(created, "history", None)
                or getattr(created, "url", create_url) != create_url):
            raise ScheduleSourceBindingError("GitHub did not create the schedule binding comment cleanly")
        if created.headers.get("Content-Type", "").split(";", 1)[0].strip().lower() != "application/json":
            raise ScheduleSourceBindingError("GitHub schedule binding creation response is not JSON")
        created_data = created.json()
        comment_id = created_data.get("id") if isinstance(created_data, Mapping) else None
        if type(comment_id) is not int or comment_id <= 0:
            raise ScheduleSourceBindingError("GitHub returned an invalid schedule binding comment ID")
        read_url = f"{API_BASE}/repos/{repository}/issues/comments/{comment_id}"
        fetched = session.get(read_url, headers=headers, timeout=(5, 20), allow_redirects=False)
        if (fetched.status_code != 200 or getattr(fetched, "history", None)
                or getattr(fetched, "url", read_url) != read_url):
            raise ScheduleSourceBindingError("GitHub schedule binding comment could not be re-read")
        if fetched.headers.get("Content-Type", "").split(";", 1)[0].strip().lower() != "application/json":
            raise ScheduleSourceBindingError("GitHub schedule binding re-read is not JSON")
        comment = fetched.json()
    except ScheduleSourceBindingError:
        raise
    except Exception as exc:
        raise ScheduleSourceBindingError("GitHub schedule binding publication or re-read failed") from exc
    if not isinstance(comment, Mapping) or comment.get("id") != comment_id:
        raise ScheduleSourceBindingError("GitHub re-read returned a different schedule binding comment")
    return verify_schedule_binding_comment(
        comment, schedule_receipt_bytes=schedule_receipt_bytes, pdf_bytes=pdf_bytes,
        source_witness=verified_source_witness, provider_fixture=provider_fixture,
        repository=repository, issue_number=issue_number, expected_author=expected_author,
    )


def verify_schedule_quote_fixture_identity(
    source_witness: Mapping[str, Any],
    schedule_witness: Mapping[str, Any],
    quote_fixture: Mapping[str, Any],
    *,
    kickoff_utc: str,
) -> dict[str, Any]:
    """Bind actual get_line_movement game identity/names to the witnessed official fixture."""
    source_payload = source_witness.get("payload") if isinstance(source_witness, Mapping) else None
    schedule_payload = schedule_witness.get("payload") if isinstance(schedule_witness, Mapping) else None
    if not isinstance(source_payload, Mapping) or not isinstance(schedule_payload, Mapping):
        raise ScheduleSourceBindingError("verified source and schedule witnesses are required for quote identity")
    if (source_payload.get("kind") != "SOURCE_BUNDLE"
            or source_payload.get("schema_version") != GITHUB_WITNESS_SCHEMA_VERSION
            or schedule_payload.get("kind") != "SCHEDULE_SOURCE_BINDING"
            or schedule_payload.get("schema_version") != SCHEMA_VERSION):
        raise ScheduleSourceBindingError("source or schedule witness schema/kind is invalid")
    for witness, payload, label in (
        (source_witness, source_payload, "source"),
        (schedule_witness, schedule_payload, "schedule"),
    ):
        if hashlib.sha256(_canonical(dict(payload))).hexdigest() != witness.get("payload_sha256"):
            raise ScheduleSourceBindingError(f"{label} witness payload digest is invalid")
    source_id = source_witness.get("comment_id")
    if type(source_id) is not int or source_id <= 0:
        raise ScheduleSourceBindingError("source witness comment ID is invalid")
    source_target = source_payload.get("target_fixture")
    if not isinstance(source_target, Mapping) or set(source_target) != _WITNESS_FIXTURE_FIELDS:
        raise ScheduleSourceBindingError("source witness target fixture is malformed")
    official = schedule_payload.get("official_target_fixture")
    if not isinstance(official, Mapping) or set(official) != {"home", "away", "kickoff_utc"}:
        raise ScheduleSourceBindingError("official schedule target fixture is malformed")
    if schedule_payload.get("target_fixture") != source_target:
        raise ScheduleSourceBindingError("schedule witness target fixture differs from source witness")
    if schedule_payload.get("source_witness_comment_id") != source_id:
        raise ScheduleSourceBindingError("schedule witness does not reference the exact source witness")
    if schedule_payload.get("source_witness_payload_sha256") != source_witness.get("payload_sha256"):
        raise ScheduleSourceBindingError("schedule witness source-witness digest does not match")
    if schedule_payload.get("source_bundle_manifest_sha256") != source_payload.get("bundle_manifest_sha256"):
        raise ScheduleSourceBindingError("schedule witness is not attached to the exact source manifest")
    expected_fields = {
        "game_id", "home_team_id", "away_team_id", "home_team", "away_team", "kickoff_utc",
    }
    if not isinstance(quote_fixture, Mapping) or set(quote_fixture) != expected_fields:
        raise ScheduleSourceBindingError("provider quote fixture must contain the exact identity/name fields")
    actual = {
        "game_id": _identifier(quote_fixture.get("game_id"), "quote game_id"),
        "home_team_id": _identifier(quote_fixture.get("home_team_id"), "quote home team ID"),
        "away_team_id": _identifier(quote_fixture.get("away_team_id"), "quote away team ID"),
        "kickoff_utc": _utc(quote_fixture.get("kickoff_utc"), "quote kickoff").isoformat(),
    }
    expected = {
        "game_id": _identifier(source_target.get("game_id"), "source game_id"),
        "home_team_id": _identifier(source_target.get("home_team_id"), "source home team ID"),
        "away_team_id": _identifier(source_target.get("away_team_id"), "source away team ID"),
        "kickoff_utc": _utc(source_target.get("kickoff_utc"), "source kickoff").isoformat(),
    }
    if actual != expected:
        raise ScheduleSourceBindingError("provider quote game/team IDs or kickoff differ from the source witness")
    if _utc(actual["kickoff_utc"], "provider quote kickoff") != _utc(kickoff_utc, "requested kickoff"):
        raise ScheduleSourceBindingError("provider quote kickoff differs from the requested kickoff")
    home_name = _team_name(quote_fixture.get("home_team"), "provider quote home team")
    away_name = _team_name(quote_fixture.get("away_team"), "provider quote away team")
    official_home = _team_name(official.get("home"), "official schedule home team")
    official_away = _team_name(official.get("away"), "official schedule away team")
    if home_name != official_home:
        raise ScheduleSourceBindingError("provider quote home team name differs from the official schedule")
    if away_name != official_away:
        raise ScheduleSourceBindingError("provider quote away team name differs from the official schedule")
    if home_name == away_name:
        raise ScheduleSourceBindingError("provider quote home and away team names must differ")
    return {
        "provider_quote_fixture_identity_matches_official_schedule": True,
        "provider_quote_game_id": actual["game_id"],
        "provider_quote_home_team_id": actual["home_team_id"],
        "provider_quote_away_team_id": actual["away_team_id"],
        "provider_quote_home_team": home_name,
        "provider_quote_away_team": away_name,
        "provider_quote_kickoff_utc": actual["kickoff_utc"],
    }


def verify_schedule_source_quote_order(
    source_witness: Mapping[str, Any],
    schedule_witness: Mapping[str, Any],
    quote_witness: Mapping[str, Any],
    quote_snapshots: list[Mapping[str, Any]],
    *,
    kickoff_utc: str,
    quote_fixture: Mapping[str, Any],
) -> dict[str, Any]:
    """Prove fixture identity and source < schedule < every quote snapshot <= quote witness < kickoff."""
    source_payload = source_witness.get("payload") if isinstance(source_witness, Mapping) else None
    schedule_payload = schedule_witness.get("payload") if isinstance(schedule_witness, Mapping) else None
    quote_payload = quote_witness.get("payload") if isinstance(quote_witness, Mapping) else None
    if not all(isinstance(x, Mapping) for x in (source_payload, schedule_payload, quote_payload)):
        raise ScheduleSourceBindingError("source, schedule and quote witnesses must be verified first")
    if (source_payload.get("schema_version") != GITHUB_WITNESS_SCHEMA_VERSION
            or quote_payload.get("schema_version") != GITHUB_WITNESS_SCHEMA_VERSION
            or source_payload.get("kind") != "SOURCE_BUNDLE"
            or quote_payload.get("kind") != "QUOTE_BUNDLE"):
        raise ScheduleSourceBindingError("source or quote witness schema/kind is invalid")
    if (schedule_payload.get("kind") != "SCHEDULE_SOURCE_BINDING"
            or schedule_payload.get("schema_version") != SCHEMA_VERSION
            or set(schedule_payload) != {
                "schema_version", "kind", "repository", "issue_number",
                "schedule_receipt_sha256", "schedule_pdf_sha256",
                "source_bundle_manifest_sha256", "source_witness_comment_id",
                "source_witness_payload_sha256", "target_fixture", "official_target_fixture",
            }):
        raise ScheduleSourceBindingError("schedule binding witness kind, schema or fields are invalid")
    for witness, payload, label in (
        (source_witness, source_payload, "source"),
        (schedule_witness, schedule_payload, "schedule"),
        (quote_witness, quote_payload, "quote"),
    ):
        if hashlib.sha256(_canonical(dict(payload))).hexdigest() != witness.get("payload_sha256"):
            raise ScheduleSourceBindingError(f"{label} witness payload digest is invalid")
    source_id = source_witness.get("comment_id")
    schedule_id = schedule_witness.get("comment_id")
    quote_id = quote_witness.get("comment_id")
    if any(type(x) is not int or x <= 0 for x in (source_id, schedule_id, quote_id)):
        raise ScheduleSourceBindingError("witness comment IDs are invalid")
    expected_source_ref = {
        "source_witness_comment_id": source_id,
        "source_witness_payload_sha256": source_witness.get("payload_sha256"),
    }
    if any(schedule_payload.get(k) != v for k, v in expected_source_ref.items()):
        raise ScheduleSourceBindingError("schedule binding does not reference the exact source witness")
    if any(quote_payload.get(k) != v for k, v in expected_source_ref.items()):
        raise ScheduleSourceBindingError("quote witness does not reference the exact source witness")
    if schedule_payload.get("source_bundle_manifest_sha256") != source_payload.get("bundle_manifest_sha256"):
        raise ScheduleSourceBindingError("schedule binding is not attached to the exact source bundle manifest")
    if (schedule_payload.get("repository") != source_payload.get("repository")
            or schedule_payload.get("issue_number") != source_payload.get("issue_number")
            or quote_payload.get("repository") != source_payload.get("repository")
            or quote_payload.get("issue_number") != source_payload.get("issue_number")):
        raise ScheduleSourceBindingError("source, schedule and quote witnesses belong to different GitHub issues")
    if (schedule_payload.get("target_fixture") != source_payload.get("target_fixture")
            or quote_payload.get("target_fixture") != source_payload.get("target_fixture")):
        raise ScheduleSourceBindingError("source, schedule and quote target fixtures differ")
    official_fixture = schedule_payload.get("official_target_fixture")
    if not isinstance(official_fixture, Mapping):
        raise ScheduleSourceBindingError("official schedule fixture binding is missing")
    if _utc(official_fixture.get("kickoff_utc"), "official schedule kickoff") != _utc(kickoff_utc, "requested kickoff"):
        raise ScheduleSourceBindingError("official schedule kickoff differs from requested kickoff")
    identity_proof = verify_schedule_quote_fixture_identity(
        source_witness, schedule_witness, quote_fixture, kickoff_utc=kickoff_utc,
    )
    source_time = _utc(source_witness.get("created_at_utc"), "source witness time")
    schedule_time = _utc(schedule_witness.get("created_at_utc"), "schedule witness time")
    quote_time = _utc(quote_witness.get("created_at_utc"), "quote witness time")
    kickoff = _utc(kickoff_utc, "target kickoff")
    if not source_time < schedule_time < quote_time < kickoff:
        raise ScheduleSourceBindingError("GitHub source/schedule/quote witness timestamps are not ordered")
    if not isinstance(quote_snapshots, list) or not quote_snapshots:
        raise ScheduleSourceBindingError("at least one pre-match quote snapshot is required")
    captured: list[datetime] = []
    for index, row in enumerate(quote_snapshots):
        if not isinstance(row, Mapping):
            raise ScheduleSourceBindingError(f"quote snapshot {index} is malformed")
        value = _utc(row.get("captured_at_utc"), f"quote snapshot {index} captured_at")
        if not schedule_time < value <= quote_time or value >= kickoff:
            raise ScheduleSourceBindingError("quote snapshot is outside the schedule/source witness time window")
        captured.append(value)
    return {
        **identity_proof,
        "schedule_receipt_bound_to_source_bundle": True,
        "schedule_receipt_sha256": _sha(schedule_payload.get("schedule_receipt_sha256"), "schedule receipt SHA-256"),
        "schedule_pdf_sha256": _sha(schedule_payload.get("schedule_pdf_sha256"), "official PDF SHA-256"),
        "source_bundle_manifest_sha256": _sha(schedule_payload.get("source_bundle_manifest_sha256"), "source manifest SHA-256"),
        "source_witness_comment_id": source_id,
        "schedule_witness_comment_id": schedule_id,
        "quote_witness_comment_id": quote_id,
        "source_witness_created_at_utc": source_time.isoformat(),
        "schedule_witness_created_at_utc": schedule_time.isoformat(),
        "earliest_quote_captured_at_utc": min(captured).isoformat(),
        "latest_quote_captured_at_utc": max(captured).isoformat(),
        "quote_witness_created_at_utc": quote_time.isoformat(),
        "target_kickoff_utc": kickoff.isoformat(),
        "quote_receipt_eligible_for_evaluation": False,
        "target_outcomes_read": False,
    }
