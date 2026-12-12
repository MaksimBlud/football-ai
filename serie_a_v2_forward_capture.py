"""Forward-only original Serie A V2 research preview from *older* GitHub source archives.

This is not a live betting/product model.  It reads stored odds and GitHub
Actions artifacts only. No The Odds API and no protected-season outcome reads.
All V2 shadow forecasts remain NO_BET / NOT frozen-prospective-admissible.
"""
from __future__ import annotations

import argparse
import hashlib
from datetime import datetime, timezone
from io import BytesIO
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

import market_anchor_v2_direct_access as v2_access

from serie_a_v2_frozen_shadow_preview import (
    FROZEN_SHA, fetch_saved_upcoming_serie_a_quotes, parse_utc,
)
from serie_a_v2_live_diagnostic_report import make_report
from serie_a_v2_prequote_source_archive_gate import (
    ARCHIVE_REPORT, SOURCE_DIR, MAX_ZIP_BYTES, MAX_CSV_BYTES,
    MAX_ARCHIVE_REPORT_BYTES, _read_bounded_zip_member, verify_archive,
)

REPOSITORY = "MaksimBlud/football-ai"
ARTIFACT_NAME = "serie-a-v2-free-real-quote-diagnostic"
SOURCE_WORKFLOW_PATH = ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml"
EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1 = "396e282f17bb7ab0f68efee4aeb379d46109a85d"
SOURCE_CAPTURE_WORKFLOW_NAME = "Serie A V2 Free Real-Quote Diagnostic"
SOURCE_CAPTURE_JOB_NAME = "free-diagnostic"
SOURCE_CAPTURE_SCRIPT_PATH = "serie_a_v2_historical_source_capture.py"
EXPECTED_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1 = "21456b98439b3062dc852ff3a60a97eb1316a6a6"
QUOTE_CAPTURE_WORKFLOW_FILE = "serie-a-odds-snapshots.yml"
QUOTE_CAPTURE_WORKFLOW_PATH = f".github/workflows/{QUOTE_CAPTURE_WORKFLOW_FILE}"
QUOTE_CAPTURE_WORKFLOW_NAME = "Serie A Odds Snapshots"
EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1 = "ead2904052bf416472c763dca200cf77b8bdbe8d"
QUOTE_CAPTURE_JOB_NAME = "snapshot"
GITHUB_API = f"https://api.github.com/repos/{REPOSITORY}"
SCHEMA_VERSION = "SERIE_A_ORIGINAL_V2_FORWARD_SOURCE_BEFORE_QUOTE_V1"

_ORIGINAL_FORWARD_INTERNAL_AUTHORITY = object()


def _require_original_forward_internal_authority(authorization: object | None) -> None:
    if authorization is not _ORIGINAL_FORWARD_INTERNAL_AUTHORITY:
        raise PermissionError(
            "unchecked original-forward helper is internal; use guarded public entrypoint"
        )


def _quote_row_sha256(row: dict) -> str:
    """Hash the exact persisted quote row returned by the read-only ledger query.

    This is a reproducible row-content digest, not a provider signature or proof
    that the database row itself is immutable.
    """
    if not isinstance(row, dict):
        raise ValueError("saved quote row must be an object before hashing")
    try:
        canonical = json.dumps(
            row, sort_keys=True, separators=(",", ":"),
            ensure_ascii=False, allow_nan=False,
        )
    except (TypeError, ValueError) as exc:
        raise ValueError("saved quote row is not canonical JSON") from exc
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def require_v2_live_access() -> None:
    """Fail closed unless the owner explicitly clears the V2 source/quote hold."""
    allowed = os.environ.get("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "false")
    if allowed.strip().lower() != "true":
        raise PermissionError(
            "original V2 source/quote access is held; "
            "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED=true is required"
        )


def require_private_repository(*, token: str, get=requests.get) -> dict:
    """Fail closed before source/quote access unless this exact repo is private."""
    require_v2_live_access()
    if not isinstance(token, str) or not token.strip():
        raise ValueError("GitHub Actions read token missing for private-repository verification")
    url = GITHUB_API
    response = get(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=30, allow_redirects=False)
    if getattr(response, "url", None) != url:
        raise ValueError("unexpected GitHub repository metadata response URL")
    status = getattr(response, "status_code", None)
    if status != 200:
        raise ValueError(f"GitHub repository metadata request returned HTTP {status}")
    data = response.json()
    if not isinstance(data, dict) or data.get("full_name") != REPOSITORY:
        raise ValueError("GitHub repository metadata identity mismatch")
    if data.get("private") is not True:
        raise PermissionError(
            "original V2 source/quote access requires the exact GitHub repository to be private"
        )
    return {"repository": REPOSITORY, "private": True}

def require_original_forward_rights() -> dict:
    """Require separate provider source-capture and frozen-inference grants.

    Source-before-quote hashes establish integrity and chronology, not data-use
    permission. This gate runs before original-forward metadata, archive, quote,
    or feature access and deliberately keeps source and inference scopes separate.
    """
    require_v2_live_access()
    source = v2_access.require_v2_source_capture_access()
    from market_anchor_v2_source_rights import (
        require_personal_research_inference_scope,
    )
    inference = require_personal_research_inference_scope()
    return {
        "access_scope": "ORIGINAL_V2_FORWARD",
        "source_capture_rights": source,
        "frozen_inference_rights": inference,
    }


def _validated_artifact_download_location(location: Any) -> str:
    """Accept only GitHub Actions' HTTPS Azure artifact-download redirect.

    GitHub documents the artifact ZIP endpoint as a 302 redirect. The signed
    Location is a short-lived bearer URL, so it is fetched separately without
    forwarding the GitHub token or API headers. Unknown origins fail closed.
    """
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

def _github_json(url: str, *, token: str, get=requests.get) -> dict:
    require_v2_live_access()
    if not token:
        raise ValueError("GitHub Actions read token missing")
    if not url.startswith(GITHUB_API + "/"):
        raise ValueError("external GitHub repository URL forbidden")
    require_original_forward_rights()
    require_private_repository(token=token, get=get)
    r = get(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=30, allow_redirects=False)
    if (
        getattr(r, "status_code", 200) != 200
        or getattr(r, "url", url) != url
        or getattr(r, "history", ())
    ):
        raise ValueError("GitHub metadata API must return exact HTTP 200 without redirects")
    r.raise_for_status()
    data = r.json()
    if not isinstance(data, dict):
        raise ValueError("unexpected GitHub artifact response")
    return data


def discover_archives(*, token: str, get=requests.get) -> list[dict]:
    """Discover only a complete, bounded GitHub catalog of original V2 source archives."""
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
            if type(artifact_id) is not int or artifact_id <= 0 or artifact_id in catalog_ids:
                raise ValueError("malformed or duplicate GitHub artifact catalog id")
            catalog_ids.add(artifact_id)
            if item.get("name") != ARTIFACT_NAME or item.get("expired") is True:
                continue
            flow = item.get("workflow_run")
            if not isinstance(flow, dict) or flow.get("head_branch") != "main":
                continue
            run_id, head_sha = flow.get("id"), flow.get("head_sha")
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
    """Accept only successful manual main runs with one exact completed snapshot job.

    Workflow-run updated_at is not a job completion attestation. Bind each
    saved quote to the GitHub Actions job's explicit completed_at instead.
    The collector workflow currently has exactly one job named snapshot;
    schema drift, pagination truncation, or ambiguous jobs fail closed.
    """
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
    workflow_blob_cache: dict[str, str] = {}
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
            type(run_id) is not int or run_id <= 0
            or run_id in seen_ids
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
        total_count = jobs_data.get("total_count")
        if (
            not isinstance(jobs, list)
            or type(total_count) is not int
            or total_count != len(jobs)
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
        if job.get("status") != "completed" or job.get("conclusion") != "success":
            raise ValueError("successful quote workflow lacks a successful snapshot job")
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
        workflow_blob_sha1 = workflow_blob_cache.get(head_sha)
        if workflow_blob_sha1 is None:
            workflow_url = (
                f"{GITHUB_API}/contents/{QUOTE_CAPTURE_WORKFLOW_PATH}?ref={head_sha}"
            )
            workflow_blob = _github_json(workflow_url, token=token, get=get)
            if (
                not isinstance(workflow_blob, dict)
                or workflow_blob.get("path") != QUOTE_CAPTURE_WORKFLOW_PATH
                or workflow_blob.get("type") != "file"
                or workflow_blob.get("sha") != EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1
            ):
                raise ValueError(
                    "quote capture workflow YAML blob does not match frozen original V2 provenance"
                )
            workflow_blob_sha1 = workflow_blob["sha"]
            workflow_blob_cache[head_sha] = workflow_blob_sha1
        out.append({
            "run_id": run_id,
            "run_attempt": run_attempt,
            "head_sha": head_sha,
            "workflow_path": QUOTE_CAPTURE_WORKFLOW_PATH,
            "workflow_name": QUOTE_CAPTURE_WORKFLOW_NAME,
            "workflow_blob_sha1": workflow_blob_sha1,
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
    """Authenticate the exact source-producing job behind the immutable archive.

    A workflow-level updated_at is not the source job's completion boundary.
    Bind the archive to the one successful free-diagnostic job, and require
    that exact job to finish before the quote observation.
    """
    run_id = archive["run_id"]
    if type(run_id) is not int or run_id <= 0:
        raise ValueError("source archive is missing a parent GitHub run")
    j = _github_json(f"{GITHUB_API}/actions/runs/{run_id}", token=token, get=get)
    if (j.get("id") != run_id or j.get("path") != SOURCE_WORKFLOW_PATH
            or j.get("name") != SOURCE_CAPTURE_WORKFLOW_NAME
            or j.get("head_branch") != "main"
            or j.get("head_sha") != archive["head_sha"]
            or j.get("status") != "completed" or j.get("conclusion") != "success"
            or j.get("event") not in ("push", "schedule", "workflow_dispatch")):
        raise ValueError("source artifact parent run is not the verified original V2 collector")
    run_attempt = j.get("run_attempt")
    if type(run_attempt) is not int or run_attempt <= 0:
        raise ValueError("source workflow run has an invalid attempt")
    run_created = parse_utc(j["created_at"])
    run_started = parse_utc(j["run_started_at"])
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
            or job.get("head_sha") != archive["head_sha"]):
        raise ValueError("source workflow free-diagnostic job identity mismatch")
    if job.get("status") != "completed" or job.get("conclusion") != "success":
        raise ValueError("source workflow lacks a successful free-diagnostic job")
    job_id = job.get("id")
    if type(job_id) is not int or job_id <= 0:
        raise ValueError("source workflow free-diagnostic job has an invalid id")
    job_created = parse_utc(job["created_at"])
    job_started = parse_utc(job["started_at"])
    job_completed = parse_utc(job["completed_at"])
    if not (run_created <= job_created <= job_started
            and run_started <= job_started < job_completed):
        raise ValueError("source workflow job timestamps are not strictly ordered")
    artifact_created = archive.get("created_at")
    if (not hasattr(artifact_created, "tzinfo")
            or artifact_created.tzinfo is None
            or artifact_created.utcoffset() is None):
        raise ValueError("source archive artifact creation time must be timezone-aware")
    if not job_started < artifact_created <= job_completed:
        raise ValueError("source archive artifact was not created inside its verified source job")
    if not job_completed < quote_time:
        raise ValueError("source workflow job was not successfully finished before quote")

    workflow_url = f"{GITHUB_API}/contents/{SOURCE_WORKFLOW_PATH}?ref={archive['head_sha']}"
    workflow_blob = _github_json(workflow_url, token=token, get=get)
    if (workflow_blob.get("path") != SOURCE_WORKFLOW_PATH
            or workflow_blob.get("type") != "file"
            or workflow_blob.get("sha") != EXPECTED_SOURCE_WORKFLOW_BLOB_SHA1):
        raise ValueError("source workflow YAML blob does not match frozen original V2 source provenance")

    script_url = (
        GITHUB_API + "/contents/" + SOURCE_CAPTURE_SCRIPT_PATH
        + "?ref=" + archive["head_sha"]
    )
    script_blob = _github_json(script_url, token=token, get=get)
    if (script_blob.get("path") != SOURCE_CAPTURE_SCRIPT_PATH
            or script_blob.get("type") != "file"
            or script_blob.get("sha") != EXPECTED_SOURCE_CAPTURE_SCRIPT_BLOB_SHA1):
        raise ValueError("source capture script blob does not match frozen original V2 source provenance")
    return {
        "run_id": run_id,
        "run_head_sha": archive["head_sha"],
        "workflow_path": SOURCE_WORKFLOW_PATH,
        "source_workflow_blob_sha1": workflow_blob["sha"],
        "source_capture_script_path": SOURCE_CAPTURE_SCRIPT_PATH,
        "source_capture_script_blob_sha1": script_blob["sha"],
        "workflow_name": SOURCE_CAPTURE_WORKFLOW_NAME,
        "run_attempt": run_attempt,
        "source_job_id": job_id,
        "source_job_name": SOURCE_CAPTURE_JOB_NAME,
        "source_job_run_attempt": run_attempt,
        "source_job_head_sha": archive["head_sha"],
        "source_job_started_at_utc": job_started.isoformat(),
        "source_job_completed_at_utc": job_completed.isoformat(),
        # Preserve the downstream key; its value is now the exact source job
        # completion, not the broader workflow updated_at timestamp.
        "run_completed_at_utc": job_completed.isoformat(),
        "source_artifact_created_at_utc": artifact_created.isoformat(),
    }


def require_original_forward_main_context() -> None:
    """Reject direct original-source ZIP access outside the canonical repository main ref."""
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("original V2 source archive access must run in the original GitHub repository")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("original V2 source archive access must run from refs/heads/main")


def _read_bounded_artifact_body(response: Any, *, max_bytes: int) -> bytes:
    """Consume an artifact response incrementally; never buffer beyond its cap."""
    if type(max_bytes) is not int or max_bytes <= 0:
        raise ValueError("invalid artifact byte limit")
    headers = getattr(response, "headers", {}) or {}
    if not hasattr(headers, "get"):
        raise ValueError("artifact response headers are malformed")
    declared_length = headers.get("Content-Length")
    if declared_length is not None:
        token = str(declared_length).strip()
        if not token.isascii() or not token.isdecimal():
            raise ValueError("artifact response has invalid Content-Length")
        if int(token) > max_bytes:
            raise ValueError("source archive exceeds byte limit")
    iterator = getattr(response, "iter_content", None)
    if not callable(iterator):
        raise ValueError("artifact response does not support bounded streaming")
    body = bytearray()
    for chunk in iterator(chunk_size=64 * 1024):
        if not chunk:
            continue
        if not isinstance(chunk, (bytes, bytearray)):
            raise ValueError("artifact response yielded a non-byte chunk")
        if len(body) + len(chunk) > max_bytes:
            raise ValueError("source archive exceeds byte limit")
        body.extend(chunk)
    if not body:
        raise ValueError("missing or empty source archive")
    return bytes(body)


def get_archive(artifact_id: int, *, token: str, get=requests.get) -> bytes:
    require_original_forward_main_context()
    require_v2_live_access()
    if type(artifact_id) is not int or artifact_id <= 0:
        raise ValueError("invalid GitHub artifact id")
    if not token:
        raise ValueError("GitHub token required")
    # Direct callers must pass both provider-rights scopes and private storage.
    require_original_forward_rights()
    require_private_repository(token=token, get=get)
    url = f"{GITHUB_API}/actions/artifacts/{artifact_id}/zip"

    # Keep the authenticated API redirect separate from the signed storage GET.
    response = get(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=90, allow_redirects=False, stream=True)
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
        close_response = getattr(response, "close", None)
        if callable(close_response):
            close_response()

    # The signed URL is a bearer credential: do not forward GitHub headers.
    download = get(
        location, timeout=90, allow_redirects=False, stream=True
    )
    try:
        download.raise_for_status()
        if (
            getattr(download, "status_code", None) != 200
            or getattr(download, "url", None) != location
            or getattr(download, "history", ())
        ):
            raise ValueError("GitHub artifact storage must return one un-followed HTTP 200")
        return _read_bounded_artifact_body(download, max_bytes=MAX_ZIP_BYTES)
    finally:
        close_download = getattr(download, "close", None)
        if callable(close_download):
            close_download()

def validate_forward_quote_identities(quotes: list[dict], *, as_of_utc: datetime) -> list[dict]:
    """Fail closed if a provider event ID is reused for another fixture.

    This validates the complete persisted quote batch atomically. It is called
    after the source archive preflight and first quote read in the source-first
    CLI, and before per-quote processing. Direct callers get the same guard
    before any archive callback or output-directory creation.
    """
    if not isinstance(quotes, list):
        raise ValueError("saved quote reader must return a list")
    if as_of_utc.tzinfo is None or as_of_utc.utcoffset() is None:
        raise ValueError("forward quote identity clock must be timezone-aware")
    now = as_of_utc.astimezone(timezone.utc)
    from serie_a_v2_frozen_shadow_preview import _guard_outcome_free

    event_identity_by_id = {}
    seen_observations = set()
    for quote in quotes:
        _guard_outcome_free(quote)
        if quote.get("league") != "SERIE_A":
            raise ValueError("forward capture accepts Serie A quotes only")
        event_id = quote.get("event_id")
        home = quote.get("home_team")
        away = quote.get("away_team")
        if not all(isinstance(value, str) and value.strip()
                   for value in (event_id, home, away)):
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
    token: str | None = None,
    repository_get=requests.get,
) -> dict:
    """Gate direct feature/source callbacks before any archive access."""
    require_v2_live_access()
    access_token = token if token is not None else os.environ.get("GITHUB_TOKEN", "")
    require_original_forward_rights()
    require_private_repository(token=access_token, get=repository_get)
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
    if as_of_utc.tzinfo is None or as_of_utc.utcoffset() is None:
        raise ValueError("as_of_utc must have a real UTC offset")
    now = as_of_utc.astimezone(timezone.utc)
    quotes = validate_forward_quote_identities(quotes, as_of_utc=now)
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
        if not now < kickoff:
            continue
        key = (q["event_id"], quote_time)
        if any((r["event_id"], r["quote_time_utc"]) == (q["event_id"], quote_time.isoformat()) for r in rows):
            raise ValueError("duplicate saved quote observation")
        record = {
            "event_id": q["event_id"],
            "quote_time_utc": quote_time.isoformat(),
            "quote_row_created_at_utc": created_at.isoformat(),
            "kickoff_utc": kickoff.isoformat(),
            "status": "NO_EARLIER_SOURCE_ARCHIVE",
            "v2_preview": None,
            "eligible_for_frozen_prospective_cohort": False,
            "no_bet": True,
        }
        quote_capture_provenance = q.get("_verified_quote_capture_run")
        if quote_capture_provenance is not None:
            record["quote_capture_run_provenance"] = quote_capture_provenance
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
        if not parse_utc(verified_runs[artifact_id]["run_completed_at_utc"]) < quote_time:
            raise ValueError("source workflow finished after another quote")
        if artifact_id not in cache:
            raw = load_archive(artifact_id)
            if not isinstance(raw, bytes):
                raise ValueError("archive loader returned non-bytes")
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
    write_archives_to: Path | None = None,
    token: str | None = None,
    repository_get=requests.get,
) -> dict:
    """Gate direct source/quote callbacks before invoking the internal pipeline."""
    require_v2_live_access()
    access_token = token if token is not None else os.environ.get("GITHUB_TOKEN", "")
    require_original_forward_rights()
    require_private_repository(token=access_token, get=repository_get)
    return _capture_forward_with_source_preflight_unchecked(
        archive_metadata, as_of_utc=as_of_utc, fetch_quotes=fetch_quotes,
        load_archive=load_archive, verify_parent_run=verify_parent_run,
        quote_capture_runs=quote_capture_runs, write_archives_to=write_archives_to,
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
    write_archives_to: Path | None = None,
    _authorization: object | None = None,
) -> dict:
    """Internal pipeline; callers must complete rights and private preflight first.

    Only the newest source artifact is used: if it is missing or invalid, fail
    closed rather than silently falling back to older source bytes.
    """
    _require_original_forward_internal_authority(_authorization)
    if (
        not isinstance(as_of_utc, datetime)
        or as_of_utc.tzinfo is None
        or as_of_utc.utcoffset() is None
    ):
        raise ValueError("source preflight clock must be timezone-aware")
    if not isinstance(archive_metadata, list):
        raise ValueError("source archive metadata must be a list")
    if not callable(fetch_quotes) or not callable(load_archive) or not callable(verify_parent_run):
        raise ValueError("source preflight callbacks must be callable")
    if not isinstance(quote_capture_runs, list):
        raise ValueError("quote capture run metadata must be a list")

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
    if not parent_completed < now:
        raise ValueError("source parent workflow is not complete before quote read")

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
            not hasattr(value, "tzinfo") or value.tzinfo is None or value.utcoffset() is None
            for value in times
        ):
            raise ValueError("quote capture workflow/job timestamps must be timezone-aware")
        if not (
            created <= started
            and created <= job_created <= job_started
            and started <= job_started < job_completed
        ):
            raise ValueError("quote capture workflow/job timestamps are not strictly ordered")
        # Use the exact snapshot job window, not the broader workflow updated_at.
        if parent_completed < job_started:
            verified_quote_runs.append(run)

    artifact_id = chosen.get("artifact_id")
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
            github_artifact_created_at_utc=chosen["created_at"].isoformat(),
        )
    if (
        proof.get("github_digest_matched") is not True
        or proof.get("archived_csv_count") != 10
        or proof.get("historical_match_rows", 0) <= 0
        or proof.get("original_candidate_sha256") != FROZEN_SHA
        or proof.get("quotes_checked") != 0
        or proof.get("eligible_for_frozen_prospective_cohort") is not False
        or proof.get("no_bet") is not True
    ):
        raise ValueError("original V2 source archive preflight is incomplete")

    verified_archive = {
        **chosen,
        "verified_parent_completed_at_utc": parent_completed.isoformat(),
    }
    # Do not even read saved quotes unless a successful manual odds-collector run
    # began strictly after the authenticated source workflow completed.
    quote_read_skipped = not bool(verified_quote_runs)
    quotes = [] if quote_read_skipped else fetch_quotes()
    if not isinstance(quotes, list):
        raise ValueError("saved quote reader must return a list")
    # Validate the entire batch before any quote-specific admission, feature
    # construction, or output writes. Source archive preflight intentionally
    # remains before this first saved-quote read.
    quotes = validate_forward_quote_identities(quotes, as_of_utc=now)
    admitted_quotes = []
    blocked_quote_rows = []
    if quotes:
        from serie_a_v2_frozen_shadow_preview import _guard_outcome_free
        for quote_row in quotes:
            _guard_outcome_free(quote_row)
            quote_time = parse_utc(quote_row["snapshot_time_utc"])
            persisted_at = parse_utc(quote_row["created_at"])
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
                    "kickoff_utc": parse_utc(quote_row["commence_time_utc"]).isoformat(),
                    "status": "NO_VERIFIED_QUOTE_CAPTURE_RUN",
                })
                continue
            run = matches[0]
            admitted_quotes.append({
                **quote_row,
                "_verified_quote_capture_run": {
                    "run_id": run["run_id"],
                    "run_attempt": run["run_attempt"],
                    "run_head_sha": run["head_sha"],
                    "workflow_path": run["workflow_path"],
                    "workflow_blob_sha1": run["workflow_blob_sha1"],
                    "job_id": run["job_id"],
                    "job_name": run["job_name"],
                    "job_run_attempt": run["job_run_attempt"],
                    "job_head_sha": run["job_head_sha"],
                    "job_created_at_utc": run["job_created_at"].isoformat(),
                    "job_started_at_utc": run["job_started_at"].isoformat(),
                    "job_completed_at_utc": run["job_completed_at"].isoformat(),
                    "quote_row_sha256": _quote_row_sha256(quote_row),
                },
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

    report = _prepare_forward_capture_unchecked(
        admitted_quotes,
        [verified_archive],
        as_of_utc=now,
        load_archive=load_verified_archive,
        verify_parent_run=verify_parent_for_quote,
        write_archives_to=write_archives_to,
        _authorization=_ORIGINAL_FORWARD_INTERNAL_AUTHORITY,
    )
    report["source_preflight"] = {
        "verified": True,
        "source_artifact_id": artifact_id,
        "source_artifact_sha256": chosen["sha256"],
        "source_artifact_created_at_utc": chosen["created_at"].isoformat(),
        "source_parent_run_id": parent["run_id"],
        "source_parent_completed_at_utc": parent_completed.isoformat(),
        "verified_historical_csv_count": proof["archived_csv_count"],
        "verified_historical_match_rows": proof["historical_match_rows"],
        "original_candidate_sha256": proof["original_candidate_sha256"],
        "quote_capture_run_provenance_required": True,
        "quote_capture_workflow_blob_sha1": EXPECTED_QUOTE_CAPTURE_WORKFLOW_BLOB_SHA1,
        "quote_capture_runs_verified_after_source": len(verified_quote_runs),
        "quote_capture_run_ids": [run["run_id"] for run in verified_quote_runs],
        "quotes_read_after_source_preflight": not quote_read_skipped,
    }
    report["quote_capture_run_provenance_required"] = True
    report["quote_capture_runs_verified_after_source"] = len(verified_quote_runs)
    report["quote_capture_run_ids"] = [run["run_id"] for run in verified_quote_runs]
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
    require_v2_live_access()
    token = os.environ.get("GITHUB_TOKEN", "")
    if not token:
        raise RuntimeError("GitHub Actions read token is required after the V2 live-access gate")
    # Provider source-capture and inference rights are independent of archive SHA.
    require_original_forward_rights()
    require_private_repository(token=token)
    now = datetime.now(timezone.utc)
    archives = discover_archives(token=token)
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
        # Import/initialize Supabase only after parent-run and ZIP SHA preflight.
        from database import supabase
        return fetch_saved_upcoming_serie_a_quotes(
            supabase, now=now, _authorization=_ORIGINAL_FORWARD_INTERNAL_AUTHORITY
        )

    report = _capture_forward_with_source_preflight_unchecked(
        archives,
        as_of_utc=now,
        fetch_quotes=fetch_quotes,
        quote_capture_runs=quote_capture_runs,
        load_archive=load_cached_archive,
        verify_parent_run=verify_parent,
        write_archives_to=args.sources_output_dir,
        _authorization=_ORIGINAL_FORWARD_INTERNAL_AUTHORITY,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True)+"\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in (
        "mode", "quotes_seen", "future_quotes_checked",
        "v2_diagnostic_previews_captured", "blocked_no_prior_source",
        "quotes_read_from_supabase", "quotes_blocked_without_verified_capture_run",
        "quote_capture_runs_verified_after_source", "quote_capture_run_provenance_required",
        "eligible_for_frozen_prospective_cohort", "paid_provider_calls",
        "supabase_writes", "no_bet", "source_preflight",
    )}, sort_keys=True))


if __name__ == "__main__":
    main()
