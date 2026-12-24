"""GitHub server-time witnesses for original MARKET_ANCHOR_1X2_V2 private bundles.

Only bundle manifest SHA-256 values and public fixture identity are posted.
The caller must run the existing private bundle verifier before publishing a witness.
This module is opt-in and performs no network request when imported.
"""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

API_BASE = "https://api.github.com"
SCHEMA_VERSION = "MARKET_ANCHOR_V2_GITHUB_TIME_WITNESS_V1"
MARKER = "<!-- MARKET_ANCHOR_V2_GITHUB_TIME_WITNESS_V1 -->"
_SHA256 = re.compile(r"^[0-9a-f]{64}$")
_REPOSITORY = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
_FIXTURE_FIELDS = frozenset({"game_id", "home_team_id", "away_team_id", "kickoff_utc"})


class GitHubTimeWitnessError(ValueError):
    """Raised when a GitHub server-time witness is missing or inconsistent."""


def sha256_file(path: str | Path) -> str:
    """Hash exact manifest bytes; call only after the relevant private bundle verifier."""
    try:
        return hashlib.sha256(Path(path).read_bytes()).hexdigest()
    except OSError as exc:
        raise GitHubTimeWitnessError("private bundle manifest cannot be read") from exc


def _canonical(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise GitHubTimeWitnessError("witness payload must be finite canonical JSON") from exc


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise GitHubTimeWitnessError(f"duplicate witness JSON key: {key}")
        result[key] = value
    return result


def _utc(value: Any, label: str) -> datetime:
    if not isinstance(value, str) or not value.strip():
        raise GitHubTimeWitnessError(f"{label} must be an ISO-8601 timestamp")
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(raw)
    except ValueError as exc:
        raise GitHubTimeWitnessError(f"{label} must be an ISO-8601 timestamp") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise GitHubTimeWitnessError(f"{label} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _sha(value: Any, label: str) -> str:
    if not isinstance(value, str) or not _SHA256.fullmatch(value):
        raise GitHubTimeWitnessError(f"{label} must be a lowercase SHA-256")
    return value


def _fixture(value: Any) -> dict[str, str]:
    if not isinstance(value, Mapping) or set(value) != _FIXTURE_FIELDS:
        raise GitHubTimeWitnessError("target fixture must contain exactly four identity fields")

    def identifier(name: str) -> str:
        item = value[name]
        if isinstance(item, bool) or not isinstance(item, (str, int)):
            raise GitHubTimeWitnessError(f"target fixture {name} must be a string or integer ID")
        result = str(item).strip()
        if not result or "\r" in result or "\n" in result:
            raise GitHubTimeWitnessError(f"target fixture {name} must be non-empty")
        return result

    result = {
        "game_id": identifier("game_id"),
        "home_team_id": identifier("home_team_id"),
        "away_team_id": identifier("away_team_id"),
        "kickoff_utc": _utc(value["kickoff_utc"], "target kickoff").isoformat(),
    }
    if result["home_team_id"] == result["away_team_id"]:
        raise GitHubTimeWitnessError("target home and away IDs must differ")
    return result


def _payload(
    *,
    kind: str,
    repository: str,
    issue_number: int,
    manifest_sha256: str,
    target_fixture: Mapping[str, Any],
    source_witness: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(repository, str) or not _REPOSITORY.fullmatch(repository):
        raise GitHubTimeWitnessError("repository must be owner/name")
    if type(issue_number) is not int or issue_number <= 0:
        raise GitHubTimeWitnessError("issue number must be a positive integer")
    if kind not in {"SOURCE_BUNDLE", "QUOTE_BUNDLE"}:
        raise GitHubTimeWitnessError("kind must be SOURCE_BUNDLE or QUOTE_BUNDLE")
    result = {
        "schema_version": SCHEMA_VERSION,
        "kind": kind,
        "repository": repository,
        "issue_number": issue_number,
        "bundle_manifest_sha256": _sha(manifest_sha256, "bundle manifest SHA-256"),
        "target_fixture": _fixture(target_fixture),
    }
    if kind == "SOURCE_BUNDLE":
        if source_witness is not None:
            raise GitHubTimeWitnessError("source witness cannot reference another witness")
    else:
        if not isinstance(source_witness, Mapping):
            raise GitHubTimeWitnessError("quote witness requires a verified source witness")
        comment_id = source_witness.get("comment_id")
        if type(comment_id) is not int or comment_id <= 0:
            raise GitHubTimeWitnessError("source witness comment id is invalid")
        result["source_witness_comment_id"] = comment_id
        result["source_witness_payload_sha256"] = _sha(
            source_witness.get("payload_sha256"), "source witness payload SHA-256"
        )
    return result


def build_witness_payload(
    *,
    kind: str,
    repository: str,
    issue_number: int,
    bundle_manifest_sha256: str,
    target_fixture: Mapping[str, Any],
    source_witness: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    return _payload(
        kind=kind,
        repository=repository,
        issue_number=issue_number,
        manifest_sha256=bundle_manifest_sha256,
        target_fixture=target_fixture,
        source_witness=source_witness,
    )


def render_witness_body(payload: Mapping[str, Any]) -> str:
    if not isinstance(payload, Mapping):
        raise GitHubTimeWitnessError("payload must be a mapping")
    normalized = _payload(
        kind=payload.get("kind"),
        repository=payload.get("repository"),
        issue_number=payload.get("issue_number"),
        manifest_sha256=payload.get("bundle_manifest_sha256"),
        target_fixture=payload.get("target_fixture"),
        source_witness=(
            {
                "comment_id": payload.get("source_witness_comment_id"),
                "payload_sha256": payload.get("source_witness_payload_sha256"),
            }
            if payload.get("kind") == "QUOTE_BUNDLE" else None
        ),
    )
    if dict(payload) != normalized:
        raise GitHubTimeWitnessError("witness payload fields are not exact or normalized")
    return MARKER + "\n" + _canonical(normalized).decode("utf-8")


def verify_witness_comment(
    comment: Mapping[str, Any],
    *,
    repository: str,
    issue_number: int,
    expected_author: str,
    kind: str,
    manifest_sha256: str,
    target_fixture: Mapping[str, Any],
    source_witness: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    if not isinstance(comment, Mapping):
        raise GitHubTimeWitnessError("GitHub comment must be an object")
    owner = repository.split("/", 1)[0] if isinstance(repository, str) and "/" in repository else ""
    if not isinstance(expected_author, str) or not owner or expected_author.casefold() != owner.casefold():
        raise GitHubTimeWitnessError("expected author must be the repository owner")
    if not isinstance(comment.get("user"), Mapping) or comment["user"].get("login") != expected_author:
        raise GitHubTimeWitnessError("witness comment author is not the repository owner")
    comment_id = comment.get("id")
    if type(comment_id) is not int or comment_id <= 0:
        raise GitHubTimeWitnessError("witness comment id is invalid")
    expected_issue_url = f"{API_BASE}/repos/{repository}/issues/{issue_number}"
    if comment.get("issue_url") != expected_issue_url:
        raise GitHubTimeWitnessError("witness comment belongs to another issue")
    if comment.get("updated_at") != comment.get("created_at"):
        raise GitHubTimeWitnessError("witness comment was edited")
    created_at = _utc(comment.get("created_at"), "GitHub comment created_at")
    body = comment.get("body")
    if not isinstance(body, str) or not body.startswith(MARKER + "\n"):
        raise GitHubTimeWitnessError("witness marker is missing")
    body_json = body[len(MARKER) + 1:]
    try:
        actual = json.loads(
            body_json,
            object_pairs_hook=_unique_pairs,
            parse_constant=lambda value: (_ for _ in ()).throw(
                GitHubTimeWitnessError(f"non-standard JSON constant: {value}")
            ),
        )
    except json.JSONDecodeError as exc:
        raise GitHubTimeWitnessError("witness comment JSON is invalid") from exc
    expected = _payload(
        kind=kind,
        repository=repository,
        issue_number=issue_number,
        manifest_sha256=manifest_sha256,
        target_fixture=target_fixture,
        source_witness=source_witness,
    )
    if actual != expected or _canonical(actual).decode("utf-8") != body_json:
        raise GitHubTimeWitnessError("witness comment payload does not match the verified bundle")
    return {
        "comment_id": comment_id,
        "created_at_utc": created_at.isoformat(),
        "payload": expected,
        "payload_sha256": hashlib.sha256(_canonical(expected)).hexdigest(),
    }


def create_github_timestamp_witness(
    session: Any,
    *,
    token: str,
    kind: str,
    repository: str,
    issue_number: int,
    expected_author: str,
    manifest_sha256: str,
    target_fixture: Mapping[str, Any],
    source_witness: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Post only hashes/fixture identity, then re-read GitHub's server timestamp."""
    if not isinstance(token, str) or not token.strip() or "\r" in token or "\n" in token:
        raise GitHubTimeWitnessError("an explicit GitHub token is required")
    if not isinstance(expected_author, str) or expected_author.casefold() != repository.split("/", 1)[0].casefold():
        raise GitHubTimeWitnessError("expected author must be the repository owner")
    payload = _payload(
        kind=kind, repository=repository, issue_number=issue_number,
        manifest_sha256=manifest_sha256, target_fixture=target_fixture,
        source_witness=source_witness,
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
            create_url, json={"body": render_witness_body(payload)},
            headers=headers, timeout=(5, 20), allow_redirects=False,
        )
        if created.status_code != 201 or getattr(created, "history", None) or getattr(created, "url", create_url) != create_url:
            raise GitHubTimeWitnessError("GitHub did not create the witness comment cleanly")
        if created.headers.get("Content-Type", "").split(";", 1)[0].strip().lower() != "application/json":
            raise GitHubTimeWitnessError("GitHub witness creation response is not JSON")
        created_data = created.json()
        comment_id = created_data.get("id") if isinstance(created_data, Mapping) else None
        if type(comment_id) is not int or comment_id <= 0:
            raise GitHubTimeWitnessError("GitHub returned an invalid witness comment id")
        read_url = f"{API_BASE}/repos/{repository}/issues/comments/{comment_id}"
        fetched = session.get(read_url, headers=headers, timeout=(5, 20), allow_redirects=False)
        if fetched.status_code != 200 or getattr(fetched, "history", None) or getattr(fetched, "url", read_url) != read_url:
            raise GitHubTimeWitnessError("GitHub witness comment could not be re-read")
        if fetched.headers.get("Content-Type", "").split(";", 1)[0].strip().lower() != "application/json":
            raise GitHubTimeWitnessError("GitHub witness re-read is not JSON")
        comment = fetched.json()
    except GitHubTimeWitnessError:
        raise
    except Exception as exc:
        raise GitHubTimeWitnessError("GitHub witness publication or re-read failed") from exc
    if not isinstance(comment, Mapping) or comment.get("id") != comment_id:
        raise GitHubTimeWitnessError("GitHub re-read returned a different comment")
    return verify_witness_comment(
        comment, repository=repository, issue_number=issue_number,
        expected_author=expected_author, kind=kind,
        manifest_sha256=manifest_sha256, target_fixture=target_fixture,
        source_witness=source_witness,
    )


def publish_bundle_witness(
    session: Any,
    *,
    token: str,
    manifest_path: str | Path,
    verify_bundle: Callable[[], Any],
    kind: str,
    repository: str,
    issue_number: int,
    expected_author: str,
    target_fixture: Mapping[str, Any],
    source_witness: Mapping[str, Any] | None = None,
) -> dict[str, Any]:
    """Run the caller's existing private-bundle verifier before hashing/posting its manifest."""
    verify_bundle()
    return create_github_timestamp_witness(
        session, token=token, kind=kind, repository=repository,
        issue_number=issue_number, expected_author=expected_author,
        manifest_sha256=sha256_file(manifest_path), target_fixture=target_fixture,
        source_witness=source_witness,
    )


def verify_source_quote_timestamp_order(
    source_witness: Mapping[str, Any],
    quote_witness: Mapping[str, Any],
    quote_snapshots: list[Mapping[str, Any]],
    *,
    kickoff_utc: str,
) -> dict[str, Any]:
    """Prove source bundle witness < provider snapshots <= quote bundle witness < kickoff."""
    source_payload = source_witness.get("payload") if isinstance(source_witness, Mapping) else None
    quote_payload = quote_witness.get("payload") if isinstance(quote_witness, Mapping) else None
    if not isinstance(source_payload, Mapping) or not isinstance(quote_payload, Mapping):
        raise GitHubTimeWitnessError("both comments must first pass verify_witness_comment")
    if source_payload.get("kind") != "SOURCE_BUNDLE" or quote_payload.get("kind") != "QUOTE_BUNDLE":
        raise GitHubTimeWitnessError("witness kinds are invalid")
    if hashlib.sha256(_canonical(dict(source_payload))).hexdigest() != source_witness.get("payload_sha256"):
        raise GitHubTimeWitnessError("source witness payload digest is invalid")
    if hashlib.sha256(_canonical(dict(quote_payload))).hexdigest() != quote_witness.get("payload_sha256"):
        raise GitHubTimeWitnessError("quote witness payload digest is invalid")
    if source_payload.get("repository") != quote_payload.get("repository") or source_payload.get("issue_number") != quote_payload.get("issue_number"):
        raise GitHubTimeWitnessError("source and quote witnesses belong to different GitHub issues")
    if source_payload.get("target_fixture") != quote_payload.get("target_fixture"):
        raise GitHubTimeWitnessError("source and quote witnesses target different fixtures")
    source_id = source_witness.get("comment_id")
    quote_id = quote_witness.get("comment_id")
    if type(source_id) is not int or type(quote_id) is not int or quote_id <= 0:
        raise GitHubTimeWitnessError("witness comment IDs are invalid")
    if quote_payload.get("source_witness_comment_id") != source_id:
        raise GitHubTimeWitnessError("quote witness does not reference the exact source witness")
    if quote_payload.get("source_witness_payload_sha256") != source_witness.get("payload_sha256"):
        raise GitHubTimeWitnessError("quote witness source-witness digest does not match")
    source_time = _utc(source_witness.get("created_at_utc"), "source witness created_at")
    quote_time = _utc(quote_witness.get("created_at_utc"), "quote witness created_at")
    kickoff = _utc(kickoff_utc, "target kickoff")
    if not source_time < quote_time < kickoff:
        raise GitHubTimeWitnessError("GitHub witness timestamps are not strictly before kickoff")
    if not isinstance(quote_snapshots, list) or not quote_snapshots:
        raise GitHubTimeWitnessError("at least one admitted quote snapshot is required")
    captured: list[datetime] = []
    for index, row in enumerate(quote_snapshots):
        if not isinstance(row, Mapping):
            raise GitHubTimeWitnessError(f"quote snapshot {index} is malformed")
        value = _utc(row.get("captured_at_utc"), f"quote snapshot {index} captured_at")
        if not source_time < value <= quote_time or value >= kickoff:
            raise GitHubTimeWitnessError("provider quote snapshot is outside the independently witnessed time window")
        captured.append(value)
    return {
        "source_before_quote_server_time_attested": True,
        "quote_bundle_existed_before_kickoff_server_time_attested": True,
        "source_witness_comment_id": source_id,
        "quote_witness_comment_id": quote_id,
        "source_witness_created_at_utc": source_time.isoformat(),
        "earliest_quote_captured_at_utc": min(captured).isoformat(),
        "latest_quote_captured_at_utc": max(captured).isoformat(),
        "quote_witness_created_at_utc": quote_time.isoformat(),
        "target_kickoff_utc": kickoff.isoformat(),
        "quote_receipt_eligible_for_evaluation": False,
    }


def verify_private_bundle_time_witnesses(
    source_bundle_path: str | Path,
    quote_bundle_path: str | Path,
    source_witness_comment: Mapping[str, Any],
    quote_witness_comment: Mapping[str, Any],
    *,
    repository: str,
    issue_number: int,
    expected_author: str,
) -> dict[str, Any]:
    """Re-verify private bundles, then prove their GitHub/provider/kickoff time order."""
    from serie_a_v2_strikerapi_private_capture import verify_private_capture_bundle
    from serie_a_v2_strikerapi_target_quote_capture import verify_private_target_quote_bundle

    source_bundle = Path(source_bundle_path).expanduser().resolve()
    quote_bundle = Path(quote_bundle_path).expanduser().resolve()
    source_digests = verify_private_capture_bundle(source_bundle)
    quote_digests = verify_private_target_quote_bundle(quote_bundle)
    try:
        source_manifest_bytes = (source_bundle / "manifest.json").read_bytes()
        source_validated = json.loads((source_bundle / "validated.json").read_text(encoding="utf-8"))
        quote_manifest_bytes = (quote_bundle / "manifest.json").read_bytes()
        quote_manifest = json.loads(quote_manifest_bytes.decode("utf-8"))
        quote_validated = json.loads((quote_bundle / "validated.json").read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise GitHubTimeWitnessError("private source/quote bundle metadata could not be re-read") from exc

    recorded_source = Path(quote_manifest.get("source_bundle_path", "")).expanduser().resolve()
    if recorded_source != source_bundle:
        raise GitHubTimeWitnessError("quote bundle is not bound to the supplied source bundle")
    source_game_id = str(quote_manifest.get("source_game_id", "")).strip()
    matches = source_validated.get("matches") if isinstance(source_validated, Mapping) else None
    match = matches.get(source_game_id) if isinstance(matches, Mapping) else None
    source_receipt = match.get("source_receipt") if isinstance(match, Mapping) else None
    if not isinstance(source_receipt, Mapping):
        raise GitHubTimeWitnessError("source bundle lacks the exact target fixture receipt")
    target = _fixture({
        "game_id": source_receipt.get("target_game_id"),
        "home_team_id": source_receipt.get("target_home_team_id"),
        "away_team_id": source_receipt.get("target_away_team_id"),
        "kickoff_utc": source_receipt.get("target_kickoff_utc"),
    })
    if not isinstance(quote_validated, Mapping):
        raise GitHubTimeWitnessError("quote validated projection is malformed")
    quote_target = _fixture({
        "game_id": quote_validated.get("target_game_id"),
        "home_team_id": quote_validated.get("target_home_team_id"),
        "away_team_id": quote_validated.get("target_away_team_id"),
        "kickoff_utc": quote_validated.get("target_kickoff_utc"),
    })
    if quote_target != target:
        raise GitHubTimeWitnessError("quote bundle target differs from the source bundle target")

    source_witness = verify_witness_comment(
        source_witness_comment,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        kind="SOURCE_BUNDLE",
        manifest_sha256=hashlib.sha256(source_manifest_bytes).hexdigest(),
        target_fixture=target,
    )
    quote_witness = verify_witness_comment(
        quote_witness_comment,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        kind="QUOTE_BUNDLE",
        manifest_sha256=hashlib.sha256(quote_manifest_bytes).hexdigest(),
        target_fixture=target,
        source_witness=source_witness,
    )
    proof = verify_source_quote_timestamp_order(
        source_witness,
        quote_witness,
        quote_validated.get("snapshots"),
        kickoff_utc=target["kickoff_utc"],
    )
    return {
        **proof,
        "source_bundle_manifest_sha256": hashlib.sha256(source_manifest_bytes).hexdigest(),
        "quote_bundle_manifest_sha256": hashlib.sha256(quote_manifest_bytes).hexdigest(),
        "source_response_sha256": source_digests["response_body_sha256"],
        "quote_response_sha256": quote_digests["response_body_sha256"],
        "quote_receipt_eligible_for_evaluation": False,
    }
