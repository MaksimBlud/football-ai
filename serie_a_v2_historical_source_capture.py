"""Rights-gated, source-only archive capture for original MARKET_ANCHOR_1X2_V2.

This entrypoint downloads only the ten frozen pre-2026/27 historical CSVs.
It never reads quotes, Supabase, protected current-season outcomes, or model
predictions. The resulting immutable artifact is intended to precede a later
quote-capture job; it is not itself a forecast or prospective observation.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
from typing import Callable

from serie_a_v2_frozen_shadow_preview import FROZEN_SHA
from serie_a_v2_live_diagnostic_report import (
    REPOSITORY,
    _source_codes,
    fetch_public_history,
    require_v2_source_capture_access,
)


def _utc(value: str) -> datetime:
    if not isinstance(value, str) or not value:
        raise ValueError("source observation timestamp is missing")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise ValueError("source observation timestamp must carry a real UTC offset")
    return parsed.astimezone(timezone.utc)


def capture_source_archive(
    *,
    output: Path,
    raw_source_dir: Path,
    now: datetime | None = None,
    fetch_history: Callable = fetch_public_history,
    access_check: Callable = require_v2_source_capture_access,
) -> dict:
    """Capture and hash only frozen historical source bytes after rights preflight."""
    if os.environ.get("GITHUB_REPOSITORY") != REPOSITORY:
        raise RuntimeError("source capture is restricted to the canonical GitHub repository")
    if os.environ.get("GITHUB_REF") != "refs/heads/main":
        raise RuntimeError("source capture is restricted to the canonical main ref")
    if os.environ.get("GITHUB_EVENT_NAME") == "push":
        raise RuntimeError("live source capture is forbidden on push events")
    capture_started_at = now or datetime.now(timezone.utc)
    if capture_started_at.tzinfo is None or capture_started_at.utcoffset() is None:
        raise ValueError("source capture clock must be timezone-aware")
    capture_started_at = capture_started_at.astimezone(timezone.utc)

    # The rights check precedes the first directory creation or public request.
    access_check()
    history, audit = fetch_history(capture_dir=raw_source_dir)
    capture_completed_at = (
        now.astimezone(timezone.utc) if now is not None
        else datetime.now(timezone.utc)
    )
    expected_codes = _source_codes()
    if not isinstance(audit, list) or len(audit) != len(expected_codes):
        raise ValueError("source archive must contain the exact frozen historical season set")
    if not len(history):
        raise ValueError("historical source archive contains no rows")

    by_code = {}
    for item in audit:
        if not isinstance(item, dict):
            raise ValueError("source archive audit row must be an object")
        code = item.get("season_code")
        if code not in expected_codes or code in by_code:
            raise ValueError("source archive contains a protected or duplicate season")
        expected_name = f"serie_a_{code}.csv"
        if item.get("archived_source_name") != expected_name:
            raise ValueError("source archive contains an unexpected filename")
        if item.get("source_url") != (
            f"https://www.football-data.co.uk/mmz4281/{code}/I1.csv"
        ):
            raise ValueError("source archive contains an unexpected public source URL")
        digest = item.get("csv_sha256")
        if not isinstance(digest, str) or len(digest) != 64 or any(
            ch not in "0123456789abcdef" for ch in digest
        ):
            raise ValueError("source archive contains an invalid CSV SHA-256")
        observed = _utc(item.get("source_observed_at_utc"))
        if observed > capture_completed_at:
            raise ValueError("source archive observation is later than capture completion")
        row_count = item.get("completed_source_rows")
        if type(row_count) is not int or row_count <= 0:
            raise ValueError("source archive row count is invalid")
        path = raw_source_dir / expected_name
        if not path.is_file():
            raise ValueError("source archive is missing an expected raw CSV")
        raw = path.read_bytes()
        if hashlib.sha256(raw).hexdigest() != digest:
            raise ValueError("saved source CSV bytes do not match their recorded SHA-256")
        by_code[code] = {
            **item,
            "source_observed_at_utc": observed.isoformat(),
            "raw_bytes": len(raw),
        }

    if set(by_code) != set(expected_codes):
        raise ValueError("source archive season catalog is incomplete")
    ordered_sources = [by_code[code] for code in expected_codes]
    source_manifest_material = json.dumps(
        [
            {
                "season_code": row["season_code"],
                "archived_source_name": row["archived_source_name"],
                "csv_sha256": row["csv_sha256"],
                "source_observed_at_utc": row["source_observed_at_utc"],
            }
            for row in ordered_sources
        ],
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
        allow_nan=False,
    ).encode("utf-8")
    report = {
        "schema_version": "MARKET_ANCHOR_1X2_V2_HISTORICAL_SOURCE_ONLY_V1",
        "mode": "ORIGINAL_V2_SOURCE_ARCHIVE_ONLY_NO_QUOTES_NO_FORECAST",
        "capture_started_at_utc": capture_started_at.isoformat(),
        "capture_completed_at_utc": capture_completed_at.isoformat(),
        "captured_at_utc": capture_completed_at.isoformat(),
        "repository": REPOSITORY,
        "source_ref": "refs/heads/main",
        "frozen_candidate_sha256": FROZEN_SHA,
        "historical_source": "FOOTBALL_DATA_CO_UK",
        "2026_27_public_results_downloaded": False,
        "protect_2026_27_prospective_outcomes": True,
        "public_source_files": ordered_sources,
        "source_file_count": len(ordered_sources),
        "history_rows": int(len(history)),
        "source_files": ordered_sources,
        "source_manifest_sha256": hashlib.sha256(source_manifest_material).hexdigest(),
        "quotes_read": 0,
        "supabase_reads": 0,
        "supabase_writes": 0,
        "paid_provider_requests": 0,
        "target_outcomes_read": False,
        "forecasts_created": 0,
        "model_training": False,
        "model_promotion": False,
        "eligible_for_frozen_prospective_cohort": False,
        "eligible_for_product_publication": False,
        "no_bet": True,
    }
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--raw-source-dir", type=Path, required=True)
    args = parser.parse_args()
    report = capture_source_archive(output=args.output, raw_source_dir=args.raw_source_dir)
    print(json.dumps({
        "mode": report["mode"],
        "source_file_count": report["source_file_count"],
        "history_rows": report["history_rows"],
        "source_manifest_sha256": report["source_manifest_sha256"],
        "quotes_read": report["quotes_read"],
        "supabase_reads": report["supabase_reads"],
        "supabase_writes": report["supabase_writes"],
        "paid_provider_requests": report["paid_provider_requests"],
        "target_outcomes_read": report["target_outcomes_read"],
        "forecasts_created": report["forecasts_created"],
        "no_bet": report["no_bet"],
    }, sort_keys=True))


if __name__ == "__main__":
    main()
