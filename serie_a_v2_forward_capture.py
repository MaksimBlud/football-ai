"""Forward-only original Serie A V2 research preview from *older* GitHub source archives.

This is not a live betting/product model.  It reads stored odds and GitHub
Actions artifacts only. No The Odds API and no protected-season outcome reads.
All V2 shadow forecasts remain NO_BET / NOT frozen-prospective-admissible.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from tempfile import TemporaryDirectory
from io import BytesIO
import json
import os
from pathlib import Path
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
from serie_a_v2_live_diagnostic_report import make_report
from serie_a_v2_prequote_source_archive_gate import (
    ARCHIVE_REPORT, SOURCE_DIR, MAX_ZIP_BYTES, MAX_CSV_BYTES,
    MAX_ARCHIVE_REPORT_BYTES, _read_bounded_zip_member, verify_archive,
)

REPOSITORY = "MaksimBlud/football-ai"
ARTIFACT_NAME = "serie-a-v2-free-real-quote-diagnostic"
SOURCE_WORKFLOW_PATH = ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml"
GITHUB_API = f"https://api.github.com/repos/{REPOSITORY}"
SCHEMA_VERSION = "SERIE_A_ORIGINAL_V2_FORWARD_SOURCE_BEFORE_QUOTE_V1"




LIVE_ACCESS_FLAG = "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"
PROVIDER_RIGHTS_FLAG = "MARKET_ANCHOR_V2_PROVIDER_RIGHTS_CLEARED"
PRIVATE_STORAGE_FLAG = "MARKET_ANCHOR_V2_PRIVATE_STORAGE_CLEARED"


def require_v2_forward_access() -> dict:
    """Require explicit manual clearance before any external V2 source/quote I/O."""
    required = (
        LIVE_ACCESS_FLAG,
        PROVIDER_RIGHTS_FLAG,
        PRIVATE_STORAGE_FLAG,
    )
    missing = [
        name for name in required
        if os.environ.get(name, "false").strip().casefold() != "true"
    ]
    if missing:
        raise PermissionError(
            "original V2 forward access is held; explicit owner clearance is "
            "required for: " + ", ".join(missing)
        )
    return {
        "status": "EXPLICIT_MANUAL_CLEARANCE_PRESENT",
        "live_access_allowed": True,
        "provider_rights_cleared": True,
        "private_storage_cleared": True,
    }



def require_private_repository(*, token: str, get=requests.get) -> dict:
    """Fail closed before source ZIP access unless this exact repository is private."""
    require_v2_forward_access()
    if not isinstance(token, str) or not token.strip():
        raise ValueError("GitHub Actions read token missing for private-repository verification")
    response = get(GITHUB_API, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=30, allow_redirects=False)
    try:
        if (
            getattr(response, "status_code", None) != 200
            or getattr(response, "url", None) != GITHUB_API
            or getattr(response, "history", ())
        ):
            raise ValueError("GitHub repository metadata response is not exact HTTP 200")
        data = response.json()
    finally:
        close = getattr(response, "close", None)
        if callable(close):
            close()
    if not isinstance(data, dict) or data.get("full_name") != REPOSITORY:
        raise ValueError("GitHub repository metadata identity mismatch")
    if data.get("private") is not True:
        raise PermissionError(
            "original V2 source archive access requires the exact GitHub repository to be private"
        )
    return {"repository": REPOSITORY, "private": True}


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


def _github_json(url: str, *, token: str, get=requests.get) -> dict:
    require_v2_forward_access()
    if not token:
        raise ValueError("GitHub Actions read token missing")
    if not url.startswith(GITHUB_API + "/"):
        raise ValueError("external GitHub repository URL forbidden")
    r = get(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=30)
    r.raise_for_status()
    data = r.json()
    if not isinstance(data, dict):
        raise ValueError("unexpected GitHub artifact response")
    return data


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

def verify_source_run(archive: dict, *, quote_time: datetime,
                      token: str, get=requests.get) -> dict:
    require_v2_forward_access()
    """Authenticate artifact parent as our exact successful public CSV collector.

    The artifact name+main branch alone are NOT evidence that its bytes came
    from the verified source workflow. A successful parent run must also have
    finished BEFORE the saved bookmaker quote, not only before inspection.
    """
    run_id = archive["run_id"]
    if type(run_id) is not int or run_id <= 0:
        raise ValueError("source archive is missing a parent GitHub run")
    j = _github_json(f"{GITHUB_API}/actions/runs/{run_id}", token=token, get=get)
    if (j.get("id") != run_id or j.get("path") != SOURCE_WORKFLOW_PATH
            or j.get("head_branch") != "main"
            or j.get("head_sha") != archive["head_sha"]
            or j.get("status") != "completed" or j.get("conclusion") != "success"
            or j.get("event") not in ("push", "schedule", "workflow_dispatch")):
        raise ValueError("source artifact parent run is not the verified original V2 collector")
    completed = parse_utc(j["updated_at"])
    if not completed < quote_time:
        raise ValueError("source workflow was not successfully finished before quote")
    created = parse_utc(j["created_at"])
    if not created <= archive["created_at"] or not archive["created_at"] <= completed:
        raise ValueError("source workflow and archived artifact times conflict")
    return {
        "run_id": run_id,
        "run_head_sha": archive["head_sha"],
        "workflow_path": SOURCE_WORKFLOW_PATH,
        "run_completed_at_utc": completed.isoformat(),
    }



def get_archive(artifact_id: int, *, token: str, get=requests.get) -> bytes:
    require_v2_forward_access()
    if type(artifact_id) is not int or artifact_id <= 0:
        raise ValueError("invalid GitHub artifact id")
    if not token:
        raise ValueError("GitHub token required")
    # The manual private-storage flag is not proof of repository privacy.
    # Verify the exact GitHub repository before any source ZIP bytes are read.
    require_private_repository(token=token, get=get)
    url = f"{GITHUB_API}/actions/artifacts/{artifact_id}/zip"
    response = get(url, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=90, allow_redirects=False)
    try:
        if (
            getattr(response, "status_code", None) != 302
            or getattr(response, "url", url) != url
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

    # The signed storage URL is fetched separately, without the GitHub token.
    download = get(
        location,
        headers={"Accept-Encoding": "identity"},
        timeout=90,
        allow_redirects=False,
        stream=True,
    )
    try:
        if (
            getattr(download, "status_code", None) != 200
            or getattr(download, "url", location) != location
            or getattr(download, "history", ())
        ):
            raise ValueError("GitHub artifact storage must return one un-followed HTTP 200")
        headers = getattr(download, "headers", {})
        encoding = headers.get("Content-Encoding", "identity")
        if not isinstance(encoding, str) or encoding.strip().casefold() not in ("", "identity"):
            raise ValueError("GitHub artifact storage returned unexpected content encoding")
        declared_length = headers.get("Content-Length")
        if declared_length is not None:
            try:
                declared_length = int(declared_length)
            except (TypeError, ValueError) as exc:
                raise ValueError("GitHub artifact Content-Length is malformed") from exc
            if declared_length < 0 or declared_length > MAX_ZIP_BYTES:
                raise ValueError("missing or oversized source archive")
        chunks = []
        total = 0
        for chunk in download.iter_content(chunk_size=64 * 1024):
            if not chunk:
                continue
            if not isinstance(chunk, (bytes, bytearray)):
                raise ValueError("GitHub artifact storage yielded a non-byte chunk")
            total += len(chunk)
            if total > MAX_ZIP_BYTES:
                raise ValueError("missing or oversized source archive")
            chunks.append(bytes(chunk))
        if total <= 0:
            raise ValueError("missing or oversized source archive")
        if declared_length is not None and total != declared_length:
            raise ValueError("GitHub artifact Content-Length mismatch")
        return b"".join(chunks)
    finally:
        close = getattr(download, "close", None)
        if callable(close):
            close()


def capture_forward_with_source_preflight(
    archive_metadata: list[dict],
    *,
    as_of_utc: datetime,
    fetch_quotes,
    load_archive,
    verify_parent_run,
    write_archives_to: Path | None = None,
) -> dict:
    """Verify one exact source archive completely before the first quote read.

    The newest source archive is selected without fallback. Its successful
    parent run, artifact SHA, all ten frozen CSVs, historical cutoff and frozen
    candidate identity are checked before fetch_quotes is invoked. If any
    source check fails, the quote callback is never called.
    """
    require_v2_forward_access()
    if (
        not isinstance(as_of_utc, datetime)
        or as_of_utc.tzinfo is None
        or as_of_utc.utcoffset() is None
    ):
        raise ValueError("source preflight clock must include a real UTC offset")
    if not isinstance(archive_metadata, list):
        raise ValueError("source archive metadata must be a list")
    if not callable(fetch_quotes) or not callable(load_archive) or not callable(verify_parent_run):
        raise ValueError("source preflight callbacks must be callable")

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
            raise ValueError("source archive metadata requires timezone-aware created_at")
        if created_at.astimezone(timezone.utc) < now:
            candidates.append(archive)
    if not candidates:
        raise RuntimeError("no original V2 source archive before quote read")

    # Do not silently fall back to an older archive if the newest archive or
    # its parent cannot be authenticated.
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

    artifact_id = chosen.get("artifact_id")
    if type(artifact_id) is not int or artifact_id <= 0:
        raise ValueError("source archive artifact id is invalid")
    digest = chosen.get("sha256")
    if not isinstance(digest, str) or not re.fullmatch(r"[0-9a-f]{64}", digest):
        raise ValueError("source archive SHA256 is invalid")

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
            github_artifact_sha256=digest,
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

    verified_archive = {
        **chosen,
        "verified_parent_completed_at_utc": parent_completed.isoformat(),
    }

    # This is deliberately the first invocation of the saved-quote reader.
    # The server-side query must exclude every quote snapshot at or before the
    # exact successful parent-workflow completion time authenticated above.
    quotes = fetch_quotes(now, parent_completed)
    if not isinstance(quotes, list):
        raise ValueError("saved quote reader must return a list")
    for quote_row in quotes:
        if not isinstance(quote_row, dict) or "snapshot_time_utc" not in quote_row:
            raise ValueError("saved quote reader returned malformed quote metadata")
        if not parent_completed < parse_utc(quote_row["snapshot_time_utc"]):
            raise ValueError(
                "saved quote snapshot is not strictly after verified source workflow completion"
            )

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
        quotes,
        [verified_archive],
        as_of_utc=now,
        load_archive=load_verified_archive,
        verify_parent_run=verify_parent_for_quote,
        write_archives_to=write_archives_to,
    )
    report["source_preflight"] = {
        "verified": True,
        "source_artifact_id": artifact_id,
        "source_artifact_sha256": digest,
        "source_artifact_created_at_utc": source_created.isoformat(),
        "source_parent_run_id": parent["run_id"],
        "source_parent_run_sha": parent["run_head_sha"],
        "source_parent_run_completed_at_utc": parent_completed.isoformat(),
        "quote_reader_invoked_after_source_preflight": True,
        "quote_reader_as_of_utc": now.isoformat(),
        "quote_snapshot_lower_bound_utc": parent_completed.isoformat(),
        "all_returned_quote_snapshots_after_source": True,
        "quotes_read": len(quotes),
        "target_outcomes_read": False,
        "no_bet": True,
    }
    return report

def prepare_forward_capture(
    quotes: list[dict], archive_metadata: list[dict], *,
    as_of_utc: datetime, load_archive, verify_parent_run,
    write_archives_to: Path | None = None,
) -> dict:
    """Only score quotes with a GitHub source ZIP strictly older than the quote.

    A source-before-quote check is necessary but not sufficient for prospective
    admission: frozen incumbent, current-season form and outcome gate still
    missing. All resulting original-V2 probabilities are diagnostic only.
    """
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
        if "created_at" not in q:
            raise ValueError("stored quote lacks database created_at timestamp")
        created_at = parse_utc(q["created_at"])
        kickoff = parse_utc(q["commence_time_utc"])
        if quote_time > now or not quote_time < kickoff:
            raise ValueError("invalid stored quote timing")
        if not quote_time < created_at < kickoff:
            raise ValueError("stored quote is not strictly pre-match")
        if not now < kickoff:
            continue
        key = (q["event_id"], quote_time)
        if any((r["event_id"], r["quote_time_utc"]) == (q["event_id"], quote_time.isoformat()) for r in rows):
            raise ValueError("duplicate saved quote observation")
        record = {
            "event_id": q["event_id"],
            "quote_time_utc": quote_time.isoformat(),
            "kickoff_utc": kickoff.isoformat(),
            "status": "NO_EARLIER_SOURCE_ARCHIVE",
            "v2_preview": None,
            "eligible_for_frozen_prospective_cohort": False,
            "no_bet": True,
        }
        candidates = [a for a in archive_metadata if a["created_at"] < quote_time]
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
        scored = make_report([q], history, audits, as_of_utc=now)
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



def main() -> None:
    require_v2_forward_access()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--sources-output-dir", type=Path, required=True)
    args = parser.parse_args()
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("wrong GitHub repository scope")
    token = os.environ.get("GITHUB_TOKEN", "")
    now = datetime.now(timezone.utc)

    # Authenticate and download the latest source archive before constructing
    # the quote-reader callback. The callback is invoked only after the full
    # source ZIP and its successful parent run have passed the preflight.
    archives = discover_archives(token=token)

    def fetch_quotes_after_source_preflight(
        as_of_utc: datetime,
        source_created_at_utc: datetime,
    ):
        from database import supabase
        return fetch_saved_upcoming_serie_a_quotes(
            supabase,
            now=as_of_utc,
            source_after_utc=source_created_at_utc,
        )

    report = capture_forward_with_source_preflight(
        archives,
        as_of_utc=now,
        fetch_quotes=fetch_quotes_after_source_preflight,
        load_archive=lambda artifact_id: get_archive(artifact_id, token=token),
        verify_parent_run=lambda archive, before_time: verify_source_run(
            archive,
            quote_time=before_time,
            token=token,
        ),
        write_archives_to=args.sources_output_dir,
    )
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    print(json.dumps({key: report[key] for key in (
        "mode", "quotes_seen", "future_quotes_checked",
        "v2_diagnostic_previews_captured", "blocked_no_prior_source",
        "eligible_for_frozen_prospective_cohort", "paid_provider_calls",
        "supabase_writes", "no_bet",
    )}, sort_keys=True))


if __name__ == "__main__":
    main()
