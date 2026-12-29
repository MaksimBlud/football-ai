"""Manual-only private HTTP capture for original V2 target 1X2 quotes.

The client verifies an existing private get_game source bundle before it sends
get_line_movement. Raw quote bytes remain in an owner-only local bundle.
No API call occurs at import time and no workflow invokes this module.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import time
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from serie_a_v2_strikerapi_private_capture import verify_private_capture_bundle
from serie_a_v2_strikerapi_quote_receipt import (
    API_PATH as QUOTE_API_PATH,
    validate_strikerapi_target_quote_receipt,
)
from serie_a_v2_strikerapi_rights_gate import (
    StrikerApiRightsGateError,
    require_strikerapi_quote_capture_authorized,
)

API_URL = "https://mcp.strikerapi.com/v1/get_line_movement"
API_PATH = "/v1/get_line_movement"
SCHEMA_VERSION = "SERIE_A_V2_STRIKERAPI_PRIVATE_TARGET_QUOTE_CAPTURE_V1"
MAX_REQUEST_BYTES = 8_192
MAX_RESPONSE_BYTES = 4_000_000
MAX_VALIDATED_BYTES = 2_000_000
MAX_MANIFEST_BYTES = 1_000_000
READ_CHUNK_BYTES = 64 * 1024
REQUEST_TIMEOUT = (5, 30)
SOURCE_RECEIPT_FIELDS = frozenset({
    "raw_response_sha256", "captured_at_utc", "provider_updated_at_utc",
    "target_kickoff_utc", "request_league", "target_game_id",
    "target_home_team_id", "target_away_team_id",
})


class TargetQuoteCaptureError(ValueError):
    """Raised when a private target quote cannot be safely captured."""


def _canonical_json(value: Any) -> bytes:
    try:
        return json.dumps(
            value, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        ).encode("utf-8")
    except (TypeError, ValueError) as exc:
        raise TargetQuoteCaptureError("capture metadata is not canonical JSON") from exc


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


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
            raise TargetQuoteCaptureError(f"{label} must be ISO-8601") from exc
    else:
        raise TargetQuoteCaptureError(f"{label} must be ISO-8601")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise TargetQuoteCaptureError(f"{label} must include an explicit UTC offset")
    return parsed.astimezone(timezone.utc)


def _clock_now(clock: Callable[[], datetime]) -> datetime:
    value = clock()
    if not isinstance(value, datetime):
        raise TargetQuoteCaptureError("capture clock must return a datetime")
    return _utc(value, "capture clock")


def _text(value: Any, label: str) -> str:
    if isinstance(value, bool) or not isinstance(value, (str, int)):
        raise TargetQuoteCaptureError(f"{label} must be a non-empty string or integer id")
    result = str(value).strip()
    if not result:
        raise TargetQuoteCaptureError(f"{label} must be a non-empty string or integer id")
    return result


def _assert_outside_workspace(path: Path) -> Path:
    candidate = path.expanduser()
    for parent in (candidate, *candidate.parents):
        if parent.is_symlink():
            raise TargetQuoteCaptureError("private capture paths must not traverse symlinks")
    resolved = candidate.resolve()
    repo_root = Path(__file__).resolve().parent
    if resolved == repo_root or repo_root in resolved.parents:
        raise TargetQuoteCaptureError("private quote captures must remain outside the repository")
    workspace = os.environ.get("GITHUB_WORKSPACE")
    if workspace:
        workspace_path = Path(workspace).resolve()
        if resolved == workspace_path or workspace_path in resolved.parents:
            raise TargetQuoteCaptureError("private quote captures must remain outside GITHUB_WORKSPACE")
    return resolved


def _reject_quote_directory_inside_source(
    private_dir: str | Path,
    source_bundle_path: str | Path,
) -> tuple[Path, Path]:
    source_bundle = _assert_outside_workspace(Path(source_bundle_path))
    destination = _assert_outside_workspace(Path(private_dir))
    if destination == source_bundle or source_bundle in destination.parents:
        raise TargetQuoteCaptureError(
            "private quote directory must not be inside the verified source bundle"
        )
    return source_bundle, destination


def _safe_private_directory(path: str | Path) -> Path:
    resolved = _assert_outside_workspace(Path(path))
    try:
        resolved.mkdir(parents=True, exist_ok=True, mode=0o700)
    except OSError as exc:
        raise TargetQuoteCaptureError("cannot create private quote directory") from exc
    if resolved.is_symlink() or not resolved.is_dir():
        raise TargetQuoteCaptureError("private quote path must be a real directory")
    try:
        mode = stat.S_IMODE(resolved.stat().st_mode)
    except OSError as exc:
        raise TargetQuoteCaptureError("cannot inspect private quote directory permissions") from exc
    if mode & 0o077:
        raise TargetQuoteCaptureError("private quote directory is accessible to group or other users")
    return resolved


def _read_regular_file(path: Path, *, max_bytes: int) -> bytes:
    try:
        info = path.lstat()
    except OSError as exc:
        raise TargetQuoteCaptureError("private bundle file is missing") from exc
    if not stat.S_ISREG(info.st_mode) or info.st_size < 0 or info.st_size > max_bytes:
        raise TargetQuoteCaptureError("private bundle member is not a bounded regular file")
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise TargetQuoteCaptureError("cannot safely open private bundle member") from exc
    try:
        opened = os.fstat(fd)
        if not stat.S_ISREG(opened.st_mode) or opened.st_size != info.st_size:
            raise TargetQuoteCaptureError("private bundle member changed while opening")
        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(fd, min(READ_CHUNK_BYTES, max_bytes - total + 1))
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise TargetQuoteCaptureError("private bundle member exceeds the size limit")
            chunks.append(chunk)
        return b"".join(chunks)
    finally:
        os.close(fd)


def _load_verified_source_receipt(
    source_bundle_path: str | Path,
    source_game_id: str | int,
) -> tuple[dict[str, Any], dict[str, str]]:
    bundle = _assert_outside_workspace(Path(source_bundle_path))
    if not bundle.is_dir():
        raise TargetQuoteCaptureError("verified source bundle must be a directory")
    try:
        digests = verify_private_capture_bundle(bundle)
    except Exception as exc:
        raise TargetQuoteCaptureError("source bundle verification failed before quote request") from exc
    if not isinstance(digests, Mapping):
        raise TargetQuoteCaptureError("source bundle verifier returned malformed digests")
    validated_sha = digests.get("validated_projection_sha256")
    if not isinstance(validated_sha, str) or len(validated_sha) != 64:
        raise TargetQuoteCaptureError("source bundle lacks a validated projection SHA-256")
    validated_bytes = _read_regular_file(bundle / "validated.json", max_bytes=MAX_VALIDATED_BYTES)
    if _sha256(validated_bytes) != validated_sha:
        raise TargetQuoteCaptureError("verified source projection changed after bundle verification")
    try:
        validated = json.loads(validated_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TargetQuoteCaptureError("source validated projection is not valid UTF-8 JSON") from exc
    if not isinstance(validated, dict) or not isinstance(validated.get("matches"), dict):
        raise TargetQuoteCaptureError("source validated projection lacks its matches map")
    game_id = _text(source_game_id, "source_game_id")
    match = validated["matches"].get(game_id)
    if not isinstance(match, dict) or not isinstance(match.get("source_receipt"), dict):
        raise TargetQuoteCaptureError("source game id is absent from the verified source bundle")
    receipt = dict(match["source_receipt"])
    if SOURCE_RECEIPT_FIELDS - set(receipt):
        raise TargetQuoteCaptureError("verified source receipt is missing required fields")
    if _text(receipt.get("request_league"), "source request league").casefold() != "seriea":
        raise TargetQuoteCaptureError("verified source receipt must be for Serie A")
    if receipt.get("source_before_quote") is not True:
        raise TargetQuoteCaptureError("verified source receipt does not prove source-before-quote")
    if receipt.get("target_quote_is_pre_match") is not True:
        raise TargetQuoteCaptureError("verified source receipt does not prove pre-kickoff target timing")
    if receipt.get("provider_updated_before_capture") is not True:
        raise TargetQuoteCaptureError("provider update does not precede source capture")
    source_capture = _utc(receipt["captured_at_utc"], "source captured_at_utc")
    provider_updated = _utc(receipt["provider_updated_at_utc"], "provider_updated_at_utc")
    kickoff = _utc(receipt["target_kickoff_utc"], "target_kickoff_utc")
    if provider_updated > source_capture or not source_capture < kickoff:
        raise TargetQuoteCaptureError("verified source timestamps are inconsistent")
    for key in ("target_game_id", "target_home_team_id", "target_away_team_id"):
        _text(receipt[key], f"source_receipt.{key}")
    if receipt["target_home_team_id"] == receipt["target_away_team_id"]:
        raise TargetQuoteCaptureError("source target home and away team IDs must differ")
    return receipt, {str(k): str(v) for k, v in digests.items()}


def _target_fixture_from_source(source_receipt: Mapping[str, Any]) -> dict[str, str]:
    return {
        "game_id": _text(source_receipt.get("target_game_id"), "target_game_id"),
        "home_team_id": _text(source_receipt.get("target_home_team_id"), "target_home_team_id"),
        "away_team_id": _text(source_receipt.get("target_away_team_id"), "target_away_team_id"),
        "kickoff_utc": _utc(source_receipt.get("target_kickoff_utc"), "target_kickoff_utc").isoformat(),
    }


def _header(headers: Mapping[str, Any], name: str) -> str:
    for key, value in headers.items():
        if str(key).casefold() == name.casefold():
            return str(value).strip()
    return ""


def _verify_prepared_request(response: Any, request_body: bytes, api_key: str) -> None:
    prepared = getattr(response, "request", None)
    if prepared is None:
        raise TargetQuoteCaptureError("response lacks the actual prepared HTTP request")
    if (getattr(prepared, "method", None) != "POST"
            or getattr(prepared, "url", None) != API_URL
            or getattr(prepared, "body", None) != request_body):
        raise TargetQuoteCaptureError("prepared HTTP method, URL or body differs from the attested request")
    headers = getattr(prepared, "headers", None)
    if not isinstance(headers, Mapping):
        raise TargetQuoteCaptureError("prepared HTTP request headers are unavailable")
    if _header(headers, "x-api-key") != api_key:
        raise TargetQuoteCaptureError("prepared HTTP request lacks the explicit API key header")
    if _header(headers, "content-type").split(";", 1)[0].casefold() != "application/json":
        raise TargetQuoteCaptureError("prepared HTTP request Content-Type must be application/json")
    if _header(headers, "accept-encoding").casefold() != "identity":
        raise TargetQuoteCaptureError("prepared HTTP request must explicitly request identity encoding")


def _read_exact_json_body(response: Any) -> bytes:
    if getattr(response, "status_code", None) != 200:
        raise TargetQuoteCaptureError("StrikerAPI response must be HTTP 200 without redirects")
    if getattr(response, "history", None):
        raise TargetQuoteCaptureError("StrikerAPI redirects are forbidden")
    response_url = getattr(response, "url", API_URL)
    if response_url and response_url != API_URL:
        raise TargetQuoteCaptureError("response URL differs from the fixed StrikerAPI endpoint")
    headers = getattr(response, "headers", {})
    if not isinstance(headers, Mapping):
        raise TargetQuoteCaptureError("response headers are malformed")
    content_type = _header(headers, "content-type").split(";", 1)[0].strip().casefold()
    if content_type != "application/json":
        raise TargetQuoteCaptureError("StrikerAPI response Content-Type must be application/json")
    encoding = _header(headers, "content-encoding").casefold()
    if encoding not in ("", "identity"):
        raise TargetQuoteCaptureError("compressed responses are rejected for unambiguous body SHA")
    length_text = _header(headers, "content-length")
    expected_length: int | None = None
    if length_text:
        if not length_text.isdigit():
            raise TargetQuoteCaptureError("response Content-Length is invalid")
        expected_length = int(length_text)
        if expected_length <= 0 or expected_length > MAX_RESPONSE_BYTES:
            raise TargetQuoteCaptureError("response Content-Length is empty or oversized")
    reader = getattr(getattr(response, "raw", None), "read", None)
    if not callable(reader):
        raise TargetQuoteCaptureError("response does not expose a raw body reader")
    chunks: list[bytes] = []
    total = 0
    while True:
        try:
            chunk = reader(READ_CHUNK_BYTES, decode_content=False)
        except TypeError:
            chunk = reader(READ_CHUNK_BYTES)
        if not chunk:
            break
        if not isinstance(chunk, (bytes, bytearray)):
            raise TargetQuoteCaptureError("response body reader returned non-bytes")
        chunk = bytes(chunk)
        total += len(chunk)
        if total > MAX_RESPONSE_BYTES:
            raise TargetQuoteCaptureError("response body exceeds the fixed size limit")
        chunks.append(chunk)
    body = b"".join(chunks)
    if not body:
        raise TargetQuoteCaptureError("StrikerAPI response body is empty")
    if expected_length is not None and len(body) != expected_length:
        raise TargetQuoteCaptureError("response Content-Length does not match received body bytes")
    return body


def _write_once(path: Path, payload: bytes) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags, 0o600)
    except OSError as exc:
        raise TargetQuoteCaptureError("refusing to overwrite or follow a private capture file") from exc
    try:
        view = memoryview(payload)
        while view:
            written = os.write(fd, view)
            if written <= 0:
                raise TargetQuoteCaptureError("short write while persisting private quote capture")
            view = view[written:]
        os.fsync(fd)
        os.fchmod(fd, 0o400)
    finally:
        os.close(fd)


def _decorate_receipt(receipt: Mapping[str, Any], elapsed_ns: int) -> dict[str, Any]:
    result = dict(receipt)
    result.pop("quote_receipt_sha256", None)
    result["network_exchange_timestamp_attestation"] = "LOCAL_HTTP_CLIENT_CLOCK_UNVERIFIED"
    result["local_monotonic_elapsed_ns"] = elapsed_ns
    result["clock_source"] = "local_system_utc"
    result["clock_offset_verified"] = False
    result["quote_receipt_eligible_for_evaluation"] = False
    result["quote_receipt_sha256"] = _sha256(_canonical_json(result))
    return result


def verify_private_target_quote_bundle(bundle_path: str | Path) -> dict[str, str]:
    """Re-hash the private quote bundle and re-run validation against its source bundle."""
    bundle = _assert_outside_workspace(Path(bundle_path))
    if not bundle.is_dir():
        raise TargetQuoteCaptureError("private quote bundle must be a directory")
    manifest_bytes = _read_regular_file(bundle / "manifest.json", max_bytes=MAX_MANIFEST_BYTES)
    request_body = _read_regular_file(bundle / "request.json", max_bytes=MAX_REQUEST_BYTES)
    response_body = _read_regular_file(bundle / "response.bin", max_bytes=MAX_RESPONSE_BYTES)
    validated_bytes = _read_regular_file(bundle / "validated.json", max_bytes=MAX_VALIDATED_BYTES)
    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise TargetQuoteCaptureError("private quote manifest is not valid UTF-8 JSON") from exc
    if not isinstance(manifest, dict) or manifest.get("schema_version") != SCHEMA_VERSION:
        raise TargetQuoteCaptureError("unsupported private target quote manifest")
    request_sha = _sha256(request_body)
    response_sha = _sha256(response_body)
    validated_sha = _sha256(validated_bytes)
    if (request_sha != manifest.get("request_body_sha256")
            or response_sha != manifest.get("response_body_sha256")
            or validated_sha != manifest.get("validated_projection_sha256")):
        raise TargetQuoteCaptureError("private target quote bundle SHA-256 mismatch")
    manifest_without_hash = dict(manifest)
    recorded_manifest_sha = manifest_without_hash.pop("manifest_payload_sha256", None)
    if _canonical_json(manifest) != manifest_bytes:
        raise TargetQuoteCaptureError("private target quote manifest is not canonical JSON")
    if _sha256(_canonical_json(manifest_without_hash)) != recorded_manifest_sha:
        raise TargetQuoteCaptureError("private target quote manifest SHA-256 mismatch")

    source_bundle_path = _assert_outside_workspace(Path(manifest.get("source_bundle_path", "")))
    if source_bundle_path == bundle or source_bundle_path in bundle.parents:
        raise TargetQuoteCaptureError("quote bundle must not be inside the verified source bundle")
    source_receipt, source_digests = _load_verified_source_receipt(
        source_bundle_path,
        manifest.get("source_game_id", ""),
    )
    if _canonical_json(source_receipt) != _canonical_json(manifest.get("source_receipt")):
        raise TargetQuoteCaptureError("source receipt differs from the verified source bundle")
    if source_digests != manifest.get("source_bundle_digests"):
        raise TargetQuoteCaptureError("source bundle digests changed since quote capture")
    try:
        base_receipt = validate_strikerapi_target_quote_receipt(
            request_body,
            response_body,
            expected_request_sha256=request_sha,
            expected_response_sha256=response_sha,
            source_receipt=source_receipt,
            target_fixture=_target_fixture_from_source(source_receipt),
            request_method=manifest.get("request_method"),
            request_path=manifest.get("request_path"),
            request_started_at_utc=manifest.get("request_started_at_utc"),
            response_received_at_utc=manifest.get("response_received_at_utc"),
        )
    except Exception as exc:
        raise TargetQuoteCaptureError(str(exc)) from exc
    monotonic_start = manifest.get("request_started_monotonic_ns")
    monotonic_end = manifest.get("response_received_monotonic_ns")
    if (type(monotonic_start) is not int or type(monotonic_end) is not int
            or monotonic_start <= 0 or monotonic_end < monotonic_start):
        raise TargetQuoteCaptureError("local monotonic exchange timestamps are invalid")
    expected_receipt = _decorate_receipt(base_receipt, monotonic_end - monotonic_start)
    if _canonical_json(expected_receipt) != validated_bytes:
        raise TargetQuoteCaptureError("stored quote projection differs from fresh offline validation")
    return {
        "manifest_sha256": _sha256(manifest_bytes),
        "request_body_sha256": request_sha,
        "response_body_sha256": response_sha,
        "validated_projection_sha256": validated_sha,
        "source_manifest_sha256": source_digests["manifest_sha256"],
    }


def capture_strikerapi_target_quote(
    source_bundle_path: str | Path,
    source_game_id: str | int,
    *,
    api_key: str,
    private_dir: str | Path,
    session: Any,
    clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    monotonic_ns: Callable[[], int] = time.monotonic_ns,
) -> dict[str, Any]:
    """Verify source first, then make one explicit target quote request and save it privately.

    The caller must explicitly supply the API key and HTTP session. The source
    bundle is re-verified before any network call. No workflow or cron invokes
    this function.
    """
    try:
        require_strikerapi_quote_capture_authorized(f"POST {API_PATH}")
    except StrikerApiRightsGateError as exc:
        raise TargetQuoteCaptureError(f"StrikerAPI quote rights gate denied request: {exc}") from exc
    if (not isinstance(api_key, str) or not api_key.strip()
            or "\r" in api_key or "\n" in api_key):
        raise TargetQuoteCaptureError("an explicit non-empty StrikerAPI API key is required")
    if not callable(getattr(session, "post", None)):
        raise TargetQuoteCaptureError("an explicit HTTP session with post() is required")
    source_bundle_resolved, private_dir_resolved = _reject_quote_directory_inside_source(
        private_dir, source_bundle_path,
    )
    private_root = _safe_private_directory(private_dir_resolved)
    source_receipt, source_digests = _load_verified_source_receipt(source_bundle_resolved, source_game_id)
    target_fixture = _target_fixture_from_source(source_receipt)
    source_capture = _utc(source_receipt["captured_at_utc"], "source captured_at_utc")
    kickoff = _utc(target_fixture["kickoff_utc"], "target kickoff")

    preflight_time = _clock_now(clock)
    if not source_capture < preflight_time < kickoff:
        raise TargetQuoteCaptureError("verified source must precede the quote request and target kickoff")
    request_body = _canonical_json({"game_id": target_fixture["game_id"], "league": "seriea"})
    if len(request_body) > MAX_REQUEST_BYTES:
        raise TargetQuoteCaptureError("quote request body exceeds the fixed size limit")
    request_sha = _sha256(request_body)
    stamp = preflight_time.strftime("%Y%m%dT%H%M%S%fZ")
    bundle = private_root / f"strikerapi-target-quote-{stamp}-{request_sha[:12]}"
    try:
        bundle.mkdir(mode=0o700)
    except FileExistsError as exc:
        raise TargetQuoteCaptureError("a quote capture bundle already exists for this request timestamp") from exc
    except OSError as exc:
        raise TargetQuoteCaptureError("cannot reserve a private quote bundle") from exc

    response = None
    try:
        request_started = _clock_now(clock)
        if not source_capture < request_started < kickoff:
            raise TargetQuoteCaptureError("source, request and kickoff timestamps are not strictly ordered")
        monotonic_start = monotonic_ns()
        if type(monotonic_start) is not int or monotonic_start <= 0:
            raise TargetQuoteCaptureError("monotonic request timestamp is invalid")
        response = session.post(
            API_URL,
            data=request_body,
            headers={
                "x-api-key": api_key,
                "content-type": "application/json",
                "accept": "application/json",
                "accept-encoding": "identity",
            },
            timeout=REQUEST_TIMEOUT,
            allow_redirects=False,
            stream=True,
        )
        _verify_prepared_request(response, request_body, api_key)
        response_body = _read_exact_json_body(response)
        response_received = _clock_now(clock)
        monotonic_end = monotonic_ns()
        if type(monotonic_end) is not int or monotonic_end < monotonic_start:
            raise TargetQuoteCaptureError("monotonic response timestamp is invalid")
        try:
            base_receipt = validate_strikerapi_target_quote_receipt(
                request_body,
                response_body,
                expected_request_sha256=request_sha,
                expected_response_sha256=_sha256(response_body),
                source_receipt=source_receipt,
                target_fixture=target_fixture,
                request_method="POST",
                request_path=QUOTE_API_PATH,
                request_started_at_utc=request_started,
                response_received_at_utc=response_received,
            )
        except Exception as exc:
            raise TargetQuoteCaptureError(str(exc)) from exc
        validated = _decorate_receipt(base_receipt, monotonic_end - monotonic_start)
        validated_bytes = _canonical_json(validated)
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "provider": "StrikerAPI",
            "endpoint": API_URL,
            "request_method": "POST",
            "request_path": API_PATH,
            "request_started_at_utc": request_started.isoformat(),
            "response_received_at_utc": response_received.isoformat(),
            "request_started_monotonic_ns": monotonic_start,
            "response_received_monotonic_ns": monotonic_end,
            "request_body_sha256": request_sha,
            "response_body_sha256": _sha256(response_body),
            "validated_projection_sha256": _sha256(validated_bytes),
            "source_bundle_path": str(Path(source_bundle_path).expanduser().resolve()),
            "source_game_id": _text(source_game_id, "source_game_id"),
            "source_receipt": source_receipt,
            "source_bundle_digests": source_digests,
            "files": {
                "request": "request.json",
                "response": "response.bin",
                "validated_projection": "validated.json",
            },
            "privacy": {
                "visibility": "owner-only-local-directory",
                "raw_response_retained": True,
                "raw_response_uploaded": False,
                "api_key_persisted": False,
                "supabase_writes": 0,
                "model_inference": False,
                "target_outcomes_used": False,
            },
            "evaluation": {
                "eligible": False,
                "reason": "local clock offset and independent target schedule are not attested",
            },
        }
        manifest["manifest_payload_sha256"] = _sha256(_canonical_json(manifest))
        manifest_bytes = _canonical_json(manifest)
        _write_once(bundle / "request.json", request_body)
        _write_once(bundle / "response.bin", response_body)
        _write_once(bundle / "validated.json", validated_bytes)
        _write_once(bundle / "manifest.json", manifest_bytes)
        digests = verify_private_target_quote_bundle(bundle)
        os.chmod(bundle, 0o500)
        return {
            **validated,
            "private_capture": {
                "bundle_path": str(bundle),
                "storage": "owner-only-local-write-once",
                **digests,
            },
        }
    except Exception:
        try:
            os.chmod(bundle, 0o700)
            shutil.rmtree(bundle)
        except OSError:
            pass
        raise
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            try:
                close()
            except Exception:
                pass
