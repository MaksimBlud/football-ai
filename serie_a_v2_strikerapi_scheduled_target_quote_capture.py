"""Manual-only, schedule-bound StrikerAPI target quote capture for original V2.

No network request occurs at import time. The wrapper requires a verified private
source bundle, owner-authored GitHub source and schedule witnesses, the exact
pinned official Serie A PDF/receipt, and explicit StrikerAPI/GitHub sessions and
tokens. Raw quote bytes remain in the existing owner-only local bundle; only
hashes and fixture identity are published to GitHub. Evaluation remains closed.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Callable, Mapping

from serie_a_v2_github_timestamp_witness import (
    API_BASE as GITHUB_API_BASE,
    publish_bundle_witness,
    verify_witness_comment,
)
from serie_a_v2_schedule_source_binding import (
    verify_schedule_binding_comment,
    verify_schedule_quote_fixture_identity,
    verify_schedule_source_quote_order,
)
from serie_a_v2_strikerapi_target_quote_capture import (
    _load_verified_source_receipt,
    _target_fixture_from_source,
    capture_strikerapi_target_quote,
    verify_private_target_quote_bundle,
)
from research.serie_a_v2_official_schedule_receipt import build_schedule_receipt

MAX_SCHEDULE_RECEIPT_BYTES = 128_000
MAX_OFFICIAL_PDF_BYTES = 10_000_000
MAX_SOURCE_AGE_SECONDS = 24 * 60 * 60
GITHUB_API_VERSION = "2022-11-28"


class ScheduledTargetQuoteCaptureError(ValueError):
    """Raised when an official-schedule-bound target quote cannot be captured safely."""


def _canonical_json(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise ScheduledTargetQuoteCaptureError("schedule metadata is not canonical JSON") from exc


def _unique_pairs(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ScheduledTargetQuoteCaptureError(f"duplicate schedule JSON key: {key}")
        result[key] = value
    return result


def _reject_json_constant(value: str) -> None:
    raise ScheduledTargetQuoteCaptureError(f"non-standard schedule JSON constant: {value}")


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
            raise ScheduledTargetQuoteCaptureError(f"{label} must be ISO-8601") from exc
    else:
        raise ScheduledTargetQuoteCaptureError(f"{label} must be ISO-8601")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ScheduledTargetQuoteCaptureError(f"{label} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _source_age_seconds(source_capture_time: datetime, quote_time: datetime) -> float:
    """Return source age only inside the fixed, inclusive 24-hour window."""
    age = (quote_time - source_capture_time).total_seconds()
    if age < 0 or age > MAX_SOURCE_AGE_SECONDS:
        raise ScheduledTargetQuoteCaptureError(
            "verified source bundle exceeds the fixed 24-hour freshness limit"
        )
    return age


def _fetch_issue_comment(
    session: Any,
    *,
    token: str,
    repository: str,
    comment_id: int,
) -> Mapping[str, Any]:
    if type(comment_id) is not int or comment_id <= 0:
        raise ScheduledTargetQuoteCaptureError("GitHub witness comment ID must be a positive integer")
    if not callable(getattr(session, "get", None)):
        raise ScheduledTargetQuoteCaptureError("an explicit GitHub HTTP session with get() is required")
    url = f"{GITHUB_API_BASE}/repos/{repository}/issues/comments/{comment_id}"
    headers = {
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": GITHUB_API_VERSION,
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
            raise ScheduledTargetQuoteCaptureError("GitHub witness comment could not be fetched without redirects")
        response_headers = getattr(response, "headers", {})
        if not isinstance(response_headers, Mapping):
            raise ScheduledTargetQuoteCaptureError("GitHub witness response headers are malformed")
        content_type = ""
        for key, value in response_headers.items():
            if str(key).casefold() == "content-type":
                content_type = str(value).split(";", 1)[0].strip().casefold()
                break
        if content_type != "application/json":
            raise ScheduledTargetQuoteCaptureError("GitHub witness response must be JSON")
        comment = response.json()
        if not isinstance(comment, Mapping) or comment.get("id") != comment_id:
            raise ScheduledTargetQuoteCaptureError("GitHub returned a different witness comment")
        return comment
    except ScheduledTargetQuoteCaptureError:
        raise
    except Exception as exc:
        raise ScheduledTargetQuoteCaptureError("GitHub witness comment fetch failed") from exc
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass


def _verified_official_schedule(
    schedule_receipt_bytes: bytes,
    pdf_bytes: bytes,
) -> dict[str, Any]:
    if not isinstance(schedule_receipt_bytes, bytes) or not schedule_receipt_bytes:
        raise ScheduledTargetQuoteCaptureError("exact official schedule receipt bytes are required")
    if len(schedule_receipt_bytes) > MAX_SCHEDULE_RECEIPT_BYTES:
        raise ScheduledTargetQuoteCaptureError("official schedule receipt exceeds its fixed size limit")
    if not isinstance(pdf_bytes, bytes) or not pdf_bytes:
        raise ScheduledTargetQuoteCaptureError("exact official schedule PDF bytes are required")
    if len(pdf_bytes) > MAX_OFFICIAL_PDF_BYTES:
        raise ScheduledTargetQuoteCaptureError("official schedule PDF exceeds its fixed size limit")
    try:
        schedule = json.loads(
            schedule_receipt_bytes.decode("utf-8"),
            object_pairs_hook=_unique_pairs,
            parse_constant=_reject_json_constant,
        )
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise ScheduledTargetQuoteCaptureError("official schedule receipt is not valid UTF-8 JSON") from exc
    if not isinstance(schedule, dict) or _canonical_json(schedule) != schedule_receipt_bytes:
        raise ScheduledTargetQuoteCaptureError("official schedule receipt must be exact canonical JSON")
    target = schedule.get("target_fixture")
    if not isinstance(target, Mapping):
        raise ScheduledTargetQuoteCaptureError("official schedule target fixture is missing")
    home = target.get("home")
    away = target.get("away")
    if not isinstance(home, str) or not home.strip() or not isinstance(away, str) or not away.strip():
        raise ScheduledTargetQuoteCaptureError("official schedule target team names are missing")
    try:
        rebuilt = build_schedule_receipt(
            pdf_bytes, target_home=home, target_away=away,
        )
    except Exception as exc:
        raise ScheduledTargetQuoteCaptureError("pinned official schedule PDF could not be independently re-parsed") from exc
    if rebuilt != schedule:
        raise ScheduledTargetQuoteCaptureError("schedule receipt differs from the exact pinned official PDF parse")
    return schedule


def capture_strikerapi_scheduled_target_quote(
    source_bundle_path: str | Path,
    source_game_id: str | int,
    *,
    api_key: str,
    private_dir: str | Path,
    strikerapi_session: Any,
    github_session: Any,
    github_token: str,
    repository: str,
    issue_number: int,
    expected_author: str,
    source_witness_comment_id: int,
    schedule_binding_comment_id: int,
    schedule_receipt_bytes: bytes,
    pdf_bytes: bytes,
    clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    monotonic_ns: Callable[[], int] | None = None,
) -> dict[str, Any]:
    """Verify source and official schedule witnesses before one manual quote request.

    The provider response must then match the official schedule's home/away names,
    source-witness team IDs, game ID and kickoff. A quote-bundle GitHub witness is
    published only after those checks and the source/schedule/quote time order
    is re-verified. This function is never called by a workflow or cron.
    """
    if not isinstance(api_key, str) or not api_key.strip() or "\r" in api_key or "\n" in api_key:
        raise ScheduledTargetQuoteCaptureError("an explicit non-empty StrikerAPI API key is required")
    if not callable(getattr(strikerapi_session, "post", None)):
        raise ScheduledTargetQuoteCaptureError("an explicit StrikerAPI HTTP session with post() is required")
    if not isinstance(github_token, str) or not github_token.strip() or "\r" in github_token or "\n" in github_token:
        raise ScheduledTargetQuoteCaptureError("an explicit GitHub token is required")
    if not callable(getattr(github_session, "get", None)) or not callable(getattr(github_session, "post", None)):
        raise ScheduledTargetQuoteCaptureError("an explicit GitHub HTTP session with get() and post() is required")
    if not callable(clock):
        raise ScheduledTargetQuoteCaptureError("capture clock must be callable")

    schedule = _verified_official_schedule(schedule_receipt_bytes, pdf_bytes)
    try:
        source_receipt, source_digests = _load_verified_source_receipt(
            source_bundle_path, source_game_id,
        )
        target_fixture = _target_fixture_from_source(source_receipt)
    except Exception as exc:
        raise ScheduledTargetQuoteCaptureError("private source bundle verification failed before quote request") from exc
    manifest_sha = source_digests.get("manifest_sha256")
    if not isinstance(manifest_sha, str) or len(manifest_sha) != 64:
        raise ScheduledTargetQuoteCaptureError("verified source bundle lacks its manifest SHA-256")

    source_comment = _fetch_issue_comment(
        github_session, token=github_token, repository=repository,
        comment_id=source_witness_comment_id,
    )
    try:
        source_witness = verify_witness_comment(
            source_comment,
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
            kind="SOURCE_BUNDLE",
            manifest_sha256=manifest_sha,
            target_fixture=target_fixture,
        )
    except Exception as exc:
        raise ScheduledTargetQuoteCaptureError("source-bundle GitHub server-time witness is invalid") from exc

    official_target = schedule["target_fixture"]
    provider_fixture = {
        "game_id": target_fixture["game_id"],
        "home_team_id": target_fixture["home_team_id"],
        "away_team_id": target_fixture["away_team_id"],
        "home_team": official_target["home"],
        "away_team": official_target["away"],
        "kickoff_utc": target_fixture["kickoff_utc"],
    }
    schedule_comment = _fetch_issue_comment(
        github_session, token=github_token, repository=repository,
        comment_id=schedule_binding_comment_id,
    )
    try:
        schedule_witness = verify_schedule_binding_comment(
            schedule_comment,
            schedule_receipt_bytes=schedule_receipt_bytes,
            pdf_bytes=pdf_bytes,
            source_witness=source_witness,
            provider_fixture=provider_fixture,
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
        )
    except Exception as exc:
        raise ScheduledTargetQuoteCaptureError("official schedule/source GitHub binding witness is invalid") from exc

    source_time = _utc(source_witness.get("created_at_utc"), "source witness server time")
    schedule_time = _utc(schedule_witness.get("created_at_utc"), "schedule witness server time")
    source_capture_time = _utc(source_receipt.get("captured_at_utc"), "source capture time")
    kickoff = _utc(target_fixture["kickoff_utc"], "target kickoff")
    if source_capture_time > source_time:
        raise ScheduledTargetQuoteCaptureError(
            "source capture timestamp is after its GitHub server-time witness"
        )
    if not source_time < schedule_time < kickoff:
        raise ScheduledTargetQuoteCaptureError("source and schedule server-time witnesses are not ordered before kickoff")

    source_age_samples: list[float] = []

    def guarded_clock() -> datetime:
        now = _utc(clock(), "capture clock")
        if not schedule_time < now < kickoff:
            raise ScheduledTargetQuoteCaptureError(
                "target quote request/response must occur after the schedule witness and before kickoff"
            )
        try:
            source_age = _source_age_seconds(source_capture_time, now)
        except ScheduledTargetQuoteCaptureError as exc:
            raise ScheduledTargetQuoteCaptureError(
                "verified source bundle exceeds the fixed 24-hour freshness limit before quote request/response"
            ) from exc
        source_age_samples.append(source_age)
        return now

    capture_kwargs: dict[str, Any] = {
        "api_key": api_key,
        "private_dir": private_dir,
        "session": strikerapi_session,
        "clock": guarded_clock,
    }
    if monotonic_ns is not None:
        capture_kwargs["monotonic_ns"] = monotonic_ns
    result = capture_strikerapi_target_quote(
        source_bundle_path, source_game_id, **capture_kwargs,
    )
    if not isinstance(result, Mapping):
        raise ScheduledTargetQuoteCaptureError("target quote capture returned a malformed receipt")
    if result.get("target_outcome_fields_used") is not False:
        raise ScheduledTargetQuoteCaptureError("target quote receipt must not use target outcomes")
    if result.get("quote_receipt_eligible_for_evaluation") is not False:
        raise ScheduledTargetQuoteCaptureError("target quote receipt must remain evaluation-ineligible")
    if len(source_age_samples) < 3:
        raise ScheduledTargetQuoteCaptureError(
            "source freshness was not checked at preflight, request start and response receipt"
        )

    quote_fixture = {
        "game_id": result.get("target_game_id"),
        "home_team_id": result.get("target_home_team_id"),
        "away_team_id": result.get("target_away_team_id"),
        "home_team": result.get("target_home_team_name"),
        "away_team": result.get("target_away_team_name"),
        "kickoff_utc": result.get("target_kickoff_utc"),
    }
    try:
        identity_proof = verify_schedule_quote_fixture_identity(
            source_witness, schedule_witness, quote_fixture,
            kickoff_utc=target_fixture["kickoff_utc"],
        )
    except Exception as exc:
        raise ScheduledTargetQuoteCaptureError(
            "actual provider quote game/team names or IDs do not match the official schedule"
        ) from exc

    snapshots = result.get("snapshots")
    if not isinstance(snapshots, list) or not snapshots:
        raise ScheduledTargetQuoteCaptureError("validated target quote contains no admitted snapshots")
    for index, row in enumerate(snapshots):
        if not isinstance(row, Mapping):
            raise ScheduledTargetQuoteCaptureError(f"quote snapshot {index} is malformed")
        captured = _utc(row.get("captured_at_utc"), f"quote snapshot {index} captured_at")
        if not schedule_time < captured < kickoff:
            raise ScheduledTargetQuoteCaptureError(
                "every provider quote snapshot must follow the schedule witness and precede kickoff"
            )

    private_capture = result.get("private_capture")
    if not isinstance(private_capture, Mapping) or not isinstance(private_capture.get("bundle_path"), str):
        raise ScheduledTargetQuoteCaptureError("private target quote bundle path is missing")
    bundle_path = Path(private_capture["bundle_path"]).expanduser()
    try:
        quote_witness = publish_bundle_witness(
            github_session,
            token=github_token,
            manifest_path=bundle_path / "manifest.json",
            verify_bundle=lambda: verify_private_target_quote_bundle(bundle_path),
            kind="QUOTE_BUNDLE",
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
            target_fixture=target_fixture,
            source_witness=source_witness,
        )
    except Exception as exc:
        raise ScheduledTargetQuoteCaptureError("verified private quote bundle could not receive its GitHub server-time witness") from exc

    try:
        proof = verify_schedule_source_quote_order(
            source_witness,
            schedule_witness,
            quote_witness,
            snapshots,
            kickoff_utc=target_fixture["kickoff_utc"],
            quote_fixture=quote_fixture,
        )
    except Exception as exc:
        raise ScheduledTargetQuoteCaptureError("source/schedule/quote server-time order verification failed") from exc

    return {
        **dict(result),
        "provider_quote_fixture_identity": identity_proof,
        "schedule_source_quote_proof": proof,
        "source_freshness_proof": {
            "source_capture_at_utc": source_capture_time.isoformat(),
            "source_age_samples_seconds": source_age_samples,
            "latest_source_age_seconds_at_quote": max(source_age_samples),
            "max_source_age_seconds": MAX_SOURCE_AGE_SECONDS,
            "source_capture_precedes_source_server_witness": True,
            "freshness_checked_at_preflight_request_and_response": True,
        },
        "quote_witness": {
            "comment_id": quote_witness["comment_id"],
            "created_at_utc": quote_witness["created_at_utc"],
            "payload_sha256": quote_witness["payload_sha256"],
        },
        "quote_receipt_eligible_for_evaluation": False,
        "target_outcomes_read": False,
    }
