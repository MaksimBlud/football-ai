"""Bind a pre-match at-time quote to its verified private source and frozen V2 features.

All capture/composition entry points are manual-only. An explicit capture call
makes the documented StrikerAPI get_line_at_time request and publishes a hash-only
QUOTE_BUNDLE GitHub comment. The joined feature-input helper then re-verifies the
private quote bundle and builds the original 19-feature manifest. No workflow
invokes these entry points; they never write to Supabase or run model inference.
"""
from __future__ import annotations

import hashlib
import io
import json
import stat
import zipfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

import serie_a_v2_strikerapi_target_quote_capture as source_capture
from serie_a_v2_strikerapi_at_time_quote_capture import (
    MAX_MANIFEST_BYTES,
    MAX_SOURCE_ARCHIVE_BYTES,
    MAX_SOURCE_AGE_SECONDS,
    MAX_VALIDATED_PROJECTION_BYTES,
    capture_strikerapi_at_time_market_quote,
    verify_private_at_time_quote_bundle,
)
from serie_a_v2_strikerapi_credit_plan import bind_at_time_quote_fixture_identity
import serie_a_v2_strikerapi_schedule_witness as schedule_witness

SOURCE_BUNDLE_FILES = frozenset({
    "manifest.json",
    "request.json",
    "response.bin",
    "validated.json",
})
SOURCE_FILE_LIMITS = {
    "manifest.json": source_capture.MAX_MANIFEST_BYTES,
    "request.json": source_capture.MAX_REQUEST_BYTES,
    "response.bin": source_capture.MAX_RESPONSE_BYTES,
    "validated.json": source_capture.MAX_VALIDATED_BYTES,
}


class AtTimeSourceBundleError(ValueError):
    """Raised when a verified source bundle cannot safely precede an at-time quote."""


def _utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        raw = value.strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(raw)
        except ValueError as exc:
            raise AtTimeSourceBundleError(f"{label} must be ISO-8601") from exc
    else:
        raise AtTimeSourceBundleError(f"{label} must be ISO-8601")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise AtTimeSourceBundleError(f"{label} must include an explicit timezone")
    return parsed.astimezone(timezone.utc)


def _same_time(left: Any, right: Any, label: str) -> bool:
    return _utc(left, label) == _utc(right, label)


def _verified_source_bundle_zip(bundle: Path) -> bytes:
    try:
        names = {entry.name for entry in bundle.iterdir()}
    except OSError as exc:
        raise AtTimeSourceBundleError("verified source bundle is unreadable") from exc
    if names != SOURCE_BUNDLE_FILES:
        raise AtTimeSourceBundleError("source bundle file inventory is incomplete or unexpected")

    payloads: dict[str, bytes] = {}
    for name in sorted(SOURCE_BUNDLE_FILES):
        try:
            payloads[name] = source_capture._read_regular_file(
                bundle / name,
                max_bytes=SOURCE_FILE_LIMITS[name],
            )
        except Exception as exc:
            raise AtTimeSourceBundleError(f"source bundle member {name} is not safely readable") from exc

    buffer = io.BytesIO()
    try:
        with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_STORED) as archive:
            for name in sorted(payloads):
                info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
                info.compress_type = zipfile.ZIP_STORED
                info.create_system = 3
                info.external_attr = (stat.S_IFREG | 0o400) << 16
                archive.writestr(info, payloads[name])
    except (OSError, ValueError, zipfile.BadZipFile) as exc:
        raise AtTimeSourceBundleError("cannot create deterministic private source archive") from exc

    result = buffer.getvalue()
    if not result or len(result) > MAX_SOURCE_ARCHIVE_BYTES:
        raise AtTimeSourceBundleError("verified source archive is empty or exceeds the fixed size limit")
    return result


def capture_strikerapi_at_time_from_verified_source_bundle(
    source_bundle_path: str | Path,
    source_game_id: str | int,
    *,
    scheduled_fixture: Mapping[str, Any],
    api_key: str,
    private_dir: str | Path,
    session: Any,
    clock=lambda: datetime.now(timezone.utc),
) -> dict[str, Any]:
    """Verify source bundle, bind one outcome-blind fixture projection, then capture 1X2.

    The source target identity/time comes only from the re-verified private source
    receipt. Team abbreviations come only from the exact allowlisted scheduled
    fixture projection returned by project_scheduled_fixture_response(). The
    caller remains responsible for authenticating the raw list_games response,
    its SHA and any server-time witness; this helper does not create that witness.
    The quote remains evaluation-ineligible.
    """
    try:
        bundle, destination = source_capture._reject_quote_directory_inside_source(
            private_dir,
            source_bundle_path,
        )
        receipt, digests = source_capture._load_verified_source_receipt(
            bundle,
            source_game_id,
        )
    except Exception as exc:
        raise AtTimeSourceBundleError(f"private source bundle verification failed before quote request: {exc}") from exc

    validated_path = bundle / "validated.json"
    try:
        validated_bytes = source_capture._read_regular_file(
            validated_path,
            max_bytes=source_capture.MAX_VALIDATED_BYTES,
        )
    except Exception as exc:
        raise AtTimeSourceBundleError("verified source projection cannot be re-read safely") from exc
    if hashlib.sha256(validated_bytes).hexdigest() != digests.get("validated_projection_sha256"):
        raise AtTimeSourceBundleError("verified source projection changed after validation")

    try:
        validated = json.loads(validated_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise AtTimeSourceBundleError("verified source projection is not valid UTF-8 JSON") from exc
    if not isinstance(validated, dict) or not isinstance(validated.get("matches"), dict):
        raise AtTimeSourceBundleError("verified source projection lacks the matches map")

    matches: Mapping[str, Any] = validated["matches"]
    if not matches:
        raise AtTimeSourceBundleError("verified source bundle contains no historical matches")

    fixture = source_capture._target_fixture_from_source(receipt)
    quote_time = _utc(receipt.get("quote_time_utc"), "source receipt quote_time_utc")
    kickoff = _utc(fixture["kickoff_utc"], "source receipt target kickoff")
    if not quote_time < kickoff:
        raise AtTimeSourceBundleError("source receipt quote time must strictly precede target kickoff")

    source_fixture = {
        "game_id": fixture["game_id"],
        "home_team_id": fixture["home_team_id"],
        "away_team_id": fixture["away_team_id"],
        "kickoff_utc": fixture["kickoff_utc"],
    }
    try:
        fixture_identity_binding = bind_at_time_quote_fixture_identity(
            source_fixture,
            scheduled_fixture,
        )
    except Exception as exc:
        raise AtTimeSourceBundleError(
            "outcome-blind scheduled fixture identity binding failed before quote request"
        ) from exc

    source_capture_times: list[datetime] = []
    for match_id, row in matches.items():
        if not isinstance(row, dict) or not isinstance(row.get("source_receipt"), dict):
            raise AtTimeSourceBundleError(f"source match {match_id!r} lacks its validated receipt")
        source = row["source_receipt"]
        for field in (
            "target_game_id",
            "target_home_team_id",
            "target_away_team_id",
            "captured_at_utc",
            "provider_updated_at_utc",
            "quote_time_utc",
            "target_kickoff_utc",
            "request_league",
        ):
            if field not in source:
                raise AtTimeSourceBundleError(f"source match {match_id!r} lacks {field}")
        if str(source["target_game_id"]) != fixture["game_id"]:
            raise AtTimeSourceBundleError("source rows refer to different target game IDs")
        if str(source["target_home_team_id"]) != fixture["home_team_id"]:
            raise AtTimeSourceBundleError("source rows refer to different target home-team IDs")
        if str(source["target_away_team_id"]) != fixture["away_team_id"]:
            raise AtTimeSourceBundleError("source rows refer to different target away-team IDs")
        if str(source["request_league"]).casefold() != "seriea":
            raise AtTimeSourceBundleError("source rows must all be scoped to Serie A")
        if not _same_time(source["quote_time_utc"], quote_time, "source quote time"):
            raise AtTimeSourceBundleError("source rows do not share the verified quote time")
        if not _same_time(source["target_kickoff_utc"], kickoff, "source target kickoff"):
            raise AtTimeSourceBundleError("source rows do not share the verified target kickoff")
        if source.get("source_before_quote") is not True:
            raise AtTimeSourceBundleError("a source row does not prove source-before-quote")
        if source.get("target_quote_is_pre_match") is not True:
            raise AtTimeSourceBundleError("a source row does not prove pre-kickoff quote timing")
        if source.get("provider_updated_before_capture") is not True:
            raise AtTimeSourceBundleError("a provider update does not precede its source capture")
        captured_at = _utc(source["captured_at_utc"], "source captured_at_utc")
        provider_updated = _utc(source["provider_updated_at_utc"], "provider_updated_at_utc")
        if not provider_updated <= captured_at < quote_time < kickoff:
            raise AtTimeSourceBundleError("source/provider/quote/kickoff timestamps are not strictly ordered")
        source_capture_times.append(captured_at)

    latest_source_capture = max(source_capture_times)
    if not latest_source_capture < quote_time:
        raise AtTimeSourceBundleError("latest source capture does not precede the quote time")
    source_age_seconds = (quote_time - latest_source_capture).total_seconds()
    if source_age_seconds > MAX_SOURCE_AGE_SECONDS:
        raise AtTimeSourceBundleError(
            "verified source bundle exceeds the fixed 24-hour freshness limit at quote time"
        )

    source_archive_bytes = _verified_source_bundle_zip(bundle)
    try:
        after_digests = source_capture.verify_private_capture_bundle(bundle)
    except Exception as exc:
        raise AtTimeSourceBundleError("source bundle changed or failed re-verification before quote") from exc
    if dict(after_digests) != dict(digests):
        raise AtTimeSourceBundleError("source bundle digests changed while preparing the quote")

    source_archive_sha = hashlib.sha256(source_archive_bytes).hexdigest()
    result = capture_strikerapi_at_time_market_quote(
        fixture["game_id"],
        at_utc=quote_time,
        target_kickoff_utc=kickoff,
        expected_home_abbrev=fixture_identity_binding["expected_home_abbrev"],
        expected_away_abbrev=fixture_identity_binding["expected_away_abbrev"],
        fixture_identity_binding=fixture_identity_binding,
        source_archive_bytes=source_archive_bytes,
        expected_source_archive_sha256=source_archive_sha,
        source_archive_captured_at_utc=latest_source_capture,
        api_key=api_key,
        private_dir=destination,
        session=session,
        clock=clock,
    )
    if not isinstance(result, dict):
        raise AtTimeSourceBundleError("at-time capture returned a malformed result")
    result = dict(result)
    result["source_bundle_attestation"] = {
        "source_game_id": str(source_game_id),
        "source_match_count": len(matches),
        "source_bundle_manifest_sha256": str(digests["manifest_sha256"]),
        "source_bundle_request_body_sha256": str(digests["request_body_sha256"]),
        "source_bundle_response_body_sha256": str(digests["response_body_sha256"]),
        "source_bundle_validated_projection_sha256": str(digests["validated_projection_sha256"]),
        "source_bundle_archive_sha256": source_archive_sha,
        "target_game_id": fixture["game_id"],
        "target_home_team_id": fixture["home_team_id"],
        "target_away_team_id": fixture["away_team_id"],
        "quote_time_utc": quote_time.isoformat(),
        "target_kickoff_utc": kickoff.isoformat(),
        "latest_source_capture_at_utc": latest_source_capture.isoformat(),
        "source_age_seconds_at_quote": source_age_seconds,
        "max_source_age_seconds": MAX_SOURCE_AGE_SECONDS,
        "source_before_quote_verified": True,
        "fixture_identity_binding": fixture_identity_binding,
        "fixture_identity_sha256": fixture_identity_binding["fixture_identity_sha256"],
        "fixture_identity_source": fixture_identity_binding["fixture_identity_source"],
        "fixture_identity_bound_before_quote": True,
        "schedule_witness_authenticated": False,
    }
    return result


def capture_strikerapi_at_time_from_verified_source_bundle_with_schedule_witness(
    source_bundle_path: str | Path,
    source_game_id: str | int,
    *,
    schedule_request_body: bytes,
    schedule_response_body: bytes,
    schedule_response_received_at_utc: datetime | str,
    source_witness_comment_id: int,
    schedule_witness_comment_id: int,
    github_token: str,
    github_session: Any,
    repository: str,
    issue_number: int,
    expected_author: str,
    api_key: str,
    private_dir: str | Path,
    session: Any,
    clock=lambda: datetime.now(timezone.utc),
) -> dict[str, Any]:
    """Capture only after exact source and outcome-blind schedule witnesses are re-read.

    The list_games request/response bytes remain private. GitHub comments contain
    only their SHA-256 digests, the exact fixture identity and witness references.
    This is manual-only; no workflow invokes it and it never writes to Supabase.
    """
    try:
        bundle, destination = source_capture._reject_quote_directory_inside_source(
            private_dir,
            source_bundle_path,
        )
        receipt, digests = source_capture._load_verified_source_receipt(
            bundle,
            source_game_id,
        )
        fixture = source_capture._target_fixture_from_source(receipt)
    except Exception as exc:
        raise AtTimeSourceBundleError(
            f"private source bundle verification failed before schedule witness: {exc}"
        ) from exc

    source_fixture = {
        "game_id": fixture["game_id"],
        "home_team_id": fixture["home_team_id"],
        "away_team_id": fixture["away_team_id"],
        "kickoff_utc": fixture["kickoff_utc"],
    }
    try:
        source_comment = schedule_witness.fetch_github_comment(
            github_session,
            token=github_token,
            repository=repository,
            comment_id=source_witness_comment_id,
        )
        verified_source_witness = schedule_witness.verify_source_bundle_witness_comment(
            source_comment,
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
            manifest_sha256=digests["manifest_sha256"],
            target_fixture=source_fixture,
        )
        schedule_comment = schedule_witness.fetch_github_comment(
            github_session,
            token=github_token,
            repository=repository,
            comment_id=schedule_witness_comment_id,
        )
        verified_schedule_witness = schedule_witness.verify_schedule_witness_comment(
            schedule_comment,
            schedule_request_body,
            schedule_response_body,
            target_game_id=fixture["game_id"],
            response_received_at_utc=schedule_response_received_at_utc,
            source_witness=verified_source_witness,
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
        )
    except Exception as exc:
        raise AtTimeSourceBundleError(
            f"source or schedule server-time witness failed before quote request: {exc}"
        ) from exc

    quote_time = _utc(receipt.get("quote_time_utc"), "source receipt quote_time_utc")
    kickoff = _utc(fixture["kickoff_utc"], "source receipt target kickoff")
    schedule_time = _utc(
        verified_schedule_witness["created_at_utc"],
        "schedule witness server time",
    )
    if not schedule_time < quote_time < kickoff:
        raise AtTimeSourceBundleError(
            "schedule witness must precede the requested quote time and target kickoff"
        )

    try:
        scheduled_fixture = schedule_witness.project_scheduled_fixture_from_response_bytes(
            schedule_request_body,
            schedule_response_body,
            target_game_id=fixture["game_id"],
            response_received_at_utc=schedule_time,
        )
    except Exception as exc:
        raise AtTimeSourceBundleError(
            f"raw list_games schedule projection failed before quote request: {exc}"
        ) from exc

    result = capture_strikerapi_at_time_from_verified_source_bundle(
        source_bundle_path,
        source_game_id,
        scheduled_fixture=scheduled_fixture,
        api_key=api_key,
        private_dir=private_dir,
        session=session,
        clock=clock,
    )
    if not isinstance(result, dict):
        raise AtTimeSourceBundleError("schedule-witnessed at-time capture returned a malformed result")
    books = result.get("books")
    if not isinstance(books, list) or not books:
        raise AtTimeSourceBundleError("schedule-witnessed at-time capture contains no validated bookmaker rows")
    captured_times = []
    for index, row in enumerate(books):
        if not isinstance(row, Mapping):
            raise AtTimeSourceBundleError(f"validated bookmaker row {index} is malformed")
        captured = _utc(row.get("captured_at_utc"), f"bookmaker row {index} captured_at_utc")
        if not schedule_time < captured <= quote_time or captured >= kickoff:
            raise AtTimeSourceBundleError(
                "provider quote was captured outside the schedule-witnessed pre-kickoff window; "
                "the private quote bundle is retained but remains evaluation-ineligible"
            )
        captured_times.append(captured)

    attestation = result.get("source_bundle_attestation")
    if not isinstance(attestation, dict):
        raise AtTimeSourceBundleError("at-time capture lacks its source-bundle attestation")
    private_capture = result.get("private_capture")
    if not isinstance(private_capture, Mapping) or not private_capture.get("bundle_path"):
        raise AtTimeSourceBundleError("at-time capture lacks its private quote bundle path")
    quote_bundle_path = Path(str(private_capture["bundle_path"])).expanduser()
    try:
        quote_digests = verify_private_at_time_quote_bundle(quote_bundle_path)
        quote_manifest_bytes = source_capture._read_regular_file(
            quote_bundle_path / "manifest.json",
            max_bytes=MAX_MANIFEST_BYTES,
        )
        quote_validated_bytes = source_capture._read_regular_file(
            quote_bundle_path / "validated.json",
            max_bytes=MAX_VALIDATED_PROJECTION_BYTES,
        )
        quote_manifest = json.loads(quote_manifest_bytes.decode("utf-8"))
        quote_validated = json.loads(quote_validated_bytes.decode("utf-8"))
    except Exception as exc:
        raise AtTimeSourceBundleError(
            "private at-time quote bundle failed exact re-verification after capture"
        ) from exc
    if (
        not isinstance(quote_manifest, dict)
        or not isinstance(quote_validated, dict)
        or hashlib.sha256(quote_manifest_bytes).hexdigest() != quote_digests.get("manifest_sha256")
        or hashlib.sha256(quote_validated_bytes).hexdigest() != quote_digests.get("validated_projection_sha256")
    ):
        raise AtTimeSourceBundleError("private quote bundle manifest/projection SHA-256 mismatch")
    source_archive_sha = str(attestation.get("source_bundle_archive_sha256", "")).strip()
    if (
        str(quote_manifest.get("game_id", "")).strip() != fixture["game_id"]
        or not _same_time(quote_manifest.get("target_kickoff_utc"), kickoff, "quote manifest kickoff")
        or str(quote_manifest.get("source_archive_sha256", "")).strip() != source_archive_sha
        or quote_digests.get("source_archive_sha256") != source_archive_sha
        or str(quote_validated.get("game_id", "")).strip() != fixture["game_id"]
        or not _same_time(quote_validated.get("target_kickoff_utc"), kickoff, "validated quote kickoff")
        or quote_validated.get("books") != books
    ):
        raise AtTimeSourceBundleError("private quote bundle does not bind the exact source fixture and captured books")
    identity_binding = quote_manifest.get("fixture_identity_binding")
    identity_payload = identity_binding.get("fixture_identity_payload") if isinstance(identity_binding, Mapping) else None
    if (
        not isinstance(identity_payload, Mapping)
        or str(identity_payload.get("game_id", "")).strip() != fixture["game_id"]
        or str(identity_payload.get("home_team_id", "")).strip() != fixture["home_team_id"]
        or str(identity_payload.get("away_team_id", "")).strip() != fixture["away_team_id"]
        or not _same_time(identity_payload.get("kickoff_utc"), kickoff, "quote fixture identity kickoff")
    ):
        raise AtTimeSourceBundleError("private quote manifest fixture identity differs from the verified source fixture")
    quote_source_receipt = quote_validated.get("source_receipt")
    if (
        not isinstance(quote_source_receipt, Mapping)
        or quote_source_receipt.get("source_archive_sha256") != source_archive_sha
        or quote_source_receipt.get("source_before_every_book_capture") is not True
        or quote_validated.get("target_outcomes_read") is not False
        or quote_validated.get("evaluation_gate_open") is not False
        or quote_validated.get("eligible_for_frozen_prospective_cohort") is not False
        or quote_validated.get("no_bet") is not True
    ):
        raise AtTimeSourceBundleError("private quote bundle violates the research-only source/evaluation contract")
    quote_snapshots = [{"captured_at_utc": row["captured_at_utc"]} for row in books]
    try:
        quote_witness = schedule_witness.create_quote_bundle_witness(
            github_session,
            token=github_token,
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
            source_witness_comment_id=source_witness_comment_id,
            source_manifest_sha256=digests["manifest_sha256"],
            source_target_fixture=source_fixture,
            schedule_witness_comment_id=schedule_witness_comment_id,
            schedule_request_body=schedule_request_body,
            schedule_response_body=schedule_response_body,
            schedule_response_received_at_utc=schedule_response_received_at_utc,
            target_game_id=fixture["game_id"],
            quote_manifest_sha256=quote_digests["manifest_sha256"],
            quote_source_archive_sha256=quote_digests["source_archive_sha256"],
            quote_snapshots=quote_snapshots,
            kickoff_utc=kickoff.isoformat(),
        )
    except Exception as exc:
        raise AtTimeSourceBundleError(
            "private quote bundle was retained, but its GitHub server-time witness failed; receipt remains evaluation-ineligible"
        ) from exc
    proof = quote_witness.get("proof") if isinstance(quote_witness, Mapping) else None
    if (
        not isinstance(proof, Mapping)
        or proof.get("source_before_schedule_server_time_attested") is not True
        or proof.get("schedule_before_quote_server_time_attested") is not True
        or proof.get("quote_receipt_eligible_for_evaluation") is not False
    ):
        raise AtTimeSourceBundleError("quote bundle server-time proof is incomplete or evaluation eligibility changed")

    schedule_payload = verified_schedule_witness["payload"]
    attestation.update({
        "source_witness_authenticated": True,
        "source_witness_comment_id": verified_source_witness["comment_id"],
        "source_witness_created_at_utc": verified_source_witness["created_at_utc"],
        "source_witness_payload_sha256": verified_source_witness["payload_sha256"],
        "schedule_witness_authenticated": True,
        "schedule_witness_comment_id": verified_schedule_witness["comment_id"],
        "schedule_witness_created_at_utc": schedule_time.isoformat(),
        "schedule_witness_payload_sha256": verified_schedule_witness["payload_sha256"],
        "schedule_request_sha256": schedule_payload["request_sha256"],
        "schedule_response_sha256": schedule_payload["response_sha256"],
        "schedule_response_client_observed_at_utc": schedule_payload["client_observed_at_utc"],
        "schedule_response_client_clock_server_attested": False,
        "schedule_response_bytes_attested_present_by_utc": schedule_time.isoformat(),
        "schedule_witness_precedes_all_quote_captures": True,
        "earliest_quote_captured_at_utc": min(captured_times).isoformat(),
        "latest_quote_captured_at_utc": max(captured_times).isoformat(),
        "quote_witness_authenticated": True,
        "quote_witness_comment_id": quote_witness["comment_id"],
        "quote_witness_created_at_utc": quote_witness["created_at_utc"],
        "quote_witness_payload_sha256": quote_witness["payload_sha256"],
        "quote_bundle_manifest_sha256": quote_digests["manifest_sha256"],
        "quote_bundle_source_archive_sha256": quote_digests["source_archive_sha256"],
        "quote_bundle_server_time_attested": True,
        "source_schedule_quote_order": dict(proof),
        "quote_receipt_eligible_for_evaluation": False,
        "target_outcomes_read": False,
    })
    return result

def capture_strikerapi_at_time_and_build_attested_v2_input(
    source_bundle_path: str | Path,
    source_game_id: str | int,
    *,
    schedule_request_body: bytes,
    schedule_response_body: bytes,
    schedule_response_received_at_utc: datetime | str,
    source_witness_comment_id: int,
    schedule_witness_comment_id: int,
    github_token: str,
    github_session: Any,
    repository: str,
    issue_number: int,
    expected_author: str,
    api_key: str,
    private_dir: str | Path,
    session: Any,
    clock=lambda: datetime.now(timezone.utc),
) -> dict[str, Any]:
    """Capture a witnessed pre-kickoff quote, then build the same-source frozen V2 features.

    This is an explicit manual-only composition of the existing source/schedule/
    quote capture and attested frozen-feature builder. It does not parse bookmaker
    prices, calculate a market anchor, run shadow inference, read outcomes, or
    write to Supabase. Raw quote prices remain in the private quote bundle only.
    """
    captured = capture_strikerapi_at_time_from_verified_source_bundle_with_schedule_witness(
        source_bundle_path,
        source_game_id,
        schedule_request_body=schedule_request_body,
        schedule_response_body=schedule_response_body,
        schedule_response_received_at_utc=schedule_response_received_at_utc,
        source_witness_comment_id=source_witness_comment_id,
        schedule_witness_comment_id=schedule_witness_comment_id,
        github_token=github_token,
        github_session=github_session,
        repository=repository,
        issue_number=issue_number,
        expected_author=expected_author,
        api_key=api_key,
        private_dir=private_dir,
        session=session,
        clock=clock,
    )
    if not isinstance(captured, Mapping):
        raise AtTimeSourceBundleError("schedule-witnessed quote capture returned malformed output")
    attestation = captured.get("source_bundle_attestation")
    if not isinstance(attestation, Mapping):
        raise AtTimeSourceBundleError("quote capture lacks its source/schedule/quote attestation")

    required_true = (
        "source_before_quote_verified",
        "source_witness_authenticated",
        "schedule_witness_authenticated",
        "schedule_witness_precedes_all_quote_captures",
        "quote_witness_authenticated",
        "quote_bundle_server_time_attested",
    )
    if any(attestation.get(name) is not True for name in required_true):
        raise AtTimeSourceBundleError("source/schedule/quote witness chain is incomplete")
    proof = attestation.get("source_schedule_quote_order")
    if (
        not isinstance(proof, Mapping)
        or proof.get("source_before_schedule_server_time_attested") is not True
        or proof.get("schedule_before_quote_server_time_attested") is not True
        or proof.get("quote_receipt_eligible_for_evaluation") is not False
        or attestation.get("quote_receipt_eligible_for_evaluation") is not False
        or attestation.get("target_outcomes_read") is not False
    ):
        raise AtTimeSourceBundleError("quote witness proof is incomplete or evaluation eligibility changed")

    private_capture = captured.get("private_capture")
    if not isinstance(private_capture, Mapping) or not private_capture.get("bundle_path"):
        raise AtTimeSourceBundleError("verified quote capture lacks its private bundle path")
    try:
        quote_digests = verify_private_at_time_quote_bundle(private_capture["bundle_path"])
    except Exception as exc:
        raise AtTimeSourceBundleError("private quote bundle failed final SHA and projection re-verification") from exc
    if (
        quote_digests.get("manifest_sha256") != attestation.get("quote_bundle_manifest_sha256")
        or quote_digests.get("source_archive_sha256") != attestation.get("source_bundle_archive_sha256")
        or quote_digests.get("source_archive_sha256") != attestation.get("quote_bundle_source_archive_sha256")
    ):
        raise AtTimeSourceBundleError("quote bundle SHA does not match the witnessed source/quote attestation")

    try:
        source_receipt, source_digests = source_capture._load_verified_source_receipt(
            Path(source_bundle_path),
            source_game_id,
        )
    except Exception as exc:
        raise AtTimeSourceBundleError("source bundle failed final verification before frozen feature build") from exc
    if source_digests.get("manifest_sha256") != attestation.get("source_bundle_manifest_sha256"):
        raise AtTimeSourceBundleError("feature source bundle differs from the quote-witnessed source bundle")
    feature_as_of = _utc(source_receipt.get("quote_time_utc"), "source receipt quote_time_utc")

    from serie_a_v2_strikerapi_attested_feature_manifest import (
        FROZEN_SHA,
        build_strikerapi_attested_frozen_feature_manifest_from_private_bundle,
    )

    try:
        feature_result = build_strikerapi_attested_frozen_feature_manifest_from_private_bundle(
            str(source_bundle_path),
            source_game_id,
            source_witness_comment_id=source_witness_comment_id,
            schedule_witness_comment_id=schedule_witness_comment_id,
            schedule_request_body=schedule_request_body,
            schedule_response_body=schedule_response_body,
            target_game_id=attestation.get("target_game_id"),
            schedule_response_received_at_utc=schedule_response_received_at_utc,
            feature_as_of_utc=feature_as_of.isoformat(),
            repository=repository,
            issue_number=issue_number,
            expected_author=expected_author,
            token=github_token,
            session=github_session,
        )
    except Exception as exc:
        raise AtTimeSourceBundleError("attested original frozen V2 feature build failed after quote verification") from exc
    if not isinstance(feature_result, Mapping):
        raise AtTimeSourceBundleError("attested frozen feature builder returned malformed output")

    expected_feature_bindings = {
        "candidate_sha256": FROZEN_SHA,
        "feature_count": 19,
        "source_bundle_manifest_sha256": attestation.get("source_bundle_manifest_sha256"),
        "source_witness_comment_id": attestation.get("source_witness_comment_id"),
        "schedule_witness_comment_id": attestation.get("schedule_witness_comment_id"),
        "schedule_request_sha256": attestation.get("schedule_request_sha256"),
        "schedule_response_sha256": attestation.get("schedule_response_sha256"),
    }
    for field, expected in expected_feature_bindings.items():
        if feature_result.get(field) != expected:
            raise AtTimeSourceBundleError(f"frozen feature manifest does not bind the witnessed {field}")
    if (
        _utc(feature_result.get("feature_as_of_utc"), "feature manifest as-of") != feature_as_of
        or not feature_as_of < _utc(attestation.get("quote_witness_created_at_utc"), "quote witness server time")
        < _utc(attestation.get("target_kickoff_utc"), "quote target kickoff")
        or _utc(feature_result.get("target_kickoff_utc"), "feature manifest kickoff")
        != _utc(attestation.get("target_kickoff_utc"), "quote target kickoff")
        or feature_result.get("target_event_id") != attestation.get("target_game_id")
        or feature_result.get("source_bundle_verified") is not True
        or feature_result.get("source_before_quote_verified") is not True
        or feature_result.get("source_witness_authenticated") is not True
        or _utc(feature_result.get("source_witness_created_at_utc"), "feature source witness time")
        != _utc(attestation.get("source_witness_created_at_utc"), "quote source witness time")
        or feature_result.get("schedule_witness_authenticated") is not True
        or _utc(feature_result.get("schedule_witness_created_at_utc"), "feature schedule witness time")
        != _utc(attestation.get("schedule_witness_created_at_utc"), "quote schedule witness time")
        or feature_result.get("fixture_identity_authenticated") is not True
        or feature_result.get("target_outcomes_read") is not False
        or feature_result.get("target_outcomes_scored") is not False
        or feature_result.get("evaluation_gate_open") is not False
        or feature_result.get("eligible_for_frozen_prospective_cohort") is not False
        or feature_result.get("eligible_for_product_publication") is not False
        or feature_result.get("no_bet") is not True
    ):
        raise AtTimeSourceBundleError("frozen feature manifest violates the pre-match research-only contract")

    books = captured.get("books")
    if not isinstance(books, list) or not books:
        raise AtTimeSourceBundleError("verified quote capture has no bookmaker snapshots")
    schedule_time = _utc(attestation.get("schedule_witness_created_at_utc"), "schedule witness server time")
    quote_witness_time = _utc(attestation.get("quote_witness_created_at_utc"), "quote witness server time")
    kickoff = _utc(attestation.get("target_kickoff_utc"), "target kickoff")
    bookmaker_captures = []
    for index, row in enumerate(books):
        if not isinstance(row, Mapping):
            raise AtTimeSourceBundleError(f"bookmaker capture {index} is malformed")
        bookmaker = row.get("bookmaker")
        if not isinstance(bookmaker, str) or not bookmaker.strip():
            raise AtTimeSourceBundleError(f"bookmaker capture {index} lacks its bookmaker name")
        captured_at = _utc(row.get("captured_at_utc"), f"bookmaker capture {index} time")
        if not schedule_time < captured_at <= quote_witness_time or not captured_at < kickoff:
            raise AtTimeSourceBundleError(f"bookmaker capture {index} falls outside the witnessed pre-kickoff window")
        bookmaker_captures.append({
            "bookmaker": bookmaker.strip(),
            "captured_at_utc": captured_at.isoformat(),
        })

    feature_manifest = feature_result.get("feature_manifest")
    feature_values = feature_manifest.get("features") if isinstance(feature_manifest, Mapping) else None
    if not isinstance(feature_values, Mapping) or len(feature_values) != 19:
        raise AtTimeSourceBundleError("original frozen feature manifest does not contain exactly 19 features")

    return {
        "schema_version": "SERIE_A_V2_STRIKERAPI_WITNESSED_QUOTE_FEATURE_INPUT_V1",
        "mode": "SOURCE_SCHEDULE_QUOTE_AND_FROZEN_FEATURES_VERIFIED_NO_INFERENCE",
        "candidate_sha256": feature_result["candidate_sha256"],
        "feature_as_of_utc": feature_result["feature_as_of_utc"],
        "target_event_id": feature_result["target_event_id"],
        "target_kickoff_utc": feature_result["target_kickoff_utc"],
        "target_home_team": feature_result["target_home_team"],
        "target_away_team": feature_result["target_away_team"],
        "historical_match_rows": feature_result["historical_match_rows"],
        "feature_count": feature_result["feature_count"],
        "feature_manifest": dict(feature_manifest),
        "card_stats_policy": feature_result["card_stats_policy"],
        "source_bundle_manifest_sha256": attestation["source_bundle_manifest_sha256"],
        "source_bundle_archive_sha256": attestation["source_bundle_archive_sha256"],
        "quote_bundle_manifest_sha256": quote_digests["manifest_sha256"],
        "quote_bundle_source_archive_sha256": quote_digests["source_archive_sha256"],
        "quote_bundle_request_body_sha256": quote_digests["request_body_sha256"],
        "quote_bundle_response_body_sha256": quote_digests["response_body_sha256"],
        "quote_bundle_validated_projection_sha256": quote_digests["validated_projection_sha256"],
        "source_witness_comment_id": attestation["source_witness_comment_id"],
        "source_witness_created_at_utc": attestation["source_witness_created_at_utc"],
        "schedule_witness_comment_id": attestation["schedule_witness_comment_id"],
        "schedule_witness_created_at_utc": attestation["schedule_witness_created_at_utc"],
        "schedule_request_sha256": attestation["schedule_request_sha256"],
        "schedule_response_sha256": attestation["schedule_response_sha256"],
        "quote_witness_comment_id": attestation["quote_witness_comment_id"],
        "quote_witness_created_at_utc": attestation["quote_witness_created_at_utc"],
        "quote_witness_payload_sha256": attestation["quote_witness_payload_sha256"],
        "source_schedule_quote_order": dict(proof),
        "bookmaker_captures": bookmaker_captures,
        "source_before_quote_verified": True,
        "schedule_witness_authenticated": True,
        "quote_capture_verified": True,
        "feature_manifest_verified": True,
        "market_anchor_available": False,
        "shadow_inference_executed": False,
        "target_outcomes_read": False,
        "target_outcomes_scored": False,
        "evaluation_gate_open": False,
        "eligible_for_frozen_prospective_cohort": False,
        "eligible_for_product_publication": False,
        "no_bet": True,
        "the_odds_api_calls": 0,
        "supabase_writes": 0,
        "production_artifact_changes": 0,
        "training_or_promotion": False,
    }
