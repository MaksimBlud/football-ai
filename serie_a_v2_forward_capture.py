"""Forward-only original Serie A V2 research preview from *older* GitHub source archives.

This is not a live betting/product model.  It reads stored odds and GitHub
Actions artifacts only. No The Odds API and no protected-season outcome reads.
All V2 shadow forecasts remain NO_BET / NOT frozen-prospective-admissible.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from io import BytesIO
import hashlib
import json
import os
from pathlib import Path
from tempfile import TemporaryDirectory
import re
from typing import Any
from urllib.parse import urlsplit
import zipfile

import pandas as pd
import requests

from serie_a_v2_artifact_catalog import validate_artifact_catalog_page
from serie_a_v2_frozen_shadow_preview import (
    FROZEN_SHA, fetch_saved_upcoming_serie_a_quotes, parse_utc,
)
from market_anchor_v2_workflow_access_preflight import require_v2_workflow_access
from serie_a_v2_live_diagnostic_report import make_report
from serie_a_v2_prequote_source_archive_gate import (
    ARCHIVE_REPORT, SOURCE_DIR, MAX_ZIP_BYTES, MAX_CSV_BYTES,
    MAX_ARCHIVE_REPORT_BYTES, _read_bounded_zip_member, verify_archive,
)
from serie_a_v2_quote_receipt import (
    ARTIFACT_NAME as QUOTE_RECEIPT_ARTIFACT_NAME,
    MAX_ARCHIVE_BYTES as MAX_QUOTE_RECEIPT_ARCHIVE_BYTES,
    quote_row_sha256 as _immutable_quote_row_sha256,
    verify_quote_receipt_archive,
    verify_saved_quote_row,
)

REPOSITORY = "MaksimBlud/football-ai"
ARTIFACT_NAME = "serie-a-v2-free-real-quote-diagnostic"
SOURCE_WORKFLOW_PATH = ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml"
SOURCE_CAPTURE_WORKFLOW_NAME = "Serie A V2 Free Real-Quote Diagnostic"
SOURCE_CAPTURE_JOB_NAME = "free-diagnostic"
SOURCE_CAPTURE_SCRIPT_PATH = "serie_a_v2_live_diagnostic_report.py"
EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1 = "e48c576b127ee0e4ae6c6b2f514bf3dbc50c7f0d"
EXPECTED_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1 = "92c793b48f1e61fc1830d1aa1665e4fc6a6869b2"
GITHUB_API = f"https://api.github.com/repos/{REPOSITORY}"
SCHEMA_VERSION = "SERIE_A_ORIGINAL_V2_FORWARD_SOURCE_BEFORE_QUOTE_V1"
MAX_GITHUB_METADATA_BYTES = 1_000_000
LIVE_ACCESS_FLAG = "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"
QUOTE_CAPTURE_WORKFLOW_FILE = "serie-a-odds-snapshots.yml"
QUOTE_CAPTURE_WORKFLOW_PATH = ".github/workflows/serie-a-odds-snapshots.yml"
QUOTE_CAPTURE_WORKFLOW_NAME = "Serie A Odds Snapshots"
EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1 = "7cb4970f6d67be730cf687be86970807ae2e8b06"
QUOTE_CAPTURE_JOB_NAME = "snapshot"
QUOTE_CAPTURE_WRAPPER_SCRIPT_PATH = "scheduled_serie_a_odds_snapshot.py"
EXPECTED_QUOTE_CAPTURE_WRAPPER_SCRIPT_BLOB_SHA1 = "34f3e96150d379e5aa3ca2fa84c772dc979359a3"
QUOTE_CAPTURE_WRITER_SCRIPT_PATH = "save_serie_a_odds_snapshot.py"
EXPECTED_QUOTE_CAPTURE_WRITER_SCRIPT_BLOB_SHA1 = "63b2d5c51d59b32df9a9c729088b4f2c089e876a"
QUOTE_CAPTURE_RECEIPT_MODULE_PATH = "serie_a_v2_quote_receipt.py"
EXPECTED_QUOTE_CAPTURE_RECEIPT_MODULE_BLOB_SHA1 = "40238f2bbec56a596179da68e370763f2c0c1d61"
QUOTE_CAPTURE_RUNTIME_LOCK_PATH = "requirements/v2-core-py311.lock"
EXPECTED_QUOTE_CAPTURE_RUNTIME_LOCK_BLOB_SHA1 = "dbfb9bdaa7056dff7625004e0b110aef835bbf6e"
# Full local code dependency closure for the manual quote collector. Package versions
# installed by that workflow remain floating; these pins attest repository code only.
QUOTE_CAPTURE_COMPONENTS = (
    ("workflow", QUOTE_CAPTURE_WORKFLOW_PATH, EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1),
    ("wrapper", QUOTE_CAPTURE_WRAPPER_SCRIPT_PATH, EXPECTED_QUOTE_CAPTURE_WRAPPER_SCRIPT_BLOB_SHA1),
    ("writer", QUOTE_CAPTURE_WRITER_SCRIPT_PATH, EXPECTED_QUOTE_CAPTURE_WRITER_SCRIPT_BLOB_SHA1),
    ("receipt", QUOTE_CAPTURE_RECEIPT_MODULE_PATH, EXPECTED_QUOTE_CAPTURE_RECEIPT_MODULE_BLOB_SHA1),
    ("runtime_lock", QUOTE_CAPTURE_RUNTIME_LOCK_PATH, EXPECTED_QUOTE_CAPTURE_RUNTIME_LOCK_BLOB_SHA1),
    ("odds_service", "the_odds_service.py", "c94c02819ecf7e7154d249431f12c0c7072911f5"),
    ("bookmaker_snapshot", "h2h_bookmaker_snapshot.py", "e65b0ad480f4b632b3dc33991691b3f99802f5ed"),
    ("db_writer_constants", "save_odds_snapshot.py", "db8b678e397260d177dfdaadb9b845eefe81da33"),
    ("fixture_identity", "fixture_identity.py", "004ed0c208a89d271e5559f4a80c144ff99f156e"),
    ("serie_a_runtime_config", "serie_a_runtime_config.py", "305472ca129459bda69a55a1c1c9501b3aea7b51"),
    ("league_runtime_config", "league_runtime_config.py", "2bf99d6f80552021affff3a16c74019e3e78f633"),
    ("league_config", "league_config.py", "905acd00503b498385230baefe23ed14ffe1b5f2"),
    ("database_client", "database.py", "14826fdb0e9743713e856f4e66769bf24d4e602e"),
    ("environment_config", "config.py", "eed3789e3114ec1c9a83449f457df687352d2819"),
    ("odds_api_budget_guard", "odds_api_budget_guard.py", "34dfc4758af6e624621ff02af1b1348a4e2eace9"),
    ("multi_market_policy", "multi_market_policy.py", "b34f3e72c59185add4c3c06d90abb72a65a1c9ef"),
)
_ORIGINAL_FORWARD_INTERNAL_AUTHORITY = object()


def _quote_row_sha256(row: dict) -> str:
    if not isinstance(row, dict):
        raise ValueError("saved quote row must be an object before hashing")
    return _immutable_quote_row_sha256(row)


def _require_original_forward_internal_authority(authorization: object | None) -> None:
    if authorization is not _ORIGINAL_FORWARD_INTERNAL_AUTHORITY:
        raise PermissionError(
            "unchecked original-forward helper is internal; use guarded public entrypoint"
        )


def require_v2_forward_access() -> dict:
    """Require the explicit workflow hold AND current provider/private-storage clearance."""
    allowed = os.environ.get(LIVE_ACCESS_FLAG, "false")
    if not isinstance(allowed, str) or allowed.strip().lower() != "true":
        raise PermissionError(
            "original V2 source/quote access is held; "
            "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=true is required"
        )
    return require_v2_workflow_access()


def _read_bounded_github_metadata_body(response: Any) -> bytes:
    """Read GitHub JSON metadata with a strict decoded-body and length bound."""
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


def _github_json(url: str, *, token: str, get=requests.get) -> dict:
    if not token:
        raise ValueError("GitHub Actions read token missing")
    if not url.startswith(GITHUB_API + "/"):
        raise ValueError("external GitHub repository URL forbidden")
    response = get(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "Accept-Encoding": "identity",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=30, allow_redirects=False, stream=True)
    try:
        status_code = getattr(response, "status_code", None)
        response_url = getattr(response, "url", None)
        history = getattr(response, "history", None)
        if (
            type(status_code) is not int
            or status_code != 200
            or response_url != url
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
            raise ValueError("unexpected GitHub artifact response")
        return data
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            close()


def discover_archives(*, token: str, get=requests.get) -> list[dict]:
    """Discover only a complete, bounded GitHub catalog of original V2 source archives."""
    require_v2_forward_access()
    out = []
    catalog_ids = set()
    page_size = 100
    max_pages = 3
    expected_total = None
    for page in range(1, max_pages + 1):
        url = (
            f"{GITHUB_API}/actions/artifacts?name={ARTIFACT_NAME}"
            f"&per_page={page_size}&page={page}"
        )
        data = _github_json(url, token=token, get=get)
        items, total_count, has_more = validate_artifact_catalog_page(
            data,
            page=page,
            page_size=page_size,
            max_pages=max_pages,
            expected_total=expected_total,
            label="original V2 source artifact",
        )
        expected_total = total_count
        for item in items:
            if not isinstance(item, dict):
                raise ValueError("malformed GitHub artifact item")
            artifact_id = item.get("id")
            if (
                type(artifact_id) is not int
                or artifact_id <= 0
                or artifact_id in catalog_ids
            ):
                raise ValueError("malformed or duplicate GitHub artifact catalog id")
            catalog_ids.add(artifact_id)
            if item.get("name") != ARTIFACT_NAME or item.get("expired") is True:
                continue
            flow = item.get("workflow_run")
            if not isinstance(flow, dict) or flow.get("head_branch") != "main":
                continue
            run_id = flow.get("id")
            head_sha = flow.get("head_sha")
            if (
                type(run_id) is not int
                or run_id <= 0
                or not isinstance(head_sha, str)
                or not re.fullmatch(r"[0-9a-f]{40}", head_sha)
            ):
                raise ValueError("source artifact missing GitHub parent run identity")
            digest = item.get("digest")
            if not isinstance(digest, str) or not re.fullmatch(r"sha256:[0-9a-f]{64}", digest):
                raise ValueError("missing GitHub source archive SHA256 digest")
            created = parse_utc(item["created_at"])
            out.append({
                "artifact_id": artifact_id,
                "run_id": run_id,
                "head_sha": head_sha,
                "created_at": created,
                "sha256": digest.removeprefix("sha256:"),
            })
        if not has_more:
            break
        if page == max_pages:
            raise ValueError("GitHub source artifact pagination exceeded its safety bound")
    return sorted(out, key=lambda x: (x["created_at"], x["artifact_id"]), reverse=True)

def discover_quote_capture_runs(*, token: str, get=requests.get) -> list[dict]:
    """Authenticate successful manual quote-collector jobs and their exact code blobs.

    This reads GitHub run/job metadata only. It never dispatches the paid collector.
    """
    require_v2_forward_access()
    url = (
        f"{GITHUB_API}/actions/workflows/"
        f"{QUOTE_CAPTURE_WORKFLOW_FILE}/runs?per_page=100"
    )
    data = _github_json(url, token=token, get=get)
    items = data.get("workflow_runs")
    total_count = data.get("total_count")
    if (
        not isinstance(items, list)
        or type(total_count) is not int
        or total_count != len(items)
    ):
        raise ValueError("GitHub quote workflow run list is malformed or truncated")

    out = []
    seen_ids = set()
    component_cache: dict[str, dict[str, str]] = {}
    components = QUOTE_CAPTURE_COMPONENTS
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("malformed GitHub quote workflow run")
        if (
            item.get("path") != QUOTE_CAPTURE_WORKFLOW_PATH
            or item.get("name") != QUOTE_CAPTURE_WORKFLOW_NAME
        ):
            raise ValueError("quote capture workflow identity mismatch")
        if item.get("head_branch") != "main" or item.get("event") != "workflow_dispatch":
            continue
        if item.get("status") != "completed" or item.get("conclusion") != "success":
            continue

        run_id = item.get("id")
        head_sha = item.get("head_sha")
        run_attempt = item.get("run_attempt")
        if (
            type(run_id) is not int or run_id <= 0 or run_id in seen_ids
            or type(run_attempt) is not int or run_attempt <= 0
            or not isinstance(head_sha, str)
            or not re.fullmatch(r"[0-9a-f]{40}", head_sha)
        ):
            raise ValueError("successful quote capture run lacks unique id, attempt, or main SHA")
        seen_ids.add(run_id)

        run_created = parse_utc(item["created_at"])
        run_started = parse_utc(item["run_started_at"])
        if not run_created <= run_started:
            raise ValueError("quote capture workflow run timestamps are not ordered")

        jobs_url = f"{GITHUB_API}/actions/runs/{run_id}/jobs?per_page=100"
        jobs_data = _github_json(jobs_url, token=token, get=get)
        jobs = jobs_data.get("jobs")
        job_count = jobs_data.get("total_count")
        if (
            not isinstance(jobs, list)
            or type(job_count) is not int
            or job_count != len(jobs)
        ):
            raise ValueError("quote capture job list is malformed or truncated")
        if len(jobs) != 1 or not isinstance(jobs[0], dict):
            raise ValueError("quote capture workflow must contain exactly one snapshot job")
        job = jobs[0]
        if (
            job.get("name") != QUOTE_CAPTURE_JOB_NAME
            or job.get("workflow_name") != QUOTE_CAPTURE_WORKFLOW_NAME
            or job.get("run_id") != run_id
            or job.get("run_attempt") != run_attempt
            or job.get("head_branch") != "main"
            or job.get("head_sha") != head_sha
        ):
            raise ValueError("quote capture snapshot job identity mismatch")
        if job.get("status") != "completed":
            raise ValueError("quote capture snapshot job did not complete")
        if job.get("conclusion") != "success":
            # A default-denied manual dispatch may complete with its paid job
            # skipped. That is not a collector run; ignore it without reading
            # component blobs or saved quote rows.
            continue
        job_id = job.get("id")
        if type(job_id) is not int or job_id <= 0:
            raise ValueError("quote capture snapshot job has an invalid id")

        job_created = parse_utc(job["created_at"])
        job_started = parse_utc(job["started_at"])
        job_completed = parse_utc(job["completed_at"])
        if not (
            run_created <= job_created <= job_started
            and run_started <= job_started < job_completed
        ):
            raise ValueError("quote capture snapshot job timestamps are not strictly ordered")

        blobs = component_cache.get(head_sha)
        if blobs is None:
            candidate_blobs = {}
            pinned_revision = True
            for label, component_path, expected_sha in components:
                component_url = (
                    f"{GITHUB_API}/contents/{component_path}?ref={head_sha}"
                )
                blob = _github_json(component_url, token=token, get=get)
                if (
                    not isinstance(blob, dict)
                    or blob.get("path") != component_path
                    or blob.get("type") != "file"
                    or not isinstance(blob.get("sha"), str)
                    or not re.fullmatch(r"[0-9a-f]{40}", blob["sha"])
                ):
                    raise ValueError(
                        f"quote capture {label} blob metadata is malformed"
                    )
                if blob["sha"] != expected_sha:
                    # A valid historical main run can predate the pinned collector
                    # revision. It is not eligible, but must not prevent discovery
                    # of a later successful run whose full code closure is pinned.
                    pinned_revision = False
                    break
                candidate_blobs[label] = blob["sha"]
            if not pinned_revision:
                continue
            blobs = candidate_blobs
            component_cache[head_sha] = blobs

        artifacts_url = f"{GITHUB_API}/actions/runs/{run_id}/artifacts?per_page=100"
        artifacts_data = _github_json(artifacts_url, token=token, get=get)
        artifacts = artifacts_data.get("artifacts")
        artifact_count = artifacts_data.get("total_count")
        if (
            not isinstance(artifacts, list)
            or type(artifact_count) is not int
            or artifact_count != len(artifacts)
            or any(not isinstance(artifact, dict) for artifact in artifacts)
        ):
            raise ValueError("quote receipt artifact catalog is malformed or truncated")
        receipt_artifacts = [
            artifact for artifact in artifacts
            if isinstance(artifact, dict) and artifact.get("name") == QUOTE_RECEIPT_ARTIFACT_NAME
        ]
        # Historical collector runs predate the immutable receipt and are not
        # eligible. They are ignored without reading any saved quote rows.
        if not receipt_artifacts:
            continue
        if len(receipt_artifacts) != 1:
            raise ValueError("quote collector run must contain exactly one immutable receipt artifact")
        receipt_artifact = receipt_artifacts[0]
        receipt_artifact_id = receipt_artifact.get("id")
        receipt_size = receipt_artifact.get("size_in_bytes")
        receipt_digest = receipt_artifact.get("digest")
        receipt_created = parse_utc(receipt_artifact["created_at"])
        if (
            type(receipt_artifact_id) is not int or receipt_artifact_id <= 0
            or type(receipt_size) is not int or not 0 < receipt_size <= MAX_QUOTE_RECEIPT_ARCHIVE_BYTES
            or receipt_artifact.get("expired") is not False
            or not isinstance(receipt_digest, str)
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", receipt_digest)
        ):
            raise ValueError("quote collector receipt artifact metadata is invalid")
        if not job_started < receipt_created <= job_completed:
            raise ValueError("quote receipt artifact was not created inside the collector job")

        out.append({
            "run_id": run_id,
            "run_attempt": run_attempt,
            "head_sha": head_sha,
            "workflow_path": QUOTE_CAPTURE_WORKFLOW_PATH,
            "workflow_name": QUOTE_CAPTURE_WORKFLOW_NAME,
            "workflow_blob_sha1": blobs["workflow"],
            "wrapper_script_path": QUOTE_CAPTURE_WRAPPER_SCRIPT_PATH,
            "wrapper_script_blob_sha1": blobs["wrapper"],
            "writer_script_path": QUOTE_CAPTURE_WRITER_SCRIPT_PATH,
            "writer_script_blob_sha1": blobs["writer"],
            "component_blob_sha1": dict(blobs),
            "receipt_artifact_id": receipt_artifact_id,
            "receipt_artifact_digest": receipt_digest,
            "receipt_artifact_size": receipt_size,
            "receipt_artifact_created_at": receipt_created,
            "head_branch": "main",
            "event": "workflow_dispatch",
            "status": "completed",
            "conclusion": "success",
            "run_created_at": run_created,
            "run_started_at": run_started,
            "job_id": job_id,
            "job_name": QUOTE_CAPTURE_JOB_NAME,
            "job_run_attempt": run_attempt,
            "job_head_sha": head_sha,
            "job_created_at": job_created,
            "job_started_at": job_started,
            "job_completed_at": job_completed,
        })
    return sorted(
        out,
        key=lambda item: (item["job_started_at"], item["run_id"], item["job_id"]),
        reverse=True,
    )


def verify_source_run(archive: dict, *, quote_time: datetime,
                      token: str, get=requests.get) -> dict:
    """Authenticate the exact source-producing job and frozen source components.

    A workflow-level updated_at is not the source job's completion boundary.
    The archive must be created inside the unique successful free-diagnostic
    job, and that exact job must finish strictly before the saved quote.
    """
    require_v2_forward_access()
    if (not isinstance(quote_time, datetime)
            or quote_time.tzinfo is None or quote_time.utcoffset() is None):
        raise ValueError("source quote time must be timezone-aware")
    run_id = archive.get("run_id")
    head_sha = archive.get("head_sha")
    if type(run_id) is not int or run_id <= 0:
        raise ValueError("source archive is missing a parent GitHub run")
    if not isinstance(head_sha, str) or not re.fullmatch(r"[0-9a-f]{40}", head_sha):
        raise ValueError("source archive has an invalid parent commit SHA")

    run = _github_json(f"{GITHUB_API}/actions/runs/{run_id}", token=token, get=get)
    if (run.get("id") != run_id
            or run.get("path") != SOURCE_WORKFLOW_PATH
            or run.get("name") != SOURCE_CAPTURE_WORKFLOW_NAME
            or run.get("head_branch") != "main"
            or run.get("head_sha") != head_sha
            or run.get("status") != "completed"
            or run.get("conclusion") != "success"
            or run.get("event") not in ("push", "schedule", "workflow_dispatch")):
        raise ValueError("source artifact parent run is not the verified original V2 collector")

    run_attempt = run.get("run_attempt")
    if type(run_attempt) is not int or run_attempt <= 0:
        raise ValueError("source workflow run has an invalid attempt")
    try:
        run_created = parse_utc(run["created_at"])
        run_started = parse_utc(run["run_started_at"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("source workflow run timestamps are missing or invalid") from exc
    if run_created > run_started:
        raise ValueError("source workflow run timestamps are not ordered")

    jobs_url = f"{GITHUB_API}/actions/runs/{run_id}/jobs?per_page=100"
    jobs_data = _github_json(jobs_url, token=token, get=get)
    jobs = jobs_data.get("jobs")
    total_count = jobs_data.get("total_count")
    if (not isinstance(jobs, list) or type(total_count) is not int
            or total_count != len(jobs)):
        raise ValueError("source workflow job list is malformed or truncated")
    if len(jobs) != 1 or not isinstance(jobs[0], dict):
        raise ValueError("source workflow must contain exactly one free-diagnostic job")
    job = jobs[0]
    if (job.get("name") != SOURCE_CAPTURE_JOB_NAME
            or job.get("workflow_name") != SOURCE_CAPTURE_WORKFLOW_NAME
            or job.get("run_id") != run_id
            or job.get("run_attempt") != run_attempt
            or job.get("head_branch") != "main"
            or job.get("head_sha") != head_sha):
        raise ValueError("source workflow free-diagnostic job identity mismatch")
    if job.get("status") != "completed" or job.get("conclusion") != "success":
        raise ValueError("source workflow lacks a successful free-diagnostic job")
    job_id = job.get("id")
    if type(job_id) is not int or job_id <= 0:
        raise ValueError("source workflow free-diagnostic job has an invalid id")
    try:
        job_created = parse_utc(job["created_at"])
        job_started = parse_utc(job["started_at"])
        job_completed = parse_utc(job["completed_at"])
    except (KeyError, TypeError, ValueError) as exc:
        raise ValueError("source workflow job timestamps are missing or invalid") from exc
    if not (run_created <= job_created <= job_started
            and run_started <= job_started < job_completed):
        raise ValueError("source workflow job timestamps are not strictly ordered")

    artifact_created = archive.get("created_at")
    if (not isinstance(artifact_created, datetime)
            or artifact_created.tzinfo is None
            or artifact_created.utcoffset() is None):
        raise ValueError("source archive artifact creation time must be timezone-aware")
    if not job_started < artifact_created <= job_completed:
        raise ValueError("source archive artifact was not created inside its verified source job")
    if not job_completed < quote_time:
        raise ValueError("source workflow job was not successfully finished before quote")

    workflow_url = f"{GITHUB_API}/contents/{SOURCE_WORKFLOW_PATH}?ref={head_sha}"
    workflow_blob = _github_json(workflow_url, token=token, get=get)
    if (workflow_blob.get("path") != SOURCE_WORKFLOW_PATH
            or workflow_blob.get("type") != "file"
            or workflow_blob.get("sha") != EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1):
        raise ValueError("source workflow YAML blob does not match frozen original V2 provenance")

    script_url = f"{GITHUB_API}/contents/{SOURCE_CAPTURE_SCRIPT_PATH}?ref={head_sha}"
    script_blob = _github_json(script_url, token=token, get=get)
    if (script_blob.get("path") != SOURCE_CAPTURE_SCRIPT_PATH
            or script_blob.get("type") != "file"
            or script_blob.get("sha") != EXPECTED_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1):
        raise ValueError("source capture script blob does not match frozen original V2 provenance")

    return {
        "run_id": run_id,
        "run_head_sha": head_sha,
        "workflow_path": SOURCE_WORKFLOW_PATH,
        "workflow_name": SOURCE_CAPTURE_WORKFLOW_NAME,
        "source_workflow_blob_sha1": workflow_blob["sha"],
        "source_capture_script_path": SOURCE_CAPTURE_SCRIPT_PATH,
        "source_capture_script_blob_sha1": script_blob["sha"],
        "run_attempt": run_attempt,
        "source_job_id": job_id,
        "source_job_name": SOURCE_CAPTURE_JOB_NAME,
        "source_job_run_attempt": run_attempt,
        "source_job_head_sha": head_sha,
        "source_job_started_at_utc": job_started.isoformat(),
        "source_job_completed_at_utc": job_completed.isoformat(),
        "source_artifact_created_at_utc": artifact_created.isoformat(),
        # Downstream source-before-quote checks use the exact source job
        # completion, not the broader workflow updated_at timestamp.
        "run_completed_at_utc": job_completed.isoformat(),
    }

def _validated_artifact_download_location(location: Any) -> str:
    """Accept only GitHub Actions' HTTPS Azure artifact-download redirect."""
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


def get_archive(artifact_id: int, *, token: str, get=requests.get) -> bytes:
    require_v2_forward_access()
    if type(artifact_id) is not int or artifact_id <= 0:
        raise ValueError("invalid GitHub artifact id")
    if not token:
        raise ValueError("GitHub token required")
    url = f"{GITHUB_API}/actions/artifacts/{artifact_id}/zip"

    # GitHub's API redirect carries a short-lived signed URL. Do not follow it
    # while the GitHub bearer token is attached; validate and fetch it separately.
    response = get(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=90, allow_redirects=False)
    try:
        response.raise_for_status()
        if (
            getattr(response, "status_code", None) != 302
            or getattr(response, "url", None) != url
            or getattr(response, "history", ())
        ):
            raise ValueError("GitHub artifact API must return one un-followed HTTP 302")
        location = _validated_artifact_download_location(
            getattr(response, "headers", {}).get("Location")
        )
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            close()

    # The signed URL is untrusted. Never buffer .content: cap both the declared
    # size and actual streamed bytes, and never forward GitHub API headers.
    download = get(location, timeout=90, allow_redirects=False, stream=True)
    try:
        download.raise_for_status()
        if (
            getattr(download, "status_code", None) != 200
            or getattr(download, "url", None) != location
            or getattr(download, "history", ())
        ):
            raise ValueError("GitHub artifact storage must return one un-followed HTTP 200")
        headers = getattr(download, "headers", {})
        if not hasattr(headers, "get"):
            raise ValueError("GitHub artifact response headers are malformed")
        declared_length = headers.get("Content-Length")
        expected_bytes = None
        if declared_length is not None:
            if (
                not isinstance(declared_length, str)
                or not re.fullmatch(r"[0-9]+", declared_length.strip())
            ):
                raise ValueError("invalid GitHub artifact Content-Length")
            expected_bytes = int(declared_length.strip())
            if expected_bytes <= 0:
                raise ValueError("missing or empty source archive")
            if expected_bytes > MAX_ZIP_BYTES:
                raise ValueError("oversized source archive")

        chunks = []
        total_bytes = 0
        iterator = getattr(download, "iter_content", None)
        if not callable(iterator):
            raise ValueError("GitHub artifact response does not support bounded streaming")
        for chunk in iterator(chunk_size=64 * 1024):
            if not chunk:
                continue
            if not isinstance(chunk, bytes):
                raise ValueError("GitHub artifact stream returned non-bytes")
            total_bytes += len(chunk)
            if total_bytes > MAX_ZIP_BYTES:
                raise ValueError("oversized source archive")
            chunks.append(chunk)
        if total_bytes == 0:
            raise ValueError("missing or empty source archive")
        if expected_bytes is not None and total_bytes != expected_bytes:
            raise ValueError("GitHub artifact Content-Length mismatch")
        return b"".join(chunks)
    finally:
        close = getattr(download, "close", None)
        if callable(close):
            close()


def validate_forward_quote_identities(
    quotes: list[dict], *, as_of_utc: datetime
) -> list[dict]:
    """Fail closed if a provider event ID is reused for another fixture.

    Validate the complete persisted quote batch atomically before any per-quote
    feature construction, archive callback, or output write.
    """
    if not isinstance(quotes, list):
        raise ValueError("saved quote reader must return a list")
    if (
        not isinstance(as_of_utc, datetime)
        or as_of_utc.tzinfo is None
        or as_of_utc.utcoffset() is None
    ):
        raise ValueError("forward quote identity clock must be timezone-aware")
    now = as_of_utc.astimezone(timezone.utc)
    from serie_a_v2_frozen_shadow_preview import _guard_outcome_free

    event_identity_by_id = {}
    seen_observations = set()
    for quote in quotes:
        if not isinstance(quote, dict):
            raise ValueError("saved quote row must be an object")
        _guard_outcome_free(quote)
        if quote.get("league") != "SERIE_A":
            raise ValueError("forward capture accepts Serie A quotes only")
        event_id = quote.get("event_id")
        home = quote.get("home_team")
        away = quote.get("away_team")
        if not all(
            isinstance(value, str) and value.strip()
            for value in (event_id, home, away)
        ):
            raise ValueError("forward quote fixture identity is incomplete")
        event_key, home_key, away_key = event_id.strip(), home.strip(), away.strip()
        if home_key.casefold() == away_key.casefold():
            raise ValueError("identical home/away team identities")
        quote_time = parse_utc(quote["snapshot_time_utc"])
        kickoff = parse_utc(quote["commence_time_utc"])
        if quote_time > now or not quote_time < kickoff:
            raise ValueError("invalid stored quote timing")
        fixture_identity = (home_key, away_key, kickoff)
        previous_identity = event_identity_by_id.get(event_key)
        if previous_identity is not None and previous_identity != fixture_identity:
            raise ValueError("conflicting forward fixture identity for event_id")
        event_identity_by_id[event_key] = fixture_identity
        observation_key = (event_key, quote_time)
        if observation_key in seen_observations:
            raise ValueError("duplicate saved quote observation")
        seen_observations.add(observation_key)
    return quotes


def prepare_forward_capture(
    quotes: list[dict], archive_metadata: list[dict], *,
    as_of_utc: datetime, load_archive, verify_parent_run,
    write_archives_to: Path | None = None,
) -> dict:
    """Guarded public entrypoint for original V2 source-before-quote diagnostics."""
    require_v2_forward_access()
    quotes = validate_forward_quote_identities(quotes, as_of_utc=as_of_utc)
    return _prepare_forward_capture_unchecked(
        quotes, archive_metadata, as_of_utc=as_of_utc,
        load_archive=load_archive, verify_parent_run=verify_parent_run,
        write_archives_to=write_archives_to,
        _authorization=_ORIGINAL_FORWARD_INTERNAL_AUTHORITY,
    )


def _prepare_forward_capture_unchecked(
    quotes: list[dict], archive_metadata: list[dict], *,
    as_of_utc: datetime, load_archive, verify_parent_run,
    write_archives_to: Path | None = None,
    _authorization: object | None = None,
) -> dict:
    """Only score quotes with a GitHub source ZIP strictly older than the quote.

    A source-before-quote check is necessary but not sufficient for prospective
    admission: frozen incumbent, current-season form and outcome gate still
    missing. All resulting original-V2 probabilities are diagnostic only.
    """
    _require_original_forward_internal_authority(_authorization)
    if as_of_utc.tzinfo is None:
        raise ValueError("as_of_utc must be timezone-aware")
    now = as_of_utc.astimezone(timezone.utc)
    from serie_a_v2_frozen_shadow_preview import _guard_outcome_free
    if write_archives_to is not None:
        write_archives_to.mkdir(parents=True, exist_ok=True)
    rows, cache = [], {}
    verified_runs = {}
    used_archives = {}
    for q in quotes:
        _guard_outcome_free(q)
        if q.get("league") != "SERIE_A":
            raise ValueError("forward capture accepts Serie A quotes only")
        quote_time = parse_utc(q["snapshot_time_utc"])
        kickoff = parse_utc(q["commence_time_utc"])
        if quote_time > now or not quote_time < kickoff:
            raise ValueError("invalid stored quote timing")
        if "created_at" not in q:
            raise ValueError("saved quote row is missing created_at")
        created_at = parse_utc(q["created_at"])
        if not quote_time < created_at:
            raise ValueError("saved quote row persisted at or before declared snapshot time")
        if not created_at < kickoff:
            raise ValueError("saved quote row persisted at or after kickoff")
        if created_at > now:
            raise ValueError("saved quote row persisted after capture clock")
        quote_row_for_hash = {
            key: value for key, value in q.items()
            if key != "_verified_quote_capture_run"
        }
        quote_row_sha256 = _quote_row_sha256(quote_row_for_hash)
        if not now < kickoff:
            continue
        key = (q["event_id"], quote_time)
        if any((r["event_id"], r["quote_time_utc"]) == (q["event_id"], quote_time.isoformat()) for r in rows):
            raise ValueError("duplicate saved quote observation")
        record = {
            "event_id": q["event_id"],
            "quote_time_utc": quote_time.isoformat(),
            "quote_row_created_at_utc": created_at.isoformat(),
            "quote_row_timestamp_order": "snapshot_time_utc < created_at < commence_time_utc",
            "quote_row_sha256": quote_row_sha256,
            "kickoff_utc": kickoff.isoformat(),
            "status": "NO_EARLIER_SOURCE_ARCHIVE",
            "v2_preview": None,
            "eligible_for_frozen_prospective_cohort": False,
            "no_bet": True,
        }
        quote_capture_provenance = q.get("_verified_quote_capture_run")
        if quote_capture_provenance is not None:
            if not isinstance(quote_capture_provenance, dict):
                raise ValueError("verified quote capture provenance must be an object")
            if quote_capture_provenance.get("quote_row_sha256") != quote_row_sha256:
                raise ValueError("verified quote capture row SHA256 does not match the saved row")
            record["quote_capture_run_provenance"] = quote_capture_provenance
            record["quote_row_timestamp_order"] = (
                "source_parent_completed < quote_job_started < snapshot_time_utc "
                "< created_at < receipt_artifact_created_at <= quote_job_completed; "
                "created_at < commence_time_utc"
            )
        candidates = []
        for archive in archive_metadata:
            if archive["created_at"] >= quote_time:
                continue
            parent_completed_at = archive.get("verified_parent_completed_at_utc")
            if (
                parent_completed_at is not None
                and not parse_utc(parent_completed_at) < quote_time
            ):
                continue
            candidates.append(archive)
        if not candidates:
            rows.append(record)
            continue
        chosen = max(candidates, key=lambda a: (a["created_at"], a["artifact_id"]))
        artifact_id = chosen["artifact_id"]
        if artifact_id not in verified_runs:
            verified_runs[artifact_id] = verify_parent_run(chosen, quote_time)
        if not isinstance(verified_runs[artifact_id], dict) or not verified_runs[artifact_id].get("run_completed_at_utc"):
            raise ValueError("missing verified source workflow provenance")
        parent_completed = parse_utc(verified_runs[artifact_id]["run_completed_at_utc"])
        if not parent_completed < quote_time:
            raise ValueError("source workflow finished after another quote")
        record["source_parent_completed_at_utc"] = parent_completed.isoformat()
        if record.get("quote_capture_run_provenance") is not None:
            record["quote_row_timestamp_order"] = (
                "source_parent_completed < quote_job_started < snapshot_time_utc "
                "< created_at < receipt_artifact_created_at <= quote_job_completed; "
                "created_at < commence_time_utc"
            )
        else:
            record["quote_row_timestamp_order"] = (
                "source_parent_completed < snapshot_time_utc < created_at < commence_time_utc"
            )
        if artifact_id not in cache:
            raw = load_archive(artifact_id)
            if not isinstance(raw, bytes) or not raw or len(raw) > MAX_ZIP_BYTES:
                raise ValueError("archive loader returned empty or oversized bytes")
            cache[artifact_id] = raw
            if write_archives_to is not None:
                (write_archives_to / f"source_artifact_{artifact_id}.zip").write_bytes(raw)
        raw = cache[artifact_id]
        # Original offline guard validates the *full ZIP*, every CSV, time,
        # score embargo and separately retrieved GitHub digest.
        from tempfile import TemporaryDirectory
        with TemporaryDirectory() as td:
            src = Path(td) / "original_source.zip"
            src.write_bytes(raw)
            gate = verify_archive(
                src, [q], as_of_utc=now,
                github_artifact_sha256=chosen["sha256"],
                github_artifact_created_at_utc=chosen["created_at"].isoformat(),
            )
        if gate["source_archive_prequote_ready"] != 1:
            raise ValueError("source archive unexpectedly failed pre-quote gate")
        with zipfile.ZipFile(BytesIO(raw), "r") as z:
            archived_report = json.loads(_read_bounded_zip_member(
                z, ARCHIVE_REPORT, max_bytes=MAX_ARCHIVE_REPORT_BYTES
            ))
            audits = archived_report["public_source_files"]
            history = pd.concat([
                pd.read_csv(BytesIO(_read_bounded_zip_member(
                    z, SOURCE_DIR + a["archived_source_name"], max_bytes=MAX_CSV_BYTES
                )), low_memory=False)
                for a in audits
            ], ignore_index=True)
        scored = make_report([q], history, audits, as_of_utc=now, _authorization=_authorization)
        if scored["diagnostic_scored"] != 1:
            record["status"] = "STALE_QUOTE_OR_MISSING_FEATURES"
        else:
            record["status"] = "SOURCE_BEFORE_QUOTE_V2_DIAGNOSTIC_ONLY"
            record["v2_preview"] = scored["diagnostic_previews"][0]
            record["source_artifact_id"] = artifact_id
            record["source_artifact_sha256"] = chosen["sha256"]
            record["verified_source_workflow_run"] = verified_runs[artifact_id]
            used_archives[artifact_id] = chosen["sha256"]
        rows.append(record)
    return {
        "schema_version": SCHEMA_VERSION,
        "mode": "RESTORED_ORIGINAL_V2_RESEARCH_ONLY_NO_BET",
        "captured_at_utc": now.isoformat(),
        "quotes_seen": len(quotes),
        "future_quotes_checked": len(rows),
        "v2_diagnostic_previews_captured": sum(
            r["v2_preview"] is not None for r in rows),
        "blocked_no_prior_source": sum(
            r["status"] == "NO_EARLIER_SOURCE_ARCHIVE" for r in rows),
        "archived_sources_used": used_archives,
        "source_workflow_run_attestation_required": True,
        "rows": rows,
        "uses_original_frozen_v2": True,
        "independent_incumbent_asof_verified": False,
        "uses_2026_27_results": False,
        "eligible_for_frozen_prospective_cohort": False,
        "eligible_for_product_publication": False,
        "no_bet": True,
        "paid_provider_calls": 0,
        "supabase_writes": 0,
        "training_or_promotion": False,
    }


def capture_forward_with_source_preflight(
    archive_metadata: list[dict],
    *,
    as_of_utc: datetime,
    fetch_quotes,
    load_archive,
    verify_parent_run,
    quote_capture_runs: list[dict] | None = None,
    load_quote_receipt=None,
    write_archives_to: Path | None = None,
) -> dict:
    """Guarded source-first entrypoint with immutable collector-side quote receipts."""
    require_v2_forward_access()
    return _capture_forward_with_source_preflight_unchecked(
        archive_metadata,
        as_of_utc=as_of_utc,
        fetch_quotes=fetch_quotes,
        load_archive=load_archive,
        verify_parent_run=verify_parent_run,
        quote_capture_runs=[] if quote_capture_runs is None else quote_capture_runs,
        load_quote_receipt=load_quote_receipt,
        write_archives_to=write_archives_to,
        _authorization=_ORIGINAL_FORWARD_INTERNAL_AUTHORITY,
    )


def _capture_forward_with_source_preflight_unchecked(
    archive_metadata: list[dict],
    *,
    as_of_utc: datetime,
    fetch_quotes,
    load_archive,
    verify_parent_run,
    quote_capture_runs: list[dict] | None = None,
    load_quote_receipt=None,
    write_archives_to: Path | None = None,
    _authorization: object | None = None,
) -> dict:
    """Verify source job + ZIP SHA before any saved-quote read.

    A saved quote is admitted only when its snapshot and persisted row timestamps
    fall strictly inside one authenticated manual collector job that started
    after the verified source job completed. No quote workflow is dispatched.
    """
    _require_original_forward_internal_authority(_authorization)
    if quote_capture_runs is None:
        quote_capture_runs = []
    if (
        not isinstance(as_of_utc, datetime)
        or as_of_utc.tzinfo is None
        or as_of_utc.utcoffset() is None
    ):
        raise ValueError("source preflight clock must include a real UTC offset")
    if not isinstance(archive_metadata, list):
        raise ValueError("source archive metadata must be a list")
    if not isinstance(quote_capture_runs, list):
        raise ValueError("quote capture run metadata must be a list")
    if not callable(fetch_quotes) or not callable(load_archive) or not callable(verify_parent_run):
        raise ValueError("source preflight callbacks must be callable")
    if load_quote_receipt is not None and not callable(load_quote_receipt):
        raise ValueError("quote receipt loader must be callable")

    now = as_of_utc.astimezone(timezone.utc)
    candidates = []
    for archive in archive_metadata:
        if not isinstance(archive, dict):
            raise ValueError("malformed source archive metadata")
        created_at = archive.get("created_at")
        if (
            not isinstance(created_at, datetime)
            or created_at.tzinfo is None
            or created_at.utcoffset() is None
        ):
            raise ValueError("source archive metadata requires a timezone-aware created_at")
        if created_at.astimezone(timezone.utc) < now:
            candidates.append(archive)
    if not candidates:
        raise RuntimeError("no original V2 source archive before quote read")

    chosen = max(
        candidates,
        key=lambda item: (
            item["created_at"].astimezone(timezone.utc),
            item.get("artifact_id", 0),
        ),
    )
    parent = verify_parent_run(chosen, now)
    if (
        not isinstance(parent, dict)
        or parent.get("run_id") != chosen.get("run_id")
        or parent.get("run_head_sha") != chosen.get("head_sha")
        or parent.get("workflow_path") != SOURCE_WORKFLOW_PATH
        or not parent.get("run_completed_at_utc")
    ):
        raise ValueError("source parent workflow identity mismatch before quote read")
    parent_completed = parse_utc(parent["run_completed_at_utc"])
    source_created = chosen["created_at"].astimezone(timezone.utc)
    if not source_created <= parent_completed < now:
        raise ValueError("source parent completion and artifact creation clocks conflict")

    verified_quote_runs = []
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
        if type(run.get("run_id")) is not int or run["run_id"] <= 0:
            raise ValueError("quote capture run has an invalid id")
        if type(run.get("run_attempt")) is not int or run["run_attempt"] <= 0:
            raise ValueError("quote capture run has an invalid attempt")
        if not isinstance(run.get("head_sha"), str) or not re.fullmatch(r"[0-9a-f]{40}", run["head_sha"]):
            raise ValueError("quote capture run has an invalid main SHA")
        if run.get("workflow_blob_sha1") != EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1:
            raise ValueError("quote capture workflow YAML blob does not match frozen original V2 provenance")
        if (
            run.get("wrapper_script_path") != QUOTE_CAPTURE_WRAPPER_SCRIPT_PATH
            or run.get("wrapper_script_blob_sha1") != EXPECTED_QUOTE_CAPTURE_WRAPPER_SCRIPT_BLOB_SHA1
            or run.get("writer_script_path") != QUOTE_CAPTURE_WRITER_SCRIPT_PATH
            or run.get("writer_script_blob_sha1") != EXPECTED_QUOTE_CAPTURE_WRITER_SCRIPT_BLOB_SHA1
        ):
            raise ValueError("quote capture script blobs do not match frozen original V2 provenance")
        if (
            type(run.get("job_id")) is not int or run["job_id"] <= 0
            or run.get("job_name") != QUOTE_CAPTURE_JOB_NAME
            or run.get("job_run_attempt") != run["run_attempt"]
            or run.get("job_head_sha") != run["head_sha"]
        ):
            raise ValueError("quote capture snapshot job identity mismatch")
        created = run.get("run_created_at")
        started = run.get("run_started_at")
        job_created = run.get("job_created_at")
        job_started = run.get("job_started_at")
        job_completed = run.get("job_completed_at")
        times = (created, started, job_created, job_started, job_completed)
        if any(
            not isinstance(value, datetime)
            or value.tzinfo is None
            or value.utcoffset() is None
            for value in times
        ):
            raise ValueError("quote capture workflow/job timestamps must be timezone-aware")
        if not (
            created <= started
            and created <= job_created <= job_started
            and started <= job_started < job_completed
        ):
            raise ValueError("quote capture workflow/job timestamps are not strictly ordered")
        if job_completed > now:
            raise ValueError("quote capture snapshot job completed after the forward capture clock")
        receipt_artifact_id = run.get("receipt_artifact_id")
        receipt_digest = run.get("receipt_artifact_digest")
        receipt_size = run.get("receipt_artifact_size")
        receipt_created = run.get("receipt_artifact_created_at")
        if (
            type(receipt_artifact_id) is not int or receipt_artifact_id <= 0
            or not isinstance(receipt_digest, str)
            or not re.fullmatch(r"sha256:[0-9a-f]{64}", receipt_digest)
            or type(receipt_size) is not int
            or not 0 < receipt_size <= MAX_QUOTE_RECEIPT_ARCHIVE_BYTES
            or not isinstance(receipt_created, datetime)
            or receipt_created.tzinfo is None or receipt_created.utcoffset() is None
        ):
            raise ValueError("quote collector run lacks authenticated immutable receipt metadata")
        if not job_started < receipt_created <= job_completed:
            raise ValueError("quote receipt artifact timestamps are outside the collector job")
        if parent_completed < job_started:
            verified_quote_runs.append(run)

    artifact_id = chosen.get("artifact_id")
    if type(artifact_id) is not int or artifact_id <= 0:
        raise ValueError("source archive artifact id is invalid")
    raw = load_archive(artifact_id)
    if not isinstance(raw, bytes) or not raw or len(raw) > MAX_ZIP_BYTES:
        raise ValueError("source archive loader returned empty or oversized bytes")
    with TemporaryDirectory() as temporary_directory:
        archive_path = Path(temporary_directory) / "original-v2-source.zip"
        archive_path.write_bytes(raw)
        proof = verify_archive(
            archive_path,
            [],
            as_of_utc=now,
            github_artifact_sha256=chosen.get("sha256"),
            github_artifact_created_at_utc=source_created.isoformat(),
        )
    if (
        not isinstance(proof, dict)
        or proof.get("github_digest_matched") is not True
        or proof.get("archived_csv_count") != 10
        or type(proof.get("historical_match_rows")) is not int
        or proof.get("historical_match_rows", 0) <= 0
        or proof.get("original_candidate_sha256") != FROZEN_SHA
        or proof.get("quotes_checked") != 0
        or proof.get("eligible_for_frozen_prospective_cohort") is not False
        or proof.get("no_bet") is not True
    ):
        raise ValueError("original V2 source archive preflight is incomplete")

    # Download and verify the collector-side receipt only after the independent
    # source job and source ZIP digest have passed. Supabase quote rows remain unread.
    receipt_rows_by_run = {}
    receipt_sha_by_run = {}
    for run in verified_quote_runs:
        if load_quote_receipt is not None:
            receipt_bytes = load_quote_receipt(run)
        else:
            receipt_bytes = run.get("_receipt_archive_bytes")
        verified_receipt = verify_quote_receipt_archive(
            receipt_bytes,
            artifact_digest=run["receipt_artifact_digest"],
            expected_run_id=run["run_id"],
            expected_run_attempt=run["run_attempt"],
            expected_head_sha=run["head_sha"],
            artifact_created_at=run["receipt_artifact_created_at"],
            job_started_at=run["job_started_at"],
            job_completed_at=run["job_completed_at"],
            source_parent_completed_at=parent_completed,
        )
        receipt_rows_by_run[run["run_id"]] = verified_receipt["rows_by_key"]
        receipt_sha_by_run[run["run_id"]] = verified_receipt["receipt_sha256"]
        run["_verified_receipt_row_count"] = verified_receipt["row_count"]

    verified_archive = {
        **chosen,
        "verified_parent_completed_at_utc": parent_completed.isoformat(),
    }
    quote_read_skipped = not bool(verified_quote_runs)
    quotes = [] if quote_read_skipped else fetch_quotes()
    quotes = validate_forward_quote_identities(quotes, as_of_utc=now)

    from serie_a_v2_frozen_shadow_preview import _guard_outcome_free
    admitted_quotes = []
    blocked_quote_rows = []
    for quote_row in quotes:
        if not isinstance(quote_row, dict):
            raise ValueError("saved quote row must be an object")
        _guard_outcome_free(quote_row)
        quote_time = parse_utc(quote_row["snapshot_time_utc"])
        persisted_at = parse_utc(quote_row["created_at"])
        kickoff = parse_utc(quote_row["commence_time_utc"])
        matches = [
            run for run in verified_quote_runs
            if run["job_started_at"] < quote_time < persisted_at < run["job_completed_at"]
        ]
        if len(matches) > 1:
            raise ValueError("saved quote matches multiple successful Serie A collector runs")
        if not matches:
            blocked_quote_rows.append({
                "event_id": quote_row.get("event_id"),
                "quote_time_utc": quote_time.isoformat(),
                "quote_row_created_at_utc": persisted_at.isoformat(),
                "kickoff_utc": kickoff.isoformat(),
                "status": "NO_VERIFIED_QUOTE_CAPTURE_RUN",
            })
            continue
        run = matches[0]
        try:
            receipt_entry = verify_saved_quote_row(
                quote_row, receipt_rows_by_run[run["run_id"]]
            )
        except ValueError:
            blocked_quote_rows.append({
                "event_id": quote_row.get("event_id"),
                "quote_time_utc": quote_time.isoformat(),
                "quote_row_created_at_utc": persisted_at.isoformat(),
                "kickoff_utc": kickoff.isoformat(),
                "status": "QUOTE_ROW_NOT_MATCHED_TO_IMMUTABLE_RECEIPT",
            })
            continue
        row_sha256 = _quote_row_sha256(quote_row)
        provenance = {
            "run_id": run["run_id"],
            "run_attempt": run["run_attempt"],
            "run_head_sha": run["head_sha"],
            "workflow_path": run["workflow_path"],
            "workflow_blob_sha1": run["workflow_blob_sha1"],
            "wrapper_script_path": run["wrapper_script_path"],
            "wrapper_script_blob_sha1": run["wrapper_script_blob_sha1"],
            "writer_script_path": run["writer_script_path"],
            "writer_script_blob_sha1": run["writer_script_blob_sha1"],
            "component_blob_sha1": run["component_blob_sha1"],
            "job_id": run["job_id"],
            "job_name": run["job_name"],
            "job_run_attempt": run["job_run_attempt"],
            "job_head_sha": run["job_head_sha"],
            "job_created_at_utc": run["job_created_at"].isoformat(),
            "job_started_at_utc": run["job_started_at"].isoformat(),
            "job_completed_at_utc": run["job_completed_at"].isoformat(),
            "quote_row_sha256": row_sha256,
            "receipt_artifact_id": run["receipt_artifact_id"],
            "receipt_artifact_digest": run["receipt_artifact_digest"],
            "receipt_artifact_created_at_utc": run["receipt_artifact_created_at"].isoformat(),
            "receipt_sha256": receipt_sha_by_run[run["run_id"]],
            "receipt_row_sha256": receipt_entry["row_sha256"],
        }
        admitted_quotes.append({
            **quote_row,
            "_verified_quote_capture_run": provenance,
        })

    def load_verified_archive(requested_id: int) -> bytes:
        if requested_id != artifact_id:
            raise ValueError("requested source archive was not preflight-verified")
        return raw

    def verify_parent_for_quote(archive: dict, quote_time: datetime) -> dict:
        if archive.get("artifact_id") != artifact_id:
            raise ValueError("requested source parent was not preflight-verified")
        if not parent_completed < quote_time:
            raise ValueError("source workflow finished after quote")
        return parent

    report = prepare_forward_capture(
        admitted_quotes,
        [verified_archive],
        as_of_utc=now,
        load_archive=load_verified_archive,
        verify_parent_run=verify_parent_for_quote,
        write_archives_to=write_archives_to,
    )
    report["source_preflight"] = {
        "verified": True,
        "source_artifact_id": artifact_id,
        "source_artifact_sha256": chosen["sha256"],
        "source_artifact_created_at_utc": source_created.isoformat(),
        "source_parent_run_id": parent["run_id"],
        "source_parent_completed_at_utc": parent_completed.isoformat(),
        "verified_historical_csv_count": proof["archived_csv_count"],
        "verified_historical_match_rows": proof["historical_match_rows"],
        "original_candidate_sha256": proof["original_candidate_sha256"],
        "quote_capture_run_provenance_required": True,
        "quote_capture_workflow_blob_sha1": EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1,
        "quote_capture_wrapper_script_blob_sha1": EXPECTED_QUOTE_CAPTURE_WRAPPER_SCRIPT_BLOB_SHA1,
        "quote_capture_writer_script_blob_sha1": EXPECTED_QUOTE_CAPTURE_WRITER_SCRIPT_BLOB_SHA1,
        "quote_capture_component_blob_sha1_by_run": {
            str(run["run_id"]): run["component_blob_sha1"] for run in verified_quote_runs
        },
        "quote_receipt_artifact_id_by_run": {
            str(run["run_id"]): run["receipt_artifact_id"] for run in verified_quote_runs
        },
        "quote_receipt_artifact_digest_by_run": {
            str(run["run_id"]): run["receipt_artifact_digest"] for run in verified_quote_runs
        },
        "quote_receipt_sha256_by_run": {
            str(run["run_id"]): receipt_sha_by_run[run["run_id"]] for run in verified_quote_runs
        },
        "quote_receipt_rows_verified": sum(
            run.get("_verified_receipt_row_count", 0) for run in verified_quote_runs
        ),
        "quote_capture_runs_verified_after_source": len(verified_quote_runs),
        "quote_capture_run_ids": [run["run_id"] for run in verified_quote_runs],
        "quotes_read_after_source_preflight": not quote_read_skipped,
    }
    report["quote_capture_run_provenance_required"] = True
    report["quote_capture_runs_verified_after_source"] = len(verified_quote_runs)
    report["quote_capture_run_ids"] = [run["run_id"] for run in verified_quote_runs]
    report["quote_receipt_rows_verified"] = sum(
        run.get("_verified_receipt_row_count", 0) for run in verified_quote_runs
    )
    report["quotes_read_from_supabase"] = len(quotes)
    report["quotes_blocked_without_verified_capture_run"] = len(blocked_quote_rows)
    report["blocked_quote_rows"] = blocked_quote_rows
    report["quote_read_skipped"] = quote_read_skipped
    return report



def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sources-output-dir", type=Path, required=True)
    args = parser.parse_args()
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("wrong GitHub repository scope")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("original V2 forward capture must run from main")

    # Rights and the explicit owner-controlled hold are checked before GitHub
    # metadata, source ZIP bytes, Supabase or saved quotes.
    require_v2_forward_access()
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise RuntimeError("GitHub Actions read token is required after the V2 access preflight")
    now = datetime.now(timezone.utc)
    archives = discover_archives(token=token)
    # This is read-only GitHub workflow metadata. It never dispatches the
    # manual paid collector; saved quote rows remain unread until source SHA
    # and source-job completion have passed inside the guarded preflight.
    quote_capture_runs = discover_quote_capture_runs(token=token)
    raw_cache = {}
    parent_cache = {}

    def load_cached_archive(artifact_id: int) -> bytes:
        if artifact_id not in raw_cache:
            raw_cache[artifact_id] = get_archive(artifact_id, token=token)
        return raw_cache[artifact_id]

    def verify_parent(archive: dict, quote_time: datetime) -> dict:
        artifact_id = archive["artifact_id"]
        if artifact_id not in parent_cache:
            parent_cache[artifact_id] = verify_source_run(
                archive, quote_time=quote_time, token=token
            )
        return parent_cache[artifact_id]

    def fetch_quotes():
        # Supabase is initialized only after the latest source parent and ZIP
        # have passed source-before-quote preflight.
        from database import supabase
        return fetch_saved_upcoming_serie_a_quotes(
            supabase, now=now,
            _authorization=_ORIGINAL_FORWARD_INTERNAL_AUTHORITY,
        )

    report = capture_forward_with_source_preflight(
        archives,
        as_of_utc=now,
        quote_capture_runs=quote_capture_runs,
        load_quote_receipt=lambda run: get_archive(run["receipt_artifact_id"], token=token),
        fetch_quotes=fetch_quotes,
        load_archive=load_cached_archive,
        verify_parent_run=verify_parent,
        write_archives_to=args.sources_output_dir,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({k: report[k] for k in (
        "mode", "quotes_seen", "future_quotes_checked",
        "v2_diagnostic_previews_captured", "blocked_no_prior_source",
        "quote_capture_run_provenance_required", "quote_capture_runs_verified_after_source",
        "quotes_read_from_supabase", "quotes_blocked_without_verified_capture_run",
        "eligible_for_frozen_prospective_cohort", "paid_provider_calls",
        "supabase_writes", "no_bet", "source_preflight",
    )}, sort_keys=True))


if __name__ == "__main__":
    main()
