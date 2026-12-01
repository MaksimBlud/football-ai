"""Source-only archive for the frozen original MARKET_ANCHOR_1X2_V2 pipeline.

This collector downloads only the ten pre-freeze historical Serie A CSVs.
It never reads saved odds, current/protected 2026/27 results, Supabase, or
model inference. Source and artifact timestamps are later authenticated by
the existing original-forward reader before any quote is processed.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile
from typing import Any, Callable
import requests

from serie_a_v2_live_diagnostic_report import (
    PUBLIC_BASE,
    REPOSITORY,
    _source_codes,
    fetch_public_history,
    require_v2_source_capture_access,
)
from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_prequote_source_archive_gate import (
    ARCHIVE_REPORT,
    MAX_CSV_BYTES,
    SOURCE_DIR,
    verify_archive,
)
from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG

SHA256_RE = re.compile(r"[0-9a-f]{64}\\Z")
SCHEMA_VERSION = "SERIE_A_ORIGINAL_V2_SOURCE_ARCHIVE_V1"


def _aware_utc(value: datetime, label: str) -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(f"{label} must have a real UTC offset")
    return value.astimezone(timezone.utc)


def _validate_source_files(source_dir: Path, audit: list[dict], *, observed_at: datetime) -> list[dict]:
    codes = list(_source_codes())
    if len(codes) != 10 or len(set(codes)) != 10:
        raise ValueError("original V2 source must contain exactly ten unique frozen historical seasons")
    current_code = SERIE_A_RUNTIME_CONFIG.finished_results_source.season_code
    if current_code in codes or any(code >= current_code for code in codes):
        raise ValueError("protected 2026/27 season cannot appear in the original historical source archive")
    if not isinstance(audit, list) or len(audit) != len(codes):
        raise ValueError("original V2 source audit is incomplete")
    by_code: dict[str, dict] = {}
    for item in audit:
        if not isinstance(item, dict):
            raise ValueError("original V2 source audit item is malformed")
        code = item.get("season_code")
        if code not in codes or code in by_code:
            raise ValueError("original V2 source audit has a protected or duplicate season")
        expected_name = f"serie_a_{code}.csv"
        expected_url = (
            f"{PUBLIC_BASE}/{code}/"
            f"{SERIE_A_RUNTIME_CONFIG.historical_source.competition_code}.csv"
        )
        if item.get("archived_source_name") != expected_name or item.get("source_url") != expected_url:
            raise ValueError("original V2 source audit URL or filename differs from the frozen source contract")
        digest = item.get("csv_sha256")
        if not isinstance(digest, str) or SHA256_RE.fullmatch(digest) is None:
            raise ValueError("original V2 source audit has an invalid CSV SHA-256")
        source_time = datetime.fromisoformat(str(item.get("source_observed_at_utc", "")).replace("Z", "+00:00"))
        source_time = _aware_utc(source_time, "source observation timestamp")
        if source_time > observed_at:
            raise ValueError("source observation timestamp is later than archive creation")
        rows = item.get("completed_source_rows")
        if type(rows) is not int or rows <= 0:
            raise ValueError("original V2 source audit has an invalid completed row count")
        path = source_dir / expected_name
        if path.is_symlink() or not path.is_file():
            raise ValueError("original V2 source CSV is missing or is a symbolic link")
        raw = path.read_bytes()
        if not raw or len(raw) > MAX_CSV_BYTES:
            raise ValueError("original V2 source CSV is empty or exceeds the frozen byte limit")
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("original V2 source CSV does not match its audited SHA-256")
        by_code[code] = {
            **item,
            "source_observed_at_utc": source_time.isoformat(),
            "csv_sha256": digest,
        }
    if set(by_code) != set(codes):
        raise ValueError("original V2 source archive does not cover the exact frozen historical seasons")
    return [by_code[code] for code in codes]


def capture_original_source_archive(
    *,
    output_dir: Path,
    report_path: Path,
    now: datetime | None = None,
    get: Callable[..., Any] = requests.get,
    history_fetch=fetch_public_history,
    clock=lambda: datetime.now(timezone.utc),
) -> dict:
    """Capture only the old-season source bytes after owner, provider, and privacy gates."""
    access = require_v2_source_capture_access()
    started_at = _aware_utc(now if now is not None else clock(), "source archive start clock")
    output_dir = Path(output_dir)
    report_path = Path(report_path)
    if output_dir.is_symlink() or report_path.is_symlink():
        raise ValueError("source archive paths cannot be symbolic links")
    if output_dir.exists():
        raise FileExistsError("original V2 source output directory must not already exist")
    if report_path.exists():
        raise FileExistsError("original V2 source report must not already exist")
    output_dir.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix=f".{output_dir.name}.staging-", dir=output_dir.parent) as tmp:
        staged = Path(tmp) / "source"
        history, raw_audit = history_fetch(get=get, capture_dir=staged)
        archived_at = _aware_utc(clock(), "source archive creation clock")
        if archived_at < started_at:
            raise ValueError("source archive creation timestamp precedes source capture start")
        if history is None or getattr(history, "empty", True):
            raise ValueError("original V2 historical source returned no rows")
        audit = _validate_source_files(staged, raw_audit, observed_at=archived_at)
        if len(history) <= 0:
            raise ValueError("original V2 historical source returned no completed historical rows")

        report = {
            "schema_version": SCHEMA_VERSION,
            "experiment_id": "MARKET_ANCHOR_1X2_V2",
            "mode": "SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET",
            "repository": REPOSITORY,
            "workflow_path": ".github/workflows/serie-a-v2-free-real-quote-diagnostic.yml",
            "git_sha": os.environ.get("GITHUB_SHA", ""),
            "workflow_run_id": os.environ.get("GITHUB_RUN_ID", ""),
            "source_archive_created_at_utc": archived_at.isoformat(),
            "frozen_candidate_sha256": FROZEN_SHA,
            "historical_season_codes": list(_source_codes()),
            "public_source_files": audit,
            "historical_match_rows": int(len(history)),
            "source_file_count": len(audit),
            "2026_27_public_results_downloaded": False,
            "protect_2026_27_prospective_outcomes": True,
            "protected_2026_27_results_read": False,
            "quotes_read": 0,
            "quotes_seen": 0,
            "forecasts_created": 0,
            "source_download_performed": True,
            "model_inference_performed": False,
            "model_refit_or_promotion": False,
            "target_outcomes_read": False,
            "target_outcomes_scored": False,
            "eligible_for_frozen_prospective_cohort": False,
            "eligible_for_product_publication": False,
            "no_bet": True,
            "paid_provider_calls": 0,
            "supabase_reads": 0,
            "supabase_writes": 0,
            "source_capture_access": {
                "scope": access.get("access_scope"),
                "provider": access.get("rights", {}).get("provider"),
                "provider_rights_status": access.get("rights", {}).get("scope_status"),
                "rights_manifest_sha256": access.get("rights", {}).get("rights_manifest_sha256"),
                "artifact_repository_private": access.get("artifact_privacy", {}).get("private"),
                "artifact_storage_policy": access.get("artifact_privacy", {}).get("storage_policy"),
            },
        }
        staged_report = Path(tmp) / ARCHIVE_REPORT
        staged_report.write_text(
            json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\\n",
            encoding="utf-8",
        )
        # Exercise the exact archive contract offline before exposing either output.
        import zipfile
        staged_zip = Path(tmp) / "verify.zip"
        with zipfile.ZipFile(staged_zip, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            for path in sorted(staged.iterdir()):
                archive.write(path, f"{SOURCE_DIR}{path.name}")
            archive.write(staged_report, ARCHIVE_REPORT)
        verified = verify_archive(staged_zip, [], as_of_utc=archived_at)
        if (
            verified.get("archived_csv_count") != 10
            or verified.get("historical_match_rows") != int(len(history))
            or verified.get("quotes_checked") != 0
            or verified.get("eligible_for_frozen_prospective_cohort") is not False
            or verified.get("no_bet") is not True
        ):
            raise ValueError("original V2 source archive failed its independent old-season-only verification")
        os.replace(staged, output_dir)
        report_path.write_text(
            json.dumps(report, indent=2, ensure_ascii=False, sort_keys=True) + "\\n",
            encoding="utf-8",
        )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--report-output", type=Path, required=True)
    args = parser.parse_args()
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("original V2 source capture must run in the original GitHub repository")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("original V2 source capture must run from main")
    report = capture_original_source_archive(
        output_dir=args.output_dir,
        report_path=args.report_output,
        now=datetime.now(timezone.utc),
    )
    print(json.dumps({
        "mode": report["mode"],
        "source_file_count": report["source_file_count"],
        "historical_match_rows": report["historical_match_rows"],
        "candidate_sha256": report["frozen_candidate_sha256"],
        "protected_2026_27_results_read": report["protected_2026_27_results_read"],
        "quotes_read": report["quotes_read"],
        "forecasts_created": report["forecasts_created"],
        "paid_provider_calls": report["paid_provider_calls"],
        "supabase_reads": report["supabase_reads"],
        "supabase_writes": report["supabase_writes"],
        "no_bet": report["no_bet"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
