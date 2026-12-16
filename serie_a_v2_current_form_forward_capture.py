"""Forward-only V2 current-form shadow capture from authenticated source artifacts.

Only saved odds snapshots are read. Source archives and their successful main
workflow runs must both predate each quote. Current-season results are used
strictly as lagged features; target outcomes are never read or scored here.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timedelta, timezone
from io import BytesIO
import hashlib
import json
import os
from pathlib import Path
import re
from typing import Any, Mapping
from urllib.parse import urlsplit
import zipfile

import pandas as pd
import requests

from serie_a_v2_artifact_catalog import validate_artifact_catalog_page

import market_anchor_v2_direct_access as direct_access

from serie_a_v2_forward_capture import (
    _ORIGINAL_FORWARD_INTERNAL_AUTHORITY as _SAVED_QUOTE_READER_AUTHORITY,
    require_v2_forward_access,
)

from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG
from serie_a_v2_asof_feature_manifest import build_manifest
from serie_a_v2_current_form_source_capture import (
    CURRENT_CODE, CURRENT_FILENAME, CURRENT_SEASON, CURRENT_URL,
    MANIFEST_FILENAME, MIN_COMPLETED_FEATURE_SOURCE_EVENTS,
    FIRST_OUTCOME_READ_GATE, PREREGISTERED_PROTOCOL_BLOB_SHA1,
    REQUIRED_COLUMNS, completed_primary_event_identities,
    current_season_event_identities, event_identity_set_sha256,
    read_completed_primary_event_metadata, validate_current_season_csv,
    validate_preregistered_gate_attestation,
    _read_bounded_response_body,
)
from serie_a_v2_frozen_shadow_preview import (
    FROZEN_SHA, fetch_saved_upcoming_serie_a_quotes, parse_utc, shadow_preview, _guard_outcome_free,
)
from serie_a_v2_live_diagnostic_report import PUBLIC_BASE, _source_codes
from serie_a_v2_prequote_source_archive_gate import MAX_ZIP_BYTES

REPOSITORY = "MaksimBlud/football-ai"
GITHUB_API = f"https://api.github.com/repos/{REPOSITORY}"
ARTIFACT_NAME = "serie-a-v2-current-form-source-capture"
SOURCE_WORKFLOW_PATH = ".github/workflows/serie-a-v2-current-form-source-capture.yml"
SOURCE_CAPTURE_SCRIPT_PATH = "serie_a_v2_current_form_source_capture.py"
SOURCE_CAPTURE_WORKFLOW_NAME = "Serie A V2 Current-Form Source Capture"
SOURCE_CAPTURE_JOB_NAME = "capture-current-form"
EXPECTED_CURRENT_FORM_SOURCE_WORKFLOW_BLOB_SHA1 = "7cb6bc20ad169a375f2cd251c306e1400ac07a8c"
EXPECTED_CURRENT_FORM_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1 = "53ee2d7399df10433a2bf0b2a2a33cc7dbcfcfaa"
SCHEMA_VERSION = "SERIE_A_V2_CURRENT_FORM_FORWARD_CAPTURE_V1"
QUOTE_CAPTURE_WORKFLOW_PATH = ".github/workflows/serie-a-odds-snapshots.yml"
QUOTE_CAPTURE_WORKFLOW_NAME = "Serie A Odds Snapshots"
EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1 = "ead2904052bf416472c763dca200cf77b8bdbe8d"
QUOTE_CAPTURE_JOB_NAME = "snapshot"
require_v2_live_access = require_v2_forward_access
MAX_QUOTE_AGE = timedelta(hours=24)


def _quote_row_sha256(row: dict) -> str:
    if not isinstance(row, dict):
        raise ValueError("saved quote row must be an object before hashing")
    canonical = json.dumps(row, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False)
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def _validated_artifact_download_location(location: Any) -> str:
    if not isinstance(location, str) or not location or len(location) > 4096:
        raise ValueError("GitHub artifact redirect Location is missing or invalid")
    try:
        parsed = urlsplit(location)
        port = parsed.port
    except ValueError as exc:
        raise ValueError("GitHub artifact redirect Location is malformed") from exc
    host = (parsed.hostname or "").lower()
    if (
        parsed.scheme != "https"
        or port not in (None, 443)
        or parsed.username is not None
        or parsed.password is not None
        or parsed.fragment
        or not re.fullmatch(r"productionresultssa\d+\.blob\.core\.windows\.net", host)
        or not parsed.path.startswith("/actions-results/")
        or not parsed.query
        or any(part in {".", ".."} for part in parsed.path.split("/"))
    ):
        raise ValueError("GitHub artifact redirect origin or URL shape is not allowed")
    return location


def discover_quote_capture_runs(*, token: str, get=requests.get) -> list[dict]:
    """Disabled: this would inspect a paid odds-snapshot workflow; never dispatch it."""
    raise RuntimeError(
        "paid Serie A Odds Snapshots workflow discovery is disabled; "
        "use only already-saved Supabase quotes after source preflight"
    )
MAX_SOURCE_AGE = timedelta(hours=24)
MAX_ARCHIVE_BYTES = 16_000_000
MAX_GITHUB_METADATA_BYTES = 1_000_000
MAX_ARCHIVE_CSV_MEMBER_BYTES = 2_000_000
MAX_ARCHIVE_MANIFEST_MEMBER_BYTES = 3_000_000
MAX_ARCHIVE_UNCOMPRESSED_BYTES = 25_000_000
OLD_CUTOFF = pd.Timestamp("2026-07-01")


def _require_current_form_forward_rights() -> dict:
    """Require owner opt-in and canonical repository/main before provider or input access."""
    require_v2_live_access()
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("current-form forward capture must run in the original GitHub repository")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("current-form V2 source/forecast workflow must run from main")
    source_capture = direct_access.require_v2_source_capture_access()
    inference = direct_access.require_v2_inference_access()
    return {"source_capture": source_capture, "inference": inference}


def read_current_gate_identities(client: Any, *, now: datetime) -> set[tuple[str, str, str]]:
    """Read only completed fixture identities before any saved quote is fetched."""
    _require_current_form_forward_rights()
    if not isinstance(now, datetime) or now.tzinfo is None or now.utcoffset() is None:
        raise ValueError("current-form identity gate clock must have a real UTC offset")
    at = now.astimezone(timezone.utc)
    rows = read_completed_primary_event_metadata(client, now=at)
    return completed_primary_event_identities(rows, before_date=at.date())


def _fetch_saved_quotes_after_source_preflight(
    client: Any, *, now: datetime, _authorization: object | None = None
) -> list[dict]:
    """Read saved quotes only for the guarded current-form source-first orchestrator."""
    _require_forward_internal_authority(_authorization)
    return fetch_saved_upcoming_serie_a_quotes(
        client,
        now=now,
        _authorization=_SAVED_QUOTE_READER_AUTHORITY,
    )


_FORWARD_INTERNAL_AUTHORITY = object()


def _require_forward_internal_authority(authorization: object | None) -> None:
    if authorization is not _FORWARD_INTERNAL_AUTHORITY:
        raise PermissionError(
            "unchecked current-form forward helper is internal; use guarded public entrypoint"
        )


def _read_bounded_github_metadata_body(response: Any) -> bytes:
    """Read identity-encoded GitHub JSON with strict streaming and length bounds."""
    headers = getattr(response, "headers", {})
    if headers is None or not hasattr(headers, "get"):
        raise ValueError("GitHub metadata response headers are malformed")

    content_encoding = headers.get("Content-Encoding")
    if content_encoding is not None and str(content_encoding).strip().lower() not in ("", "identity"):
        raise ValueError("GitHub metadata response content encoding is not identity")
    content_type = headers.get("Content-Type")
    if not isinstance(content_type, str) or not content_type.strip():
        raise ValueError("GitHub metadata response Content-Type is missing or malformed")
    media_type = content_type.split(";", 1)[0].strip().lower()
    if media_type != "application/json":
        raise ValueError("GitHub metadata response is not application/json")

    declared_length = headers.get("Content-Length")
    expected_bytes = None
    if declared_length is not None:
        if not isinstance(declared_length, str) or not re.fullmatch(r"[0-9]+", declared_length.strip()):
            raise ValueError("GitHub metadata response has invalid Content-Length")
        expected_bytes = int(declared_length.strip())
        if expected_bytes <= 0:
            raise ValueError("GitHub metadata response is empty")
        if expected_bytes > MAX_GITHUB_METADATA_BYTES:
            raise ValueError("GitHub metadata response exceeds byte limit")

    iterator = getattr(response, "iter_content", None)
    if not callable(iterator):
        raise ValueError("GitHub metadata response does not support bounded streaming")
    body = bytearray()
    for chunk in iterator(chunk_size=64 * 1024):
        if not chunk:
            continue
        if not isinstance(chunk, (bytes, bytearray)):
            raise ValueError("GitHub metadata response yielded a non-byte chunk")
        if len(body) + len(chunk) > MAX_GITHUB_METADATA_BYTES:
            raise ValueError("GitHub metadata response exceeds byte limit")
        body.extend(chunk)
    if not body:
        raise ValueError("GitHub metadata response is empty")
    if expected_bytes is not None and len(body) != expected_bytes:
        raise ValueError("GitHub metadata Content-Length mismatch")
    return bytes(body)


def _github_json_unchecked(
    url: str, *, token: str, get=requests.get, _authorization: object | None = None
) -> dict:
    _require_forward_internal_authority(_authorization)
    if not token:
        raise ValueError("GitHub Actions actions:read token missing")
    if not url.startswith(GITHUB_API + "/"):
        raise ValueError("external GitHub repository URL forbidden")
    response = get(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "Accept-Encoding": "identity",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=30, allow_redirects=False, stream=True)
    try:
        history = getattr(response, "history", None)
        if (
            type(getattr(response, "status_code", None)) is not int
            or response.status_code != 200
            or getattr(response, "url", None) != url
            or not isinstance(history, (list, tuple))
            or len(history) != 0
        ):
            raise ValueError("GitHub metadata API must return exact HTTP 200 without redirects")
        response.raise_for_status()
        raw = _read_bounded_github_metadata_body(response)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as exc:
            raise ValueError("GitHub metadata response is not valid UTF-8 JSON") from exc
        if not isinstance(data, dict):
            raise ValueError("unexpected GitHub API response")
        return data
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            close()



def _github_json(url: str, *, token: str, get=requests.get) -> dict:
    """Guard direct GitHub metadata access before inspecting credentials or making HTTP."""
    _require_current_form_forward_rights()
    return _github_json_unchecked(
        url, token=token, get=get, _authorization=_FORWARD_INTERNAL_AUTHORITY
    )

def _verify_source_component_blob_unchecked(
    path: str,
    expected_sha1: str,
    *,
    head_sha: str,
    token: str,
    get=requests.get,
    blob_cache: dict[tuple[str, str], str] | None = None,
    component: str,
    _authorization: object | None = None,
) -> str:
    """Require exact source bytes after the guarded orchestrator grants access."""
    _require_forward_internal_authority(_authorization)
    if not re.fullmatch(r"[0-9a-f]{40}", head_sha):
        raise ValueError("source run has an invalid commit SHA")
    cache_key = (head_sha, path)
    if blob_cache is not None and cache_key in blob_cache:
        cached = blob_cache[cache_key]
        if cached != expected_sha1:
            raise ValueError(f"{component} blob cache conflicts with frozen source provenance")
        return cached
    metadata = _github_json_unchecked(
        f"{GITHUB_API}/contents/{path}?ref={head_sha}",
        token=token,
        get=get,
        _authorization=_FORWARD_INTERNAL_AUTHORITY,
    )
    if (
        metadata.get("path") != path
        or metadata.get("type") != "file"
        or metadata.get("sha") != expected_sha1
    ):
        raise ValueError(f"{component} blob does not match frozen original V2 source provenance")
    if blob_cache is not None:
        blob_cache[cache_key] = expected_sha1
    return expected_sha1



def _verify_source_component_blob(
    path: str,
    expected_sha1: str,
    *,
    head_sha: str,
    token: str,
    get=requests.get,
    blob_cache: dict[tuple[str, str], str] | None = None,
    component: str,
) -> str:
    """Guard direct source-component/cache access before inspecting caller inputs."""
    _require_current_form_forward_rights()
    return _verify_source_component_blob_unchecked(
        path,
        expected_sha1,
        head_sha=head_sha,
        token=token,
        get=get,
        blob_cache=blob_cache,
        component=component,
        _authorization=_FORWARD_INTERNAL_AUTHORITY,
    )

def discover_archives(*, token: str, get=requests.get) -> list[dict]:
    _require_current_form_forward_rights()
    out, catalog_ids = [], set()
    page_size = 100
    max_pages = 3
    expected_total = None
    for page in range(1, max_pages + 1):
        data = _github_json_unchecked(
            f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}"
            f"&per_page={page_size}&page={page}",
            token=token,
            get=get,
            _authorization=_FORWARD_INTERNAL_AUTHORITY,
        )
        items, total_count, has_more = validate_artifact_catalog_page(
            data,
            page=page,
            page_size=page_size,
            max_pages=max_pages,
            expected_total=expected_total,
            label="current-form source artifact",
        )
        expected_total = total_count
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("malformed current-form source artifact item")
            artifact_id = item.get("id")
            if type(artifact_id) is not int or artifact_id <= 0 or artifact_id in catalog_ids:
                raise ValueError("malformed or duplicate current-form artifact catalog id")
            catalog_ids.add(artifact_id)
            if item.get("name") != ARTIFACT_NAME or item.get("expired") is True:
                continue
            run = item.get("workflow_run")
            if not isinstance(run, dict) or run.get("head_branch") != "main":
                continue
            run_id, head_sha = run.get("id"), run.get("head_sha")
            digest = item.get("digest")
            if (
                type(run_id) is not int
                or run_id <= 0
                or not isinstance(head_sha, str)
                or not re.fullmatch(r"[0-9a-f]{40}", head_sha)
                or not isinstance(digest, str)
                or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest)
            ):
                raise ValueError("malformed current-form source artifact metadata")
            out.append({
                "artifact_id": artifact_id,
                "run_id": run_id,
                "head_sha": head_sha,
                "created_at": parse_utc(item["created_at"]),
                "sha256": digest.removeprefix("sha256:"),
            })
        if not has_more:
            break
        if page == max_pages:
            raise ValueError("current-form source artifact pagination exceeded its safety bound")
    return sorted(out, key=lambda item: (item["created_at"], item["artifact_id"]), reverse=True)


def verify_source_run(
    archive: Mapping[str, Any],
    *,
    quote_time: datetime,
    token: str,
    get=requests.get,
    blob_cache: dict[tuple[str, str], str] | None = None,
) -> dict:
    """Authenticate the exact source-producing job and its true completion boundary."""
    _require_current_form_forward_rights()
    if not isinstance(quote_time, datetime) or quote_time.tzinfo is None or quote_time.utcoffset() is None:
        raise ValueError("source quote time must be timezone-aware")
    run_id = archive.get("run_id")
    head_sha = archive.get("head_sha")
    if type(run_id) is not int or run_id <= 0:
        raise ValueError("source artifact lacks parent workflow run")
    if not isinstance(head_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", head_sha):
        raise ValueError("source artifact has an invalid parent commit SHA")
    run = _github_json_unchecked(
        f"{GITHUB_API}/actions/runs/{run_id}", token=token, get=get,
        _authorization=_FORWARD_INTERNAL_AUTHORITY,
    )
    if (run.get("id") != run_id
            or run.get("path") != SOURCE_WORKFLOW_PATH
            or run.get("name") != SOURCE_CAPTURE_WORKFLOW_NAME
            or run.get("head_branch") != "main"
            or run.get("head_sha") != head_sha
            or run.get("status") != "completed"
            or run.get("conclusion") != "success"
            or run.get("event") not in ("push", "schedule", "workflow_dispatch")):
        raise ValueError("artifact parent is not a successful main current-form source run")
    run_attempt = run.get("run_attempt")
    if type(run_attempt) is not int or run_attempt <= 0:
        raise ValueError("current-form source workflow has an invalid run attempt")
    try:
        run_created = parse_utc(run["created_at"])
        run_started = parse_utc(run["run_started_at"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("current-form source workflow timestamps are missing or invalid") from exc
    if run_created > run_started:
        raise ValueError("current-form source workflow timestamps are not ordered")

    jobs_url = f"{GITHUB_API}/actions/runs/{run_id}/jobs?per_page=100"
    jobs_data = _github_json_unchecked(
        jobs_url, token=token, get=get,
        _authorization=_FORWARD_INTERNAL_AUTHORITY,
    )
    jobs = jobs_data.get("jobs")
    total_count = jobs_data.get("total_count")
    if (not isinstance(jobs, list) or type(total_count) is not int
            or total_count != len(jobs)):
        raise ValueError("current-form source job list is malformed or truncated")
    if len(jobs) != 1 or not isinstance(jobs[0], dict):
        raise ValueError("current-form source workflow must contain exactly one capture job")
    job = jobs[0]
    if (job.get("name") != SOURCE_CAPTURE_JOB_NAME
            or job.get("workflow_name") != SOURCE_CAPTURE_WORKFLOW_NAME
            or job.get("run_id") != run_id
            or job.get("run_attempt") != run_attempt
            or job.get("head_branch") != "main"
            or job.get("head_sha") != head_sha):
        raise ValueError("current-form source job identity mismatch")
    if job.get("status") != "completed" or job.get("conclusion") != "success":
        raise ValueError("current-form source job is not completed successfully")
    job_id = job.get("id")
    if type(job_id) is not int or job_id <= 0:
        raise ValueError("current-form source job has an invalid id")
    try:
        job_created = parse_utc(job["created_at"])
        job_started = parse_utc(job["started_at"])
        job_completed = parse_utc(job["completed_at"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("current-form source job timestamps are missing or invalid") from exc
    if not (run_created <= job_created <= job_started
            and run_started <= job_started < job_completed):
        raise ValueError("current-form source job timestamps are not strictly ordered")
    artifact_created = archive.get("created_at")
    if (not isinstance(artifact_created, datetime)
            or artifact_created.tzinfo is None
            or artifact_created.utcoffset() is None):
        raise ValueError("current-form source artifact creation time must be timezone-aware")
    if not job_started < artifact_created <= job_completed:
        raise ValueError("current-form source artifact was not created inside its verified job")
    if not job_completed < quote_time:
        raise ValueError("current-form source job did not finish strictly before quote")

    workflow_blob_sha1 = _verify_source_component_blob_unchecked(
        SOURCE_WORKFLOW_PATH,
        EXPECTED_CURRENT_FORM_SOURCE_WORKFLOW_BLOB_SHA1,
        head_sha=head_sha,
        token=token,
        get=get,
        blob_cache=blob_cache,
        component="current-form source workflow",
        _authorization=_FORWARD_INTERNAL_AUTHORITY,
    )
    capture_script_blob_sha1 = _verify_source_component_blob_unchecked(
        SOURCE_CAPTURE_SCRIPT_PATH,
        EXPECTED_CURRENT_FORM_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1,
        head_sha=head_sha,
        token=token,
        get=get,
        blob_cache=blob_cache,
        component="current-form source capture script",
        _authorization=_FORWARD_INTERNAL_AUTHORITY,
    )
    return {
        "run_id": run_id,
        "run_head_sha": head_sha,
        "workflow_path": SOURCE_WORKFLOW_PATH,
        "workflow_name": SOURCE_CAPTURE_WORKFLOW_NAME,
        "source_workflow_blob_sha1": workflow_blob_sha1,
        "source_capture_script_path": SOURCE_CAPTURE_SCRIPT_PATH,
        "source_capture_script_blob_sha1": capture_script_blob_sha1,
        "run_attempt": run_attempt,
        "run_created_at_utc": run_created.isoformat(),
        "run_started_at_utc": run_started.isoformat(),
        "source_job_id": job_id,
        "source_job_name": SOURCE_CAPTURE_JOB_NAME,
        "source_job_run_attempt": run_attempt,
        "source_job_head_sha": head_sha,
        "source_job_started_at_utc": job_started.isoformat(),
        "source_job_completed_at_utc": job_completed.isoformat(),
        "source_artifact_created_at_utc": artifact_created.isoformat(),
        "run_completed_at_utc": job_completed.isoformat(),
    }

def require_current_form_forward_main_context() -> None:
    """Reject direct current-form source ZIP access outside the canonical repository main ref."""
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("current-form source archive access must run in the original GitHub repository")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("current-form source archive access must run from refs/heads/main")


def get_archive(artifact_id: int, *, token: str, get=requests.get) -> bytes:
    require_current_form_forward_main_context()
    _require_current_form_forward_rights()
    if type(artifact_id) is not int or artifact_id <= 0:
        raise ValueError("invalid source artifact id")
    if not token:
        raise ValueError("GitHub Actions read token required")
    api_url = f"{GITHUB_API}/actions/artifacts/{artifact_id}/zip"
    api_response = get(
        api_url,
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28",
        },
        timeout=90,
        allow_redirects=False,
        stream=True,
    )
    try:
        api_response.raise_for_status()
        if (
            getattr(api_response, "status_code", None) != 302
            or getattr(api_response, "url", None) != api_url
            or getattr(api_response, "history", ())
        ):
            raise ValueError("GitHub artifact API must return one un-followed HTTP 302")
        location = _validated_artifact_download_location(
            getattr(api_response, "headers", {}).get("Location")
        )
    finally:
        close_api_response = getattr(api_response, "close", None)
        if callable(close_api_response):
            close_api_response()

    download = get(
        location,
        timeout=90,
        allow_redirects=False,
        stream=True,
    )
    try:
        download.raise_for_status()
        if (
            getattr(download, "status_code", None) != 200
            or getattr(download, "url", None) != location
            or getattr(download, "history", ())
        ):
            raise ValueError("GitHub artifact storage must return one un-followed HTTP 200")
        raw = _read_bounded_response_body(
            download, max_bytes=MAX_ARCHIVE_BYTES, label="current-form source archive"
        )
    finally:
        close_download = getattr(download, "close", None)
        if callable(close_download):
            close_download()
    return raw


def _validate_current_form_archive_members(z: zipfile.ZipFile, expected: set[str]) -> None:
    """Reject oversized or unsupported ZIP members before any decompression."""
    infos = z.infolist()
    if len(infos) != len(expected) or {info.filename for info in infos} != expected:
        raise ValueError("current-form archive has unexpected/missing files")
    total_uncompressed = 0
    for info in infos:
        if info.is_dir():
            raise ValueError("current-form archive directory entries are forbidden")
        if (
            type(info.file_size) is not int or info.file_size < 0
            or type(info.compress_size) is not int or info.compress_size < 0
        ):
            raise ValueError("current-form archive member sizes are malformed")
        if info.flag_bits & 0x1:
            raise ValueError("encrypted current-form archive members are forbidden")
        if info.compress_type not in (zipfile.ZIP_STORED, zipfile.ZIP_DEFLATED):
            raise ValueError("unsupported current-form archive compression method")
        member_limit = (
            MAX_ARCHIVE_MANIFEST_MEMBER_BYTES
            if info.filename == MANIFEST_FILENAME
            else MAX_ARCHIVE_CSV_MEMBER_BYTES
        )
        if info.file_size > member_limit:
            raise ValueError("current-form archive member exceeds uncompressed byte limit")
        total_uncompressed += info.file_size
        if total_uncompressed > MAX_ARCHIVE_UNCOMPRESSED_BYTES:
            raise ValueError("current-form archive exceeds aggregate uncompressed byte limit")


def _read_bounded_zip_member(z: zipfile.ZipFile, filename: str, *, max_bytes: int) -> bytes:
    """Read one ZIP member incrementally, enforcing the cap on actual decompressed bytes."""
    if type(max_bytes) is not int or max_bytes <= 0:
        raise ValueError("invalid current-form ZIP member byte limit")
    body = bytearray()
    with z.open(filename, "r") as stream:
        while True:
            remaining = max_bytes - len(body)
            chunk = stream.read(min(64 * 1024, remaining + 1))
            if not chunk:
                break
            if not isinstance(chunk, (bytes, bytearray)):
                raise ValueError("current-form ZIP member yielded a non-byte chunk")
            if len(body) + len(chunk) > max_bytes:
                raise ValueError("current-form archive member exceeds uncompressed byte limit")
            body.extend(chunk)
    return bytes(body)


def verify_and_load_archive(
    raw: bytes, archive: Mapping[str, Any], parent: Mapping[str, Any]
) -> tuple[pd.DataFrame, dict]:
    _require_current_form_forward_rights()
    if not raw or len(raw) > MAX_ARCHIVE_BYTES:
        raise ValueError("current-form source archive is empty or too large")
    digest = hashlib.sha256(raw).hexdigest()
    if digest != archive.get("sha256"):
        raise ValueError("GitHub current-form artifact SHA256 mismatch")
    with zipfile.ZipFile(BytesIO(raw), "r") as z:
        old_names = {f"serie_a_{code}.csv" for code in _source_codes()}
        expected = old_names | {CURRENT_FILENAME, MANIFEST_FILENAME}
        _validate_current_form_archive_members(z, expected)
        manifest = json.loads(_read_bounded_zip_member(
            z, MANIFEST_FILENAME, max_bytes=MAX_ARCHIVE_MANIFEST_MEMBER_BYTES
        ))
        if (manifest.get("schema_version") != "SERIE_A_V2_CURRENT_FORM_SOURCE_CAPTURE_V1"
                or manifest.get("experiment_id") != "MARKET_ANCHOR_1X2_V2_CURRENT_FORM_FORWARD_ONLY"
                or manifest.get("workflow_path") != SOURCE_WORKFLOW_PATH
                or manifest.get("git_sha") != archive.get("head_sha")
                or str(manifest.get("workflow_run_id")) != str(archive.get("run_id"))
                or manifest.get("frozen_candidate_sha256") != FROZEN_SHA
                or manifest.get("current_season_code") != CURRENT_CODE
                or manifest.get("current_season") != CURRENT_SEASON
                or manifest.get("current_season_source_url") != CURRENT_URL
                or manifest.get("historical_season_codes") != list(_source_codes())
                or manifest.get("feature_count") != 19
                or manifest.get("source_file_count") != 11
                or manifest.get("historical_old_season_file_count") != 10):
            raise ValueError("current-form source manifest violates frozen candidate/season contract")
        gate = manifest.get("feature_source_gate")
        if (not isinstance(gate, dict)
                or gate.get("type") != "CURRENT_FORM_FEATURE_INPUT_ONLY"
                or gate.get("primary_league") != "SERIE_A"
                or gate.get("season") != CURRENT_SEASON
                or gate.get("minimum_completed_primary_events") != MIN_COMPLETED_FEATURE_SOURCE_EVENTS
                or not isinstance(gate.get("observed_completed_primary_events"), int)
                or gate["observed_completed_primary_events"] < MIN_COMPLETED_FEATURE_SOURCE_EVENTS
                or gate.get("score_or_result_fields_selected_for_gate") is not False
                or gate.get("passed") is not True):
            raise ValueError("current-form feature input gate is not authenticated/open")
        preregistered_gate = manifest.get("preregistered_outcome_read_gate")
        if not isinstance(preregistered_gate, dict):
            raise ValueError("current-form archive lacks the preregistered outcome-read gate attestation")
        try:
            preregistered_observed = validate_preregistered_gate_attestation(preregistered_gate)
        except (PermissionError, ValueError, TypeError, AttributeError) as exc:
            raise ValueError("current-form archive preregistered outcome-read gate is invalid") from exc
        if (
            preregistered_observed != gate.get("observed_completed_primary_events")
            or gate.get("required_completed_primary_events") != FIRST_OUTCOME_READ_GATE
            or gate.get("uses_exact_preregistered_outcome_read_gate") is not True
            or gate.get("protocol_blob_sha1") != PREREGISTERED_PROTOCOL_BLOB_SHA1
            or parse_utc(preregistered_gate.get("checked_at_utc"))
                > parse_utc(manifest.get("source_archive_created_at_utc"))
        ):
            raise ValueError("current-form feature gate does not match the frozen preregistered gate")
        identity_sha = gate.get("metadata_event_identity_sha256")
        csv_identity_sha = gate.get("csv_event_identity_sha256")
        gate_identity_sha = gate.get("gate_fixture_identity_sha256")
        gate_identity_count = gate.get("gate_fixture_identity_count")
        if (
            not isinstance(identity_sha, str) or re.fullmatch(r"[0-9a-f]{64}", identity_sha) is None
            or not isinstance(csv_identity_sha, str) or re.fullmatch(r"[0-9a-f]{64}", csv_identity_sha) is None
            or not isinstance(gate_identity_sha, str) or re.fullmatch(r"[0-9a-f]{64}", gate_identity_sha) is None
            or identity_sha != csv_identity_sha
            or identity_sha != gate_identity_sha
            or type(gate_identity_count) is not int
            or gate_identity_count != gate.get("observed_completed_primary_events")
            or gate.get("event_identity_sets_match") is not True
        ):
            raise ValueError("current-form feature-source fixture identity attestation is missing or inconsistent")
        evaluation_gate = manifest.get("target_outcome_evaluation_gate")
        if (not isinstance(evaluation_gate, dict)
                or evaluation_gate.get("minimum_completed_eligible_prospective_forecasts") != 30
                or evaluation_gate.get("outcomes_read_for_evaluation") is not False
                or evaluation_gate.get("outcome_gate_open") is not False):
            raise ValueError("target outcome evaluation gate unexpectedly opened or changed")
        feature_policy = manifest.get("feature_policy")
        target_scope = manifest.get("target_outcomes_read_scope")
        if (
            not isinstance(feature_policy, dict)
            or feature_policy.get("completed_current_season_match_results_read_for_lagged_features") is not True
            or manifest.get("current_season_completed_match_results_read_for_lagged_features") is not True
            or not isinstance(target_scope, str)
            or "evaluation targets only" not in target_scope
            or "lagged feature inputs" not in target_scope
        ):
            raise ValueError("current-form archive does not distinguish lagged feature rows from evaluation targets")
        if (manifest.get("target_outcomes_read") is not False
                or manifest.get("target_outcomes_scored") is not False
                or manifest.get("model_refit_or_promotion") is not False
                or manifest.get("paid_provider_calls") != 0
                or manifest.get("supabase_writes") != 0):
            raise ValueError("current-form source manifest violates no-score/no-write contract")
        source_files = manifest.get("source_files")
        if not isinstance(source_files, list) or len(source_files) != 11:
            raise ValueError("current-form source file audit is incomplete")
        by_code = {item.get("season_code"): item for item in source_files if isinstance(item, dict)}
        expected_codes = list(_source_codes()) + [CURRENT_CODE]
        if len(by_code) != 11 or set(by_code) != set(expected_codes):
            raise ValueError("current-form source audit has duplicate or unexpected seasons")
        source_times = []
        old_frames = []
        for code in _source_codes():
            item = by_code[code]
            filename = f"serie_a_{code}.csv"
            expected_url = f"{PUBLIC_BASE}/{code}/{SERIE_A_RUNTIME_CONFIG.historical_source.competition_code}.csv"
            if (item.get("archived_source_name") != filename
                    or item.get("source_url") != expected_url):
                raise ValueError("unexpected frozen historical source URL/file")
            body = _read_bounded_zip_member(
                z, filename, max_bytes=MAX_ARCHIVE_CSV_MEMBER_BYTES
            )
            if hashlib.sha256(body).hexdigest() != item.get("csv_sha256"):
                raise ValueError("frozen historical source CSV hash mismatch")
            observed = parse_utc(item["source_observed_at_utc"])
            if observed > archive["created_at"]:
                raise ValueError("historical source was observed after artifact upload")
            source_times.append(observed)
            frame = pd.read_csv(BytesIO(body), low_memory=False)
            if not set(REQUIRED_COLUMNS).issubset(frame.columns):
                raise ValueError("frozen historical source lacks original V2 statistics")
            if len(frame) != item.get("completed_source_rows"):
                raise ValueError("frozen historical source row count mismatch")
            dates = pd.to_datetime(frame["Date"], dayfirst=True, format="mixed", errors="raise")
            if (dates >= OLD_CUTOFF).any():
                raise ValueError("old-season archive contains protected-season rows")
            old_frames.append(frame.loc[:, list(REQUIRED_COLUMNS)].copy())
        current_item = by_code[CURRENT_CODE]
        source_response_sha256 = manifest.get("current_season_source_sha256")
        archived_current_sha256 = manifest.get("current_season_archived_csv_sha256")
        source_response_bytes = manifest.get("current_season_source_response_bytes")
        raw_total_rows = manifest.get("current_season_total_csv_rows")
        raw_completed_rows = manifest.get("current_season_completed_prior_day_rows")
        raw_excluded_rows = manifest.get("current_season_excluded_incomplete_same_day_or_future_rows")
        if (
            current_item.get("archived_source_name") != CURRENT_FILENAME
            or current_item.get("source_url") != CURRENT_URL
            or current_item.get("csv_sha256") != archived_current_sha256
            or current_item.get("source_response_sha256") != source_response_sha256
            or current_item.get("source_response_bytes") != source_response_bytes
            or current_item.get("source_observed_at_utc") != manifest.get("current_season_source_observed_at_utc")
            or not isinstance(source_response_sha256, str)
            or re.fullmatch(r"[0-9a-f]{64}", source_response_sha256) is None
            or not isinstance(archived_current_sha256, str)
            or re.fullmatch(r"[0-9a-f]{64}", archived_current_sha256) is None
            or type(source_response_bytes) is not int or source_response_bytes <= 0
            or type(raw_total_rows) is not int or raw_total_rows <= 0
            or type(raw_completed_rows) is not int or raw_completed_rows < MIN_COMPLETED_FEATURE_SOURCE_EVENTS
            or type(raw_excluded_rows) is not int or raw_excluded_rows < 0
            or raw_total_rows != raw_completed_rows + raw_excluded_rows
            or manifest.get("current_season_archived_csv_rows") != raw_completed_rows
            or current_item.get("completed_source_rows") != raw_completed_rows
            or current_item.get("archived_rows") != raw_completed_rows
            or current_item.get("total_source_rows") != raw_total_rows
            or current_item.get("excluded_incomplete_same_day_or_future_rows") != raw_excluded_rows
            or current_item.get("raw_source_response_archived") is not False
            or current_item.get("same_day_or_future_result_fields_archived") is not False
            or manifest.get("current_season_raw_source_response_archived") is not False
            or manifest.get("current_season_same_day_or_future_result_fields_archived") is not False
            or not isinstance(manifest.get("feature_policy"), dict)
            or manifest["feature_policy"].get("same_day_or_future_result_fields_archived") is not False
            or manifest.get("current_season_archive_policy") != "COMPLETED_PRIOR_DAY_ROWS_ONLY"
        ):
            raise ValueError("current-season source audit or raw-response privacy attestation mismatch")
        current_raw = _read_bounded_zip_member(
            z, CURRENT_FILENAME, max_bytes=MAX_ARCHIVE_CSV_MEMBER_BYTES
        )
        if hashlib.sha256(current_raw).hexdigest() != current_item.get("csv_sha256"):
            raise ValueError("current-season archived CSV SHA256 mismatch")
        current_observed = parse_utc(current_item["source_observed_at_utc"])
        if current_observed > archive["created_at"]:
            raise ValueError("current-season source observed after artifact upload")
        if (
            manifest.get("current_season_parser_mode") != "DATE_PREFIX_ONLY_BEFORE_FULL_ROW_PARSE"
            or manifest.get("same_day_or_future_result_fields_tokenized") is not False
            or current_item.get("parser_mode") != "DATE_PREFIX_ONLY_BEFORE_FULL_ROW_PARSE"
            or current_item.get("same_day_or_future_row_tails_tokenized") is not False
        ):
            raise ValueError("current-season source parser provenance mismatch")
        current_frame, archived_excluded_rows, archived_total_rows = validate_current_season_csv(
            current_raw, captured_at=current_observed, preregistered_gate=preregistered_gate
        )
        if (
            len(current_frame) != raw_completed_rows
            or current_item.get("completed_source_rows") != len(current_frame)
            or current_item.get("archived_rows") != len(current_frame)
            or archived_total_rows != manifest.get("current_season_archived_csv_rows")
            or archived_total_rows != len(current_frame)
            or archived_excluded_rows != 0
        ):
            raise ValueError("archived current-form CSV contains non-lagged or incomplete rows")
        current_identities = current_season_event_identities(current_frame)
        current_identity_sha256 = event_identity_set_sha256(current_identities)
        if (
            len(current_identities) != gate_identity_count
            or current_identity_sha256 != csv_identity_sha
        ):
            raise ValueError("current-season CSV fixture identities differ from the metadata gate attestation")
        current_dates = pd.to_datetime(current_frame["Date"], dayfirst=True, format="mixed", errors="raise")
        if current_dates.empty or (current_dates < OLD_CUTOFF).any():
            raise ValueError("current-season archive contains pre-2026/27 rows or no usable rows")
        source_times.append(current_observed)
        history = pd.concat(old_frames + [current_frame], ignore_index=True)
        latest_source = max(source_times)
        declared_current = parse_utc(manifest["current_season_source_observed_at_utc"])
        declared_archive = parse_utc(manifest["source_archive_created_at_utc"])
        if declared_current != current_observed or declared_archive < latest_source:
            raise ValueError("source observation and archive timestamps conflict")
        if declared_archive > archive["created_at"] or archive["created_at"] > parse_utc(parent["run_completed_at_utc"]):
            raise ValueError("source archive artifact timing conflicts with parent run")
        return history, {
            "manifest": manifest,
            "artifact_sha256": digest,
            "latest_source_observed_at_utc": latest_source.isoformat(),
            "archive_created_at_utc": archive["created_at"].isoformat(),
            "parent_run": dict(parent),
            "historical_match_rows": len(history),
            "current_season_history_rows": len(current_frame),
            "current_source_fixture_identities": current_identities,
            "feature_source_gate_attestation": {
                "verified": True,
                "gate_fixture_identity_count": gate_identity_count,
                "gate_fixture_identity_sha256": gate_identity_sha,
                "current_source_fixture_identity_count": len(current_identities),
                "current_source_fixture_identity_sha256": current_identity_sha256,
                "gate_fixture_identities_covered_by_current_source": gate_identity_count,
                "gate_fixture_identities_missing_from_current_source": 0,
            },
        }


def _fixture_identity_sha256(identities: set[tuple[str, str, str]]) -> str:
    return event_identity_set_sha256(identities)


def _current_gate_freshness(
    current_gate_identities: set[tuple[str, str, str]] | None,
    source_meta: Mapping[str, Any] | None,
    *,
    before_date_exclusive: str | None = None,
) -> dict:
    """Check that the archived current-season source covers gate fixtures known before a quote."""
    if current_gate_identities is None or not isinstance(current_gate_identities, set):
        return {
            "checked": False, "fresh": False, "reason": "CURRENT_GATE_NOT_SUPPLIED",
            "metadata_fields_read": ["match_date", "home_team", "away_team"],
            "target_outcomes_read": False,
        }
    if any(
        not isinstance(identity, tuple) or len(identity) != 3
        or any(not isinstance(value, str) for value in identity)
        for identity in current_gate_identities
    ):
        return {
            "checked": True, "fresh": False, "reason": "CURRENT_GATE_IDENTITIES_MALFORMED",
            "current_gate_identity_count": len(current_gate_identities),
            "metadata_fields_read": ["match_date", "home_team", "away_team"],
            "target_outcomes_read": False,
        }
    gate = {
        identity for identity in current_gate_identities
        if before_date_exclusive is None or identity[0] < before_date_exclusive
    }
    source_ids = (
        source_meta.get("current_source_fixture_identities")
        if isinstance(source_meta, Mapping) else None
    )
    if not isinstance(source_ids, set):
        source_ids = set()
    missing = gate - source_ids
    attestation = (
        source_meta.get("feature_source_gate_attestation", {})
        if isinstance(source_meta, Mapping) else {}
    )
    captured_gate_count = attestation.get("gate_fixture_identity_count")
    gate_meets_minimum = len(gate) >= MIN_COMPLETED_FEATURE_SOURCE_EVENTS
    captured_gate_count_valid = (
        type(captured_gate_count) is int
        and captured_gate_count >= MIN_COMPLETED_FEATURE_SOURCE_EVENTS
        and len(gate) >= captured_gate_count
    )
    if not isinstance(source_meta, Mapping):
        reason = "SOURCE_ARCHIVE_NOT_AVAILABLE"
    elif not gate_meets_minimum:
        reason = "CURRENT_GATE_BELOW_MINIMUM"
    elif not captured_gate_count_valid:
        reason = "CURRENT_GATE_COUNT_BELOW_CAPTURED_GATE"
    elif missing:
        reason = "SOURCE_ARCHIVE_MISSING_CURRENT_GATE_FIXTURES"
    else:
        reason = "MATCH"
    return {
        "checked": True,
        "fresh": reason == "MATCH",
        "reason": reason,
        "minimum_completed_primary_events": MIN_COMPLETED_FEATURE_SOURCE_EVENTS,
        "cutoff_date_exclusive_utc": before_date_exclusive,
        "current_gate_identity_count": len(gate),
        "current_gate_identity_sha256": _fixture_identity_sha256(gate),
        "source_current_identity_count": len(source_ids),
        "source_gate_identity_count_at_capture": captured_gate_count,
        "source_gate_identity_sha256_at_capture": attestation.get("gate_fixture_identity_sha256"),
        "missing_identity_count": len(missing),
        "missing_identity_sha256": _fixture_identity_sha256(missing),
        "metadata_fields_read": ["match_date", "home_team", "away_team"],
        "target_outcomes_read": False,
    }


def verify_latest_source_archive(
    archive_metadata: list[dict],
    *,
    as_of_utc: datetime,
    load_archive,
    verify_parent_run,
    write_sources_to: Path | None = None,
) -> dict:
    """Verify the latest successful main source artifact even when all quotes are stale."""
    _require_current_form_forward_rights()
    if as_of_utc.tzinfo is None:
        raise ValueError("source verification clock must be timezone-aware")
    now = as_of_utc.astimezone(timezone.utc)
    candidates = sorted(
        (item for item in archive_metadata if item["created_at"] < now),
        key=lambda item: (item["created_at"], item["artifact_id"]),
        reverse=True,
    )
    if not candidates:
        return {
            "status": "NO_SOURCE_ARCHIVE",
            "verified": False,
            "verified_at_utc": now.isoformat(),
            "target_outcomes_read": False,
            "target_outcomes_scored": False,
            "paid_provider_calls": 0,
            "supabase_writes": 0,
        }
    archive = candidates[0]
    parent = verify_parent_run(archive, quote_time=now)
    raw = load_archive(archive["artifact_id"])
    history, source_meta = verify_and_load_archive(raw, archive, parent)
    if write_sources_to is not None:
        write_sources_to.mkdir(parents=True, exist_ok=True)
        (write_sources_to / f"current-form-source-artifact-{archive['artifact_id']}.zip").write_bytes(raw)
    latest_source = parse_utc(source_meta["latest_source_observed_at_utc"])
    age_seconds = (now - latest_source).total_seconds()
    if age_seconds < 0:
        raise ValueError("source archive contains a source timestamp after verification time")
    manifest = source_meta["manifest"]
    return {
        "status": "VERIFIED",
        "verified": True,
        "verified_at_utc": now.isoformat(),
        "artifact_id": archive["artifact_id"],
        "artifact_sha256": source_meta["artifact_sha256"],
        "source_archive_created_at_utc": source_meta["archive_created_at_utc"],
        "latest_source_observed_at_utc": source_meta["latest_source_observed_at_utc"],
        "source_age_seconds_at_verification": int(age_seconds),
        "fresh_for_new_quote": age_seconds <= MAX_SOURCE_AGE.total_seconds(),
        "parent_run": source_meta["parent_run"],
        "feature_input_gate_count": manifest["feature_source_gate"]["observed_completed_primary_events"],
        "historical_old_season_file_count": manifest["historical_old_season_file_count"],
        "source_file_count": manifest["source_file_count"],
        "historical_match_rows": source_meta["historical_match_rows"],
        "current_season_history_rows": source_meta["current_season_history_rows"],
        "candidate_sha256": FROZEN_SHA,
        "target_outcomes_read": False,
        "target_outcomes_scored": False,
        "target_outcome_evaluation_gate_open": False,
        "paid_provider_calls": 0,
        "supabase_writes": 0,
        "no_bet": True,
    }


def _latest_quotes(quotes: list[dict], *, now: datetime) -> list[dict]:
    latest = {}
    seen = set()
    event_identity_by_id = {}
    for q in quotes:
        _guard_outcome_free(q)
        if q.get("league") != "SERIE_A":
            raise ValueError("current-form forward capture accepts Serie A only")
        event = q.get("event_id")
        home, away = q.get("home_team"), q.get("away_team")
        if not all(isinstance(x, str) and x.strip() for x in (event, home, away)):
            raise ValueError("quote identity is incomplete")
        event_key, home_key, away_key = event.strip(), home.strip(), away.strip()
        if home_key.casefold() == away_key.casefold():
            raise ValueError("identical home/away team identities")
        kickoff = parse_utc(q["commence_time_utc"])
        fixture_identity = (home_key, away_key, kickoff)
        previous_identity = event_identity_by_id.get(event_key)
        if previous_identity is not None and previous_identity != fixture_identity:
            raise ValueError("conflicting current-form fixture identity for event_id")
        event_identity_by_id[event_key] = fixture_identity
        snapshot = parse_utc(q["snapshot_time_utc"])
        if snapshot > now or not snapshot < kickoff:
            raise ValueError("invalid current-form quote timing")
        if "created_at" not in q:
            raise ValueError("saved quote row is missing created_at")
        created_at = parse_utc(q["created_at"])
        if not snapshot < created_at:
            raise ValueError("saved quote row persisted at or before declared snapshot time")
        if not created_at < kickoff:
            raise ValueError("saved quote row persisted at or after kickoff")
        if created_at > now:
            raise ValueError("saved quote row persisted after capture clock")
        identity = (event_key, home_key, away_key, kickoff)
        key = (*identity, snapshot)
        if key in seen:
            raise ValueError("duplicate exact current-form quote observation")
        seen.add(key)
        old = latest.get(identity)
        if old is None or snapshot > old[0]:
            latest[identity] = (snapshot, q)
    return [value[1] for value in latest.values()]


def _validated_quote_capture_runs(quote_capture_runs: list[dict] | None) -> list[dict]:
    """Fail closed unless each supplied run is the pinned successful manual collector job."""
    if quote_capture_runs is None:
        return []
    if not isinstance(quote_capture_runs, list):
        raise ValueError("quote capture run catalog must be a list")
    validated = []
    seen_run_ids, seen_job_ids = set(), set()
    for run in quote_capture_runs:
        if not isinstance(run, dict):
            raise ValueError("malformed quote capture run metadata")
        if (
            run.get("workflow_path") != QUOTE_CAPTURE_WORKFLOW_PATH
            or run.get("workflow_name") != QUOTE_CAPTURE_WORKFLOW_NAME
            or run.get("head_branch") != "main"
            or run.get("event") != "workflow_dispatch"
            or run.get("status") != "completed"
            or run.get("conclusion") != "success"
        ):
            raise ValueError("quote capture run is not the successful manual main workflow")
        run_id, attempt, head_sha = run.get("run_id"), run.get("run_attempt"), run.get("head_sha")
        job_id = run.get("job_id")
        if (
            type(run_id) is not int or run_id <= 0 or run_id in seen_run_ids
            or type(attempt) is not int or attempt <= 0
            or not isinstance(head_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", head_sha)
            or run.get("workflow_blob_sha1") != EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1
        ):
            raise ValueError("quote capture workflow identity or frozen YAML SHA is invalid")
        if (
            type(job_id) is not int or job_id <= 0 or job_id in seen_job_ids
            or run.get("job_name") != QUOTE_CAPTURE_JOB_NAME
            or run.get("job_run_attempt") != attempt
            or run.get("job_head_sha") != head_sha
        ):
            raise ValueError("quote capture snapshot job identity mismatch")
        times = tuple(run.get(key) for key in (
            "run_created_at", "run_started_at", "job_created_at",
            "job_started_at", "job_completed_at",
        ))
        if any(
            not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None
            for value in times
        ):
            raise ValueError("quote capture workflow/job timestamps must be timezone-aware")
        run_created, run_started, job_created, job_started, job_completed = times
        if not (
            run_created <= run_started
            and run_created <= job_created <= job_started
            and run_started <= job_started < job_completed
        ):
            raise ValueError("quote capture workflow/job timestamps are not strictly ordered")
        seen_run_ids.add(run_id)
        seen_job_ids.add(job_id)
        validated.append(run)
    return sorted(validated, key=lambda item: (
        item["job_started_at"], item["run_id"], item["job_id"]
    ), reverse=True)


def prepare_forward_capture(
    quotes: list[dict],
    archive_metadata: list[dict],
    *,
    as_of_utc: datetime,
    load_archive,
    verify_parent_run,
    quote_capture_runs: list[dict] | None = None,
    use_saved_quote_rows: bool = False,
    current_gate_identities: set[tuple[str, str, str]] | None = None,
    write_sources_to: Path | None = None,
) -> dict:
    _require_current_form_forward_rights()
    if as_of_utc.tzinfo is None or as_of_utc.utcoffset() is None:
        raise ValueError("current-form forward clock must have a real UTC offset")
    now = as_of_utc.astimezone(timezone.utc)
    # Validate every persisted quote before creating output directories or
    # verifying/downloading any source archive.
    latest_quotes = _latest_quotes(quotes, now=now)
    if use_saved_quote_rows:
        if quote_capture_runs not in (None, []):
            raise ValueError("saved-row quote mode cannot accept odds-snapshot workflow runs")
        verified_quote_runs = None
    else:
        verified_quote_runs = _validated_quote_capture_runs(quote_capture_runs)
    if write_sources_to is not None:
        write_sources_to.mkdir(parents=True, exist_ok=True)
    report_rows = []
    blocked = {
        "NO_EARLIER_SOURCE_ARCHIVE": 0,
        "SOURCE_PARENT_UNVERIFIED": 0,
        "SOURCE_ARCHIVE_TOO_OLD": 0,
        "STALE_MARKET_QUOTE": 0,
        "EXPIRED_FIXTURE": 0,
        "NO_FEATURES": 0,
        "ALL_FEATURES_MEDIAN_IMPUTED": 0,
        "QUOTE_CAPTURE_RUN_UNVERIFIED": 0,
        "QUOTE_ROW_TIME_INVALID": 0,
        "CURRENT_FORM_SOURCE_IDENTITY_STALE": 0,
    }
    cache: dict[int, tuple[pd.DataFrame, dict]] = {}
    parent_cache: dict[tuple[int, datetime], dict] = {}
    used_sources = {}
    for quote in sorted(latest_quotes, key=lambda q: (parse_utc(q["commence_time_utc"]), q["event_id"])):
        quote_time = parse_utc(quote["snapshot_time_utc"])
        created_at = parse_utc(quote["created_at"])
        kickoff = parse_utc(quote["commence_time_utc"])
        base = {
            "event_id": quote["event_id"],
            "home_team": quote["home_team"],
            "away_team": quote["away_team"],
            "quote_time_utc": quote_time.isoformat(),
            "quote_row_created_at_utc": created_at.isoformat(),
            "kickoff_utc": kickoff.isoformat(),
        }
        if not now < kickoff:
            blocked["EXPIRED_FIXTURE"] += 1
            report_rows.append({**base, "status": "EXPIRED_FIXTURE", "v2_preview": None})
            continue
        if now - quote_time > MAX_QUOTE_AGE:
            blocked["STALE_MARKET_QUOTE"] += 1
            report_rows.append({**base, "status": "STALE_MARKET_QUOTE", "v2_preview": None})
            continue
        selected = None
        parent = None
        source_error = None
        for archive in archive_metadata:
            if archive["created_at"] >= quote_time:
                continue
            key = (archive["artifact_id"], quote_time)
            try:
                parent = parent_cache.get(key)
                if parent is None:
                    parent = verify_parent_run(archive, quote_time=quote_time)
                    parent_cache[key] = parent
                selected = archive
                break
            except (ValueError, KeyError, TypeError) as exc:
                source_error = str(exc)
                continue
        if selected is None:
            if source_error:
                blocked["SOURCE_PARENT_UNVERIFIED"] += 1
                status = "SOURCE_PARENT_UNVERIFIED"
            else:
                blocked["NO_EARLIER_SOURCE_ARCHIVE"] += 1
                status = "NO_EARLIER_SOURCE_ARCHIVE"
            report_rows.append({**base, "status": status, "source_error": source_error, "v2_preview": None})
            continue
        parent_completed = parse_utc(parent["run_completed_at_utc"])
        quote_run = None
        if verified_quote_runs is None:
            # Existing persisted snapshots only: never dispatch or discover the
            # paid odds-snapshot workflow from this research forward path.
            if not (parent_completed < quote_time <= created_at < kickoff):
                blocked["QUOTE_ROW_TIME_INVALID"] += 1
                report_rows.append({
                    **base,
                    "status": "QUOTE_ROW_TIME_INVALID",
                    "source_artifact_id": selected["artifact_id"],
                    "source_parent_completed_at_utc": parent_completed.isoformat(),
                    "v2_preview": None,
                })
                continue
        else:
            matching_runs = [
                run for run in verified_quote_runs
                if parent_completed < run["job_started_at"] < quote_time
                < created_at < run["job_completed_at"]
            ]
            if len(matching_runs) > 1:
                raise ValueError("saved current-form quote matches multiple successful collector runs")
            if not matching_runs:
                blocked["QUOTE_CAPTURE_RUN_UNVERIFIED"] += 1
                report_rows.append({
                    **base,
                    "status": "QUOTE_CAPTURE_RUN_UNVERIFIED",
                    "source_artifact_id": selected["artifact_id"],
                    "source_parent_completed_at_utc": parent_completed.isoformat(),
                    "v2_preview": None,
                })
                continue
            quote_run = matching_runs[0]
        artifact_id = selected["artifact_id"]
        if artifact_id not in cache:
            raw = load_archive(artifact_id)
            history, source_meta = verify_and_load_archive(raw, selected, parent)
            cache[artifact_id] = (history, source_meta)
            if write_sources_to is not None:
                path = write_sources_to / f"current-form-source-artifact-{artifact_id}.zip"
                path.write_bytes(raw)
            used_sources[str(artifact_id)] = {
                "artifact_id": artifact_id,
                "artifact_sha256": source_meta["artifact_sha256"],
                "source_archive_created_at_utc": source_meta["archive_created_at_utc"],
                "latest_source_observed_at_utc": source_meta["latest_source_observed_at_utc"],
                "parent_run": source_meta["parent_run"],
                "historical_match_rows": source_meta["historical_match_rows"],
                "current_season_history_rows": source_meta["current_season_history_rows"],
            }
        history, source_meta = cache[artifact_id]
        source_time = parse_utc(source_meta["latest_source_observed_at_utc"])
        if source_time >= quote_time or quote_time - source_time > MAX_SOURCE_AGE:
            blocked["SOURCE_ARCHIVE_TOO_OLD"] += 1
            report_rows.append({
                **base, "status": "SOURCE_ARCHIVE_TOO_OLD",
                "source_artifact_id": artifact_id,
                "source_observed_at_utc": source_time.isoformat(),
                "v2_preview": None,
            })
            continue
        source_identity_freshness = _current_gate_freshness(
            current_gate_identities,
            source_meta,
            # Football-Data exposes dates, not reliable result times. A match on
            # the quote's calendar date cannot be proven to predate that quote.
            # Do not require fixtures completed after this quote but before kickoff.
            before_date_exclusive=quote_time.date().isoformat(),
        )
        if not source_identity_freshness["fresh"]:
            blocked["CURRENT_FORM_SOURCE_IDENTITY_STALE"] += 1
            report_rows.append({
                **base,
                "status": "CURRENT_FORM_SOURCE_IDENTITY_STALE",
                "source_artifact_id": artifact_id,
                "source_identity_freshness": source_identity_freshness,
                "v2_preview": None,
            })
            continue
        manifest = build_manifest(history, [quote])["feature_manifests"][0]
        feature = {
            "event_id": manifest["event_id"],
            "home_team": manifest["home_team"],
            "away_team": manifest["away_team"],
            "commence_time_utc": manifest["commence_time_utc"],
            "feature_history_cutoff_utc": source_time.isoformat(),
            "features": manifest["features"],
            "history_coverage": manifest["history_coverage"],
            "source_archive_sha256": source_meta["artifact_sha256"],
            "source_archive_created_at_utc": source_meta["archive_created_at_utc"],
            "source_observed_at_utc": source_meta["latest_source_observed_at_utc"],
        }
        preview_report = shadow_preview([quote], [feature], as_of_utc=now)
        if preview_report["scored"] != 1:
            reasons = preview_report["blocked"]
            if reasons.get("ALL_FEATURES_MEDIAN_IMPUTED", 0):
                blocked["ALL_FEATURES_MEDIAN_IMPUTED"] += 1
                status = "ALL_FEATURES_MEDIAN_IMPUTED"
            elif reasons.get("NO_FEATURES", 0):
                blocked["NO_FEATURES"] += 1
                status = "NO_FEATURES"
            elif reasons.get("STALE_MARKET", 0):
                blocked["STALE_MARKET_QUOTE"] += 1
                status = "STALE_MARKET_QUOTE"
            elif reasons.get("EXPIRED_FIXTURE", 0):
                blocked["EXPIRED_FIXTURE"] += 1
                status = "EXPIRED_FIXTURE"
            else:
                status = "V2_PREVIEW_BLOCKED"
            report_rows.append({
                **base, "status": status, "source_artifact_id": artifact_id,
                "v2_preview": None, "preview_blocked": reasons,
            })
            continue
        preview = preview_report["previews"][0]
        preview["shadow_evidence_status"] = "SOURCE_ARCHIVE_AND_PARENT_RUN_VERIFIED_BEFORE_QUOTE"
        preview["eligible_for_frozen_prospective_cohort"] = False
        preview["eligible_for_current_form_forward_shadow"] = True
        preview["eligible_for_product_publication"] = False
        preview["no_bet"] = True
        report_rows.append({
            **base,
            "status": "CURRENT_FORM_V2_SHADOW_CAPTURED_PREKICKOFF",
            "source_artifact_id": artifact_id,
            "source_artifact_sha256": source_meta["artifact_sha256"],
            "source_archive_created_at_utc": source_meta["archive_created_at_utc"],
            "source_observed_at_utc": source_meta["latest_source_observed_at_utc"],
            "source_age_at_quote_seconds": int((quote_time - source_time).total_seconds()),
            "source_parent_completed_at_utc": parent_completed.isoformat(),
            "source_identity_freshness": source_identity_freshness,
            "quote_provenance_mode": (
                "SAVED_SUPABASE_ROW_TIMESTAMPS" if quote_run is None
                else "VERIFIED_MANUAL_COLLECTOR_RUN"
            ),
            "quote_capture_run_id": quote_run["run_id"] if quote_run else None,
            "quote_capture_run_attempt": quote_run["run_attempt"] if quote_run else None,
            "quote_capture_run_head_sha": quote_run["head_sha"] if quote_run else None,
            "quote_capture_workflow_path": quote_run["workflow_path"] if quote_run else None,
            "quote_capture_workflow_blob_sha1": quote_run["workflow_blob_sha1"] if quote_run else None,
            "quote_capture_job_id": quote_run["job_id"] if quote_run else None,
            "quote_capture_job_started_at_utc": quote_run["job_started_at"].isoformat() if quote_run else None,
            "quote_capture_job_completed_at_utc": quote_run["job_completed_at"].isoformat() if quote_run else None,
            "quote_row_timestamp_order": "source_parent_completed < snapshot_time_utc <= created_at < commence_time_utc",
            "quote_row_sha256": _quote_row_sha256(quote),
            "historical_match_rows": source_meta["historical_match_rows"],
            "current_season_history_rows": source_meta["current_season_history_rows"],
            "observed_frozen_feature_count": preview["observed_frozen_feature_count"],
            "median_imputed_frozen_feature_count": preview["median_imputed_frozen_feature_count"],
            "v2_preview": preview,
        })
    scored = sum(row["status"] == "CURRENT_FORM_V2_SHADOW_CAPTURED_PREKICKOFF" for row in report_rows)
    return {
        "schema_version": SCHEMA_VERSION,
        "experiment_id": "MARKET_ANCHOR_1X2_V2_CURRENT_FORM_FORWARD_ONLY",
        "mode": "READ_ONLY_PREKICKOFF_SHADOW_NO_BET",
        "candidate_sha256": FROZEN_SHA,
        "as_of_utc": now.isoformat(),
        "quotes_seen": len(latest_quotes),
        "v2_current_form_shadow_captured": scored,
        "blocked": blocked,
        "rows": report_rows,
        "source_artifacts_used": list(used_sources.values()),
        "active_lambda": 0.0,
        "shadow_residual_lambda": 1.0,
        "active_model_is_exact_de_vigged_market": True,
        "target_outcomes_read": False,
        "target_outcomes_scored": False,
        "target_outcome_evaluation_gate_open": False,
        "model_refit_or_selection": False,
        "production_or_supabase_writes": 0,
        "paid_provider_calls": 0,
        "eligible_for_frozen_original_cohort": False,
        "eligible_for_current_form_forward_shadow": scored > 0,
        "eligible_for_product_publication": False,
        "no_bet": True,
        "quote_capture_run_provenance_required": verified_quote_runs is not None,
        "quote_capture_workflow_blob_sha1": (
            EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1 if verified_quote_runs is not None else None
        ),
        "quote_capture_runs_verified": len(verified_quote_runs) if verified_quote_runs is not None else 0,
        "quote_capture_run_ids": [run["run_id"] for run in verified_quote_runs] if verified_quote_runs is not None else [],
        "quotes_blocked_without_verified_capture_run": (
            blocked["QUOTE_CAPTURE_RUN_UNVERIFIED"] if verified_quote_runs is not None else 0
        ),
        "quote_provenance_mode": (
            "SAVED_SUPABASE_ROW_TIMESTAMPS" if verified_quote_runs is None
            else "VERIFIED_MANUAL_COLLECTOR_RUN"
        ),
        "quote_read_after_source_preflight": True,
        "current_gate_metadata_fields_read": (
            ["match_date", "home_team", "away_team"]
            if current_gate_identities is not None else []
        ),
        "current_gate_identity_count": (
            len(current_gate_identities)
            if isinstance(current_gate_identities, set) else None
        ),
        "current_gate_target_outcomes_read": False,
    }


def main() -> None:
    _require_current_form_forward_rights()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sources-output-dir", type=Path, required=True)
    args = parser.parse_args()
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("current-form forward capture must run in the original GitHub repository")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("current-form V2 source/forecast workflow must run from main")
    token = os.environ.get("GITHUB_TOKEN", "")
    url, key = os.environ.get("SUPABASE_URL", ""), os.environ.get("SUPABASE_KEY", "")
    if not url or not key:
        raise RuntimeError("Supabase read-only credentials are required after V2 live-access and private-storage checks")
    now = datetime.now(timezone.utc)
    archives = discover_archives(token=token)
    raw_cache = {}

    def load_cached_archive(artifact_id: int) -> bytes:
        if artifact_id not in raw_cache:
            raw_cache[artifact_id] = get_archive(artifact_id, token=token)
        return raw_cache[artifact_id]

    source_blob_cache: dict[tuple[str, str], str] = {}

    def verify_parent(archive: Mapping[str, Any], *, quote_time: datetime) -> dict:
        return verify_source_run(
            archive, quote_time=quote_time, token=token, blob_cache=source_blob_cache
        )

    source_verification = verify_latest_source_archive(
        archives,
        as_of_utc=now,
        load_archive=load_cached_archive,
        verify_parent_run=verify_parent,
        write_sources_to=args.sources_output_dir,
    )
    # Authenticate the latest source artifact and parent before quote-run discovery
    # or saved-quote access. Only this preverified source artifact can be used below.
    quote_capture_runs = None
    quotes = []
    current_gate_identities = None
    quote_read_skipped = True
    quote_read_skip_reason = "SOURCE_ARCHIVE_NOT_VERIFIED"
    selected_archives = []
    selected_archive_id = None
    preverified_parent = None
    if source_verification.get("verified") is True:
        if source_verification.get("fresh_for_new_quote") is not True:
            quote_read_skip_reason = "SOURCE_ARCHIVE_NOT_FRESH"
        else:
            selected_archive_id = source_verification.get("artifact_id")
            selected_archives = [
                archive for archive in archives
                if archive.get("artifact_id") == selected_archive_id
            ]
            if len(selected_archives) != 1:
                raise ValueError("verified latest source artifact is missing or ambiguous in archive catalog")
            preverified_parent = source_verification.get("parent_run")
            if not isinstance(preverified_parent, dict):
                raise ValueError("verified latest source artifact lacks its authenticated parent run")
            source_parent_completed = parse_utc(preverified_parent["run_completed_at_utc"])
            # Existing saved Supabase snapshots are read only after the latest
            # source artifact and its parent run have both been authenticated.
            # No odds-snapshot workflow is dispatched or discovered here.
            from supabase import create_client
            client = create_client(url, key)
            current_gate_identities = read_current_gate_identities(client, now=now)
            quotes = _fetch_saved_quotes_after_source_preflight(
                client, now=now, _authorization=_FORWARD_INTERNAL_AUTHORITY
            )
            quote_read_skipped = False
            quote_read_skip_reason = None

    def verify_preverified_parent(archive: Mapping[str, Any], *, quote_time: datetime) -> dict:
        if selected_archive_id is None or archive.get("artifact_id") != selected_archive_id:
            raise ValueError("quote does not use the exact source artifact verified before quote read")
        if not isinstance(preverified_parent, dict):
            raise ValueError("no source parent was authenticated before quote read")
        completed = parse_utc(preverified_parent["run_completed_at_utc"])
        if not completed < quote_time:
            raise ValueError("source parent did not complete strictly before quote")
        return preverified_parent

    report = prepare_forward_capture(
        quotes,
        selected_archives,
        as_of_utc=now,
        load_archive=load_cached_archive,
        verify_parent_run=verify_preverified_parent,
        quote_capture_runs=quote_capture_runs,
        use_saved_quote_rows=True,
        current_gate_identities=current_gate_identities,
        write_sources_to=None,
    )
    report["latest_source_archive_verification"] = source_verification
    report["quote_read_skipped"] = quote_read_skipped
    report["quote_read_skip_reason"] = quote_read_skip_reason
    report["quotes_read_from_supabase"] = len(quotes)
    report["quote_capture_runs_verified_after_source"] = 0
    report["quote_capture_run_ids"] = []
    report["quote_read_mode"] = "SAVED_SUPABASE_QUOTES_AFTER_SOURCE_PREFLIGHT"
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\n",
                           encoding="utf-8")
    print(json.dumps({
        "mode": report["mode"],
        "candidate_sha256": report["candidate_sha256"],
        "quotes_seen": report["quotes_seen"],
        "quote_read_skipped": report["quote_read_skipped"],
        "quote_read_skip_reason": report["quote_read_skip_reason"],
        "quote_capture_runs_verified_after_source": report["quote_capture_runs_verified_after_source"],
        "latest_source_archive_verification": report["latest_source_archive_verification"],
        "v2_current_form_shadow_captured": report["v2_current_form_shadow_captured"],
        "blocked": report["blocked"],
        "target_outcomes_read": report["target_outcomes_read"],
        "target_outcomes_scored": report["target_outcomes_scored"],
        "paid_provider_calls": report["paid_provider_calls"],
        "production_or_supabase_writes": report["production_or_supabase_writes"],
        "no_bet": report["no_bet"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
