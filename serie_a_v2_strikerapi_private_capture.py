"""Manual-only private local capture for the frozen V2 StrikerAPI source candidate.

No network call is made unless the caller explicitly supplies a session and API key.
The exact request/response bodies are retained only in an owner-only directory outside
the repository/workspace. Nothing is uploaded, committed, sent to Supabase, or logged.
The validator remains authoritative for the frozen feature-compatibility HOLD.
"""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
from datetime import datetime, timezone
from typing import Any, Callable, Mapping

from serie_a_v2_strikerapi_prequote_validator import (
    validate_strikerapi_prequote_batch_exchange,
)
from serie_a_v2_strikerapi_rate_limit import (
    DEFAULT_STRIKERAPI_RATE_LIMITER,
    StrikerApiRateLimiter,
)
from serie_a_v2_strikerapi_rights_gate import (
    StrikerApiRightsGateError,
    require_strikerapi_source_capture_authorized,
)

API_URL = "https://mcp.strikerapi.com/v1/get_game"
API_PATH = "/v1/get_game"
SCHEMA_VERSION = "SERIE_A_V2_STRIKERAPI_PRIVATE_CAPTURE_V1"
MAX_REQUEST_BYTES = 8_192
MAX_RESPONSE_BYTES = 4_000_000
MAX_MANIFEST_BYTES = 128 * 1024
MAX_VALIDATED_PROJECTION_BYTES = 4_000_000
READ_CHUNK_BYTES = 64 * 1024
REQUEST_TIMEOUT = (5, 30)
EXPECTED_MANIFEST_FILES = {
    "request": "request.json",
    "response": "response.bin",
    "validated_projection": "validated.json",
}
EXPECTED_BUNDLE_FILES = {
    **EXPECTED_MANIFEST_FILES,
    "manifest": "manifest.json",
}


class PrivateCaptureError(ValueError):
    """Raised when a capture cannot be safely and privately attested."""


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
        raise PrivateCaptureError("capture metadata is not canonical JSON") from exc


def _sha256(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def _utc(value: Any, label: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise PrivateCaptureError(f"{label} must be a timezone-aware datetime")
    return value.astimezone(timezone.utc)


def _clock_now(clock: Callable[[], datetime]) -> datetime:
    return _utc(clock(), "capture clock")


def _safe_private_directory(path: str | Path) -> Path:
    raw = Path(path).expanduser()
    if raw.is_symlink():
        raise PrivateCaptureError("private capture directory must not be a symlink")
    resolved = raw.resolve()
    repo_root = Path(__file__).resolve().parent
    if resolved == repo_root or repo_root in resolved.parents:
        raise PrivateCaptureError("raw provider captures must be stored outside the repository")
    workspace = os.environ.get("GITHUB_WORKSPACE")
    if workspace:
        workspace_path = Path(workspace).resolve()
        if resolved == workspace_path or workspace_path in resolved.parents:
            raise PrivateCaptureError("raw provider captures must be stored outside GITHUB_WORKSPACE")
    try:
        resolved.mkdir(parents=True, exist_ok=True, mode=0o700)
    except OSError as exc:
        raise PrivateCaptureError("cannot create private capture directory") from exc
    if resolved.is_symlink() or not resolved.is_dir():
        raise PrivateCaptureError("private capture path must be a real directory")
    try:
        mode = stat.S_IMODE(resolved.stat().st_mode)
    except OSError as exc:
        raise PrivateCaptureError("cannot inspect private capture directory permissions") from exc
    if mode & 0o077:
        raise PrivateCaptureError("private capture directory is accessible to group or other users")
    return resolved

def _normalize_game_ids(game_ids: Any) -> list[str]:
    if isinstance(game_ids, (str, bytes)) or not isinstance(game_ids, (list, tuple)):
        raise PrivateCaptureError("game_ids must be a list or tuple of 1 to 10 ids")
    if not 1 <= len(game_ids) <= 10:
        raise PrivateCaptureError("get_game capture must contain 1 to 10 game ids")
    normalized: list[str] = []
    for value in game_ids:
        if isinstance(value, bool) or not isinstance(value, (str, int)):
            raise PrivateCaptureError("game_ids must contain non-empty string or integer ids")
        item = str(value).strip()
        if not item:
            raise PrivateCaptureError("game_ids must contain non-empty ids")
        normalized.append(item)
    if len(set(normalized)) != len(normalized):
        raise PrivateCaptureError("game_ids contains duplicates")
    return normalized


def _normalize_expected_games(
    expected_games: Mapping[str, Mapping[str, Any]],
    game_ids: list[str],
) -> dict[str, dict[str, Any]]:
    if not isinstance(expected_games, Mapping):
        raise PrivateCaptureError("expected_games must be a mapping")
    normalized: dict[str, dict[str, Any]] = {}
    for raw_id, raw_metadata in expected_games.items():
        game_id = str(raw_id).strip()
        if not game_id or game_id in normalized or not isinstance(raw_metadata, Mapping):
            raise PrivateCaptureError("expected_games contains an invalid identity or metadata row")
        metadata = dict(raw_metadata)
        for key in ("quote_time_utc", "target_kickoff_utc"):
            value = metadata.get(key)
            if isinstance(value, datetime):
                metadata[key] = _utc(value, key).isoformat()
        normalized[game_id] = metadata
    if set(normalized) != set(game_ids):
        raise PrivateCaptureError("expected_games ids must exactly match game_ids")
    return normalized


def _parse_expected_utc(value: Any, label: str) -> datetime:
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, str) and value.strip():
        raw = value.strip()
        if raw.endswith("Z"):
            raw = raw[:-1] + "+00:00"
        try:
            parsed = datetime.fromisoformat(raw)
        except ValueError as exc:
            raise PrivateCaptureError(f"{label} must be ISO-8601") from exc
    else:
        raise PrivateCaptureError(f"{label} must be an aware ISO-8601 timestamp")
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise PrivateCaptureError(f"{label} must include an explicit timezone")
    return parsed.astimezone(timezone.utc)


def _validate_prequote_capture_window(
    expected_games: Mapping[str, Mapping[str, Any]],
    request_started_at_utc: datetime,
) -> None:
    for game_id, metadata in expected_games.items():
        quote_time = _parse_expected_utc(
            metadata.get("quote_time_utc"), f"{game_id} quote_time_utc"
        )
        kickoff = _parse_expected_utc(
            metadata.get("target_kickoff_utc"), f"{game_id} target_kickoff_utc"
        )
        if not quote_time < kickoff:
            raise PrivateCaptureError("every target quote time must strictly precede kickoff")
        if not request_started_at_utc < quote_time:
            raise PrivateCaptureError(
                "source capture request must start strictly earlier than the quote time for every target"
            )
        if not request_started_at_utc < kickoff:
            raise PrivateCaptureError(
                "source capture request must start strictly before every target kickoff"
            )


def _header(headers: Mapping[str, Any], name: str) -> str:
    for key, value in headers.items():
        if str(key).casefold() == name.casefold():
            return str(value).strip()
    return ""


def _verify_prepared_request(response: Any, request_body: bytes, api_key: str) -> None:
    prepared = getattr(response, "request", None)
    if prepared is None:
        raise PrivateCaptureError("response lacks the actual prepared HTTP request")
    method = getattr(prepared, "method", None)
    url = getattr(prepared, "url", None)
    body = getattr(prepared, "body", None)
    headers = getattr(prepared, "headers", None)
    if method != "POST" or url != API_URL or body != request_body:
        raise PrivateCaptureError("prepared HTTP method, URL or body differs from the attested request")
    if not isinstance(headers, Mapping):
        raise PrivateCaptureError("prepared HTTP request headers are unavailable")
    if _header(headers, "x-api-key") != api_key:
        raise PrivateCaptureError("prepared HTTP request does not contain the explicit API key header")
    if _header(headers, "content-type").split(";", 1)[0].casefold() != "application/json":
        raise PrivateCaptureError("prepared HTTP request Content-Type is not application/json")
    if _header(headers, "accept-encoding").casefold() != "identity":
        raise PrivateCaptureError("prepared HTTP request must explicitly request identity encoding")


def _read_exact_json_body(response: Any, *, max_bytes: int) -> bytes:
    status = getattr(response, "status_code", None)
    if status != 200 or 300 <= int(status or 0) < 400:
        raise PrivateCaptureError("StrikerAPI response must be HTTP 200 without redirects")
    if getattr(response, "history", None):
        raise PrivateCaptureError("StrikerAPI redirects are forbidden")
    response_url = getattr(response, "url", API_URL)
    if response_url and response_url != API_URL:
        raise PrivateCaptureError("response URL differs from the fixed StrikerAPI endpoint")
    headers = getattr(response, "headers", {})
    if not isinstance(headers, Mapping):
        raise PrivateCaptureError("response headers are malformed")
    content_type = _header(headers, "content-type").split(";", 1)[0].strip().casefold()
    if content_type != "application/json":
        raise PrivateCaptureError("StrikerAPI response Content-Type must be application/json")
    content_encoding = _header(headers, "content-encoding").casefold()
    if content_encoding not in ("", "identity"):
        raise PrivateCaptureError("compressed responses are rejected so the saved body SHA is unambiguous")
    length_text = _header(headers, "content-length")
    expected_length: int | None = None
    if length_text:
        if not length_text.isdigit():
            raise PrivateCaptureError("response Content-Length is invalid")
        expected_length = int(length_text)
        if expected_length <= 0 or expected_length > max_bytes:
            raise PrivateCaptureError("response Content-Length is empty or exceeds the size limit")

    raw = getattr(response, "raw", None)
    reader = getattr(raw, "read", None)
    if not callable(reader):
        raise PrivateCaptureError("response does not expose a raw body reader")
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
            raise PrivateCaptureError("response body reader returned non-bytes")
        chunk = bytes(chunk)
        total += len(chunk)
        if total > max_bytes:
            raise PrivateCaptureError("response body exceeds the fixed size limit")
        chunks.append(chunk)
    body = b"".join(chunks)
    if not body:
        raise PrivateCaptureError("StrikerAPI response body is empty")
    if expected_length is not None and len(body) != expected_length:
        raise PrivateCaptureError("response Content-Length does not match received body bytes")
    return body


def _write_once(path: Path, payload: bytes) -> None:
    flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL
    flags |= getattr(os, "O_NOFOLLOW", 0)
    try:
        fd = os.open(path, flags, 0o600)
    except OSError as exc:
        raise PrivateCaptureError(f"refusing to overwrite or follow a capture file: {path.name}") from exc
    try:
        view = memoryview(payload)
        while view:
            written = os.write(fd, view)
            if written <= 0:
                raise PrivateCaptureError("short write while persisting private capture")
            view = view[written:]
        os.fsync(fd)
        try:
            os.fchmod(fd, 0o400)
        except (AttributeError, OSError):
            os.chmod(path, 0o400)
    finally:
        os.close(fd)


def _expected_games_from_manifest(value: Any) -> dict[str, dict[str, Any]]:
    if not isinstance(value, dict) or not value:
        raise PrivateCaptureError("manifest expected_games is missing")
    return value


def _read_private_bundle_file(bundle: Path, filename: str, max_bytes: int) -> bytes:
    """Read one bounded, owner-only regular file without following symlinks."""
    if filename not in EXPECTED_BUNDLE_FILES.values():
        raise PrivateCaptureError("unexpected private capture bundle member")
    path = bundle / filename
    try:
        path_info = path.lstat()
    except OSError as exc:
        raise PrivateCaptureError("private capture bundle member is missing or unreadable") from exc
    if not stat.S_ISREG(path_info.st_mode):
        raise PrivateCaptureError("private capture bundle members must be regular non-symlink files")
    if stat.S_IMODE(path_info.st_mode) & 0o077:
        raise PrivateCaptureError("private capture bundle member is accessible to group or other users")

    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    try:
        fd = os.open(path, flags)
    except OSError as exc:
        raise PrivateCaptureError("private capture bundle member cannot be opened safely") from exc
    try:
        before = os.fstat(fd)
        if not stat.S_ISREG(before.st_mode):
            raise PrivateCaptureError("private capture bundle members must be regular non-symlink files")
        if (before.st_dev, before.st_ino) != (path_info.st_dev, path_info.st_ino):
            raise PrivateCaptureError("private capture bundle member changed during safe open")
        if stat.S_IMODE(before.st_mode) & 0o077:
            raise PrivateCaptureError("private capture bundle member is accessible to group or other users")
        if before.st_size > max_bytes:
            raise PrivateCaptureError("private capture bundle member exceeds its fixed size limit")

        chunks: list[bytes] = []
        total = 0
        while True:
            chunk = os.read(fd, min(READ_CHUNK_BYTES, max_bytes - total + 1))
            if not chunk:
                break
            total += len(chunk)
            if total > max_bytes:
                raise PrivateCaptureError("private capture bundle member exceeds its fixed size limit")
            chunks.append(chunk)

        after = os.fstat(fd)
        before_identity = (
            before.st_dev, before.st_ino, before.st_size,
            getattr(before, "st_mtime_ns", None), getattr(before, "st_ctime_ns", None),
        )
        after_identity = (
            after.st_dev, after.st_ino, after.st_size,
            getattr(after, "st_mtime_ns", None), getattr(after, "st_ctime_ns", None),
        )
        if before_identity != after_identity or total != after.st_size:
            raise PrivateCaptureError("private capture bundle member changed while being read")
        return b"".join(chunks)
    except OSError as exc:
        raise PrivateCaptureError("private capture bundle member could not be read safely") from exc
    finally:
        os.close(fd)


def verify_private_capture_bundle(bundle_path: str | Path) -> dict[str, str]:
    """Boundedly re-hash and re-run validation against a private local bundle."""
    bundle = Path(bundle_path).expanduser()
    if bundle.is_symlink() or not bundle.is_dir():
        raise PrivateCaptureError("capture bundle must be a real directory")
    bundle = bundle.resolve()
    repo_root = Path(__file__).resolve().parent
    if bundle == repo_root or repo_root in bundle.parents:
        raise PrivateCaptureError("capture bundle must remain outside the repository")
    workspace = os.environ.get("GITHUB_WORKSPACE")
    if workspace:
        workspace_path = Path(workspace).resolve()
        if bundle == workspace_path or workspace_path in bundle.parents:
            raise PrivateCaptureError("capture bundle must remain outside GITHUB_WORKSPACE")

    try:
        bundle_mode = stat.S_IMODE(bundle.stat().st_mode)
        if bundle_mode & 0o077:
            raise PrivateCaptureError("private capture bundle directory is accessible to group or other users")
        member_names = {entry.name for entry in bundle.iterdir()}
    except OSError as exc:
        raise PrivateCaptureError("private capture bundle is incomplete or unreadable") from exc
    if member_names != set(EXPECTED_BUNDLE_FILES.values()):
        raise PrivateCaptureError("private capture bundle file inventory is incomplete or unexpected")

    manifest_bytes = _read_private_bundle_file(bundle, "manifest.json", MAX_MANIFEST_BYTES)
    request_body = _read_private_bundle_file(bundle, "request.json", MAX_REQUEST_BYTES)
    response_body = _read_private_bundle_file(bundle, "response.bin", MAX_RESPONSE_BYTES)
    validated_bytes = _read_private_bundle_file(
        bundle, "validated.json", MAX_VALIDATED_PROJECTION_BYTES
    )
    try:
        manifest = json.loads(manifest_bytes.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise PrivateCaptureError("private capture bundle manifest is invalid") from exc
    if not isinstance(manifest, dict) or manifest.get("schema_version") != SCHEMA_VERSION:
        raise PrivateCaptureError("unsupported private capture manifest")
    if manifest.get("files") != EXPECTED_MANIFEST_FILES:
        raise PrivateCaptureError("private capture manifest file inventory is not exact")
    request_sha = _sha256(request_body)
    response_sha = _sha256(response_body)
    validated_sha = _sha256(validated_bytes)
    if request_sha != manifest.get("request_body_sha256"):
        raise PrivateCaptureError("private request body SHA-256 mismatch")
    if response_sha != manifest.get("response_body_sha256"):
        raise PrivateCaptureError("private response body SHA-256 mismatch")
    if validated_sha != manifest.get("validated_projection_sha256"):
        raise PrivateCaptureError("validated projection SHA-256 mismatch")
    manifest_without_hash = dict(manifest)
    recorded_manifest_sha = manifest_without_hash.pop("manifest_payload_sha256", None)
    if _canonical_json(manifest) != manifest_bytes:
        raise PrivateCaptureError("private manifest SHA-256 mismatch")
    if _sha256(_canonical_json(manifest_without_hash)) != recorded_manifest_sha:
        raise PrivateCaptureError("private manifest SHA-256 mismatch")

    expected_games = _expected_games_from_manifest(manifest.get("expected_games"))
    result = validate_strikerapi_prequote_batch_exchange(
        request_body,
        response_body,
        expected_request_sha256=request_sha,
        expected_response_sha256=response_sha,
        request_method=manifest.get("request_method"),
        request_path=manifest.get("request_path"),
        request_started_at_utc=manifest.get("request_started_at_utc"),
        response_received_at_utc=manifest.get("response_received_at_utc"),
        expected_games=expected_games,
    )
    if _canonical_json(result) != validated_bytes:
        raise PrivateCaptureError("stored validated projection differs from fresh offline validation")
    return {
        "manifest_sha256": _sha256(manifest_bytes),
        "request_body_sha256": request_sha,
        "response_body_sha256": response_sha,
        "validated_projection_sha256": validated_sha,
    }


def capture_strikerapi_prequote_batch(
    game_ids: list[str | int] | tuple[str | int, ...],
    *,
    expected_games: Mapping[str, Mapping[str, Any]],
    api_key: str,
    private_dir: str | Path,
    session: Any,
    clock: Callable[[], datetime] = lambda: datetime.now(timezone.utc),
    rate_limiter: StrikerApiRateLimiter = DEFAULT_STRIKERAPI_RATE_LIMITER,
) -> dict[str, Any]:
    """Make one explicit POST, validate it, and save a write-once private bundle.

    This function is deliberately not called by any workflow. Callers must
    explicitly supply an API key, HTTP session, quote/kickoff metadata and a
    private directory outside the repository and GitHub workspace.
    """
    try:
        require_strikerapi_source_capture_authorized(f"POST {API_PATH}")
    except StrikerApiRightsGateError as exc:
        raise PrivateCaptureError(f"StrikerAPI source rights gate denied request: {exc}") from exc
    if (not isinstance(api_key, str) or not api_key.strip()
            or "\r" in api_key or "\n" in api_key):
        raise PrivateCaptureError("an explicit non-empty StrikerAPI API key is required")
    if not callable(getattr(session, "post", None)):
        raise PrivateCaptureError("an explicit HTTP session with post() is required")
    if not callable(getattr(rate_limiter, "wait", None)):
        raise PrivateCaptureError("an explicit StrikerAPI request rate limiter is required")
    ids = _normalize_game_ids(game_ids)
    expected = _normalize_expected_games(expected_games, ids)
    request_body = _canonical_json({"game_ids": ids, "league": "seriea"})
    if len(request_body) > MAX_REQUEST_BYTES:
        raise PrivateCaptureError("request body exceeds the fixed size limit")
    request_sha = _sha256(request_body)
    bundle_reserved_at = _clock_now(clock)
    _validate_prequote_capture_window(expected, bundle_reserved_at)
    private_root = _safe_private_directory(private_dir)
    stamp = bundle_reserved_at.strftime("%Y%m%dT%H%M%S%fZ")
    bundle = private_root / f"strikerapi-get-game-{stamp}-{request_sha[:12]}"
    try:
        bundle.mkdir(mode=0o700)
    except FileExistsError as exc:
        raise PrivateCaptureError("a capture bundle already exists for this request timestamp") from exc
    except OSError as exc:
        raise PrivateCaptureError("cannot reserve a private capture bundle") from exc

    response = None
    try:
        try:
            rate_limiter.wait()
        except Exception as exc:
            raise PrivateCaptureError("StrikerAPI request pacing failed before source capture") from exc
        request_started = _clock_now(clock)
        _validate_prequote_capture_window(expected, request_started)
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
        response_body = _read_exact_json_body(response, max_bytes=MAX_RESPONSE_BYTES)
        response_received = _clock_now(clock)
        response_sha = _sha256(response_body)
        validated = validate_strikerapi_prequote_batch_exchange(
            request_body,
            response_body,
            expected_request_sha256=request_sha,
            expected_response_sha256=response_sha,
            request_method="POST",
            request_path=API_PATH,
            request_started_at_utc=request_started,
            response_received_at_utc=response_received,
            expected_games=expected,
        )
        validated_bytes = _canonical_json(validated)
        manifest = {
            "schema_version": SCHEMA_VERSION,
            "provider": "StrikerAPI",
            "endpoint": API_URL,
            "request_method": "POST",
            "request_path": API_PATH,
            "request_started_at_utc": request_started.isoformat(),
            "response_received_at_utc": response_received.isoformat(),
            "request_body_sha256": request_sha,
            "response_body_sha256": response_sha,
            "validated_projection_sha256": _sha256(validated_bytes),
            "expected_games": expected,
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
                "odds_used_for_features": False,
            },
        }
        manifest_without_hash = _canonical_json(manifest)
        manifest["manifest_payload_sha256"] = _sha256(manifest_without_hash)
        manifest_bytes = _canonical_json(manifest)

        _write_once(bundle / "request.json", request_body)
        _write_once(bundle / "response.bin", response_body)
        _write_once(bundle / "validated.json", validated_bytes)
        _write_once(bundle / "manifest.json", manifest_bytes)
        digests = verify_private_capture_bundle(bundle)
        try:
            os.chmod(bundle, 0o500)
        except OSError as exc:
            raise PrivateCaptureError("cannot make completed capture bundle read-only") from exc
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
