"""Retired legacy diagnostic CLI; original V2 source and inference helpers are rights-gated.

The canonical live route is the original-forward source-first orchestrator.
These in-memory diagnostics are not prospective evidence and cannot independently
read saved quotes or download provider history without separate rights preflight.
"""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from io import BytesIO
import os
from pathlib import Path

import pandas as pd
import requests

import market_anchor_v2_direct_access as v2_access

from serie_a_runtime_config import SERIE_A_RUNTIME_CONFIG
from serie_a_v2_asof_feature_manifest import build_manifest
from serie_a_v2_frozen_shadow_preview import parse_utc, shadow_preview

PUBLIC_BASE = "https://www.football-data.co.uk/mmz4281"
PAID_PROVIDER_REQUESTS = 0
MAX_PUBLIC_SOURCE_FILES = len(SERIE_A_RUNTIME_CONFIG.historical_source.season_codes)
MAX_HISTORICAL_CSV_BYTES = 2_000_000

REPOSITORY = "MaksimBlud/football-ai"
GITHUB_API = f"https://api.github.com/repos/{REPOSITORY}"
LIVE_ACCESS_FLAG = "MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED"


def require_v2_live_access() -> None:
    """Fail closed unless the owner explicitly clears the original V2 live hold."""
    if os.environ.get(LIVE_ACCESS_FLAG, "false").strip().lower() != "true":
        raise PermissionError(
            "original V2 diagnostic source/quote access is held; "
            f"{LIVE_ACCESS_FLAG}=true is required"
        )


def require_private_repository(*, token: str, get=requests.get) -> dict:
    """Require authenticated metadata proving this exact repository is private."""
    require_v2_live_access()
    if not isinstance(token, str) or not token.strip():
        raise ValueError("GitHub read token missing for private-repository verification")
    response = get(GITHUB_API, headers={
        "Authorization": f"Bearer {token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }, timeout=30, allow_redirects=False)
    if getattr(response, "url", None) != GITHUB_API:
        raise ValueError("unexpected GitHub repository metadata response URL")
    status = getattr(response, "status_code", None)
    if status != 200:
        raise ValueError(f"GitHub repository metadata request returned HTTP {status}")
    data = response.json()
    if not isinstance(data, dict) or data.get("full_name") != REPOSITORY:
        raise ValueError("GitHub repository metadata identity mismatch")
    if data.get("private") is not True:
        raise PermissionError(
            "original V2 diagnostic access requires the exact GitHub repository to be private"
        )
    return {"repository": REPOSITORY, "private": True}


def require_v2_source_capture_access() -> dict:
    """Require owner hold, provider capture scope, and private artifact storage."""
    require_v2_live_access()
    return v2_access.require_v2_source_capture_access()


def require_v2_inference_access() -> dict:
    """Require owner hold, provider frozen-inference scope, and private storage."""
    require_v2_live_access()
    return v2_access.require_v2_inference_access()

def _require_original_forward_source_first_authority(authorization: object | None) -> None:
    """Allow report construction only inside the verified original-forward pipeline."""
    from serie_a_v2_forward_capture import _require_original_forward_internal_authority
    _require_original_forward_internal_authority(authorization)


def _source_codes() -> list[str]:
    historical = list(SERIE_A_RUNTIME_CONFIG.historical_source.season_codes)
    current = SERIE_A_RUNTIME_CONFIG.finished_results_source.season_code
    # Hard embargo: no downloading 2026/27 scoreboard/CSV until the frozen
    # prospective outcome-read gate. Filtering after download is not enough.
    if current in historical or any(code >= current for code in historical):
        raise RuntimeError("protected Serie A prospective season cannot be read")
    return historical


def _read_bounded_public_csv(response, *, max_bytes: int | None = None) -> bytes:
    """Read public source bytes incrementally and enforce the cap before buffering."""
    if max_bytes is None:
        max_bytes = MAX_HISTORICAL_CSV_BYTES
    if type(max_bytes) is not int or max_bytes <= 0:
        raise ValueError("invalid historical CSV byte limit")
    headers = getattr(response, "headers", {}) or {}
    if not hasattr(headers, "get"):
        raise ValueError("historical CSV response headers are malformed")
    declared_length = headers.get("Content-Length")
    if declared_length is not None:
        token = str(declared_length).strip()
        if not token.isascii() or not token.isdecimal():
            raise ValueError("historical CSV response has invalid Content-Length")
        if int(token) > max_bytes:
            raise ValueError("historical CSV response exceeds byte limit")
    iterator = getattr(response, "iter_content", None)
    if not callable(iterator):
        raise ValueError("historical CSV response does not support bounded streaming")
    body = bytearray()
    for chunk in iterator(chunk_size=64 * 1024):
        if not chunk:
            continue
        if not isinstance(chunk, (bytes, bytearray)):
            raise ValueError("historical CSV response yielded a non-byte chunk")
        if len(body) + len(chunk) > max_bytes:
            raise ValueError("historical CSV response exceeds byte limit")
        body.extend(chunk)
    if not body:
        raise ValueError("historical CSV response is empty")
    return bytes(body)


def fetch_public_history(*, get=requests.get, capture_dir: Path | None = None) -> tuple[pd.DataFrame, list[dict]]:
    """Explicit, bounded configured public URLs after source-capture rights preflight."""
    require_v2_source_capture_access()
    all_frames = []
    audit = []
    if capture_dir is not None:
        capture_dir.mkdir(parents=True, exist_ok=True)
    for code in _source_codes():
        if len(code) != 4 or not code.isdigit():
            raise ValueError("unexpected historical season code")
        url = f"{PUBLIC_BASE}/{code}/{SERIE_A_RUNTIME_CONFIG.historical_source.competition_code}.csv"
        # Never follow a redirect for a source whose URL is part of the frozen
        # provenance record. The final response must be the exact declared URL.
        response = get(url, timeout=30, allow_redirects=False, stream=True)
        try:
            if getattr(response, "status_code", None) != 200:
                raise RuntimeError(
                    f"Public Serie A CSV unavailable: season={code}, "
                    f"http={getattr(response, 'status_code', None)}"
                )
            if (
                getattr(response, "url", None) != url
                or getattr(response, "history", ())
            ):
                raise RuntimeError(
                    f"Public Serie A source response URL mismatch: season={code}"
                )
            body = _read_bounded_public_csv(response)
        finally:
            close_response = getattr(response, "close", None)
            if callable(close_response):
                close_response()
        capture = datetime.now(timezone.utc)
        if capture_dir is not None:
            (capture_dir / f"serie_a_{code}.csv").write_bytes(body)
        frame = pd.read_csv(BytesIO(body), low_memory=False)
        required = {"Date", "HomeTeam", "AwayTeam", "FTHG", "FTAG", "FTR",
                    "HC", "AC", "HY", "AY", "HR", "AR"}
        missing = required - set(frame.columns)
        if missing:
            raise RuntimeError(f"Public Serie A source {code} missing stats: {sorted(missing)}")
        outcome = frame["FTR"].fillna("").astype(str).str.strip()
        if not outcome.isin(("H", "D", "A")).all():
            raise RuntimeError(f"Historical pre-freeze Serie A season {code} has missing/invalid results")
        frame = frame.loc[:, list(sorted(required))].copy()
        all_frames.append(frame)
        audit.append({
            "season_code": code,
            "source_url": url,
            "csv_sha256": hashlib.sha256(body).hexdigest(),
            "archived_source_name": f"serie_a_{code}.csv",
            "source_observed_at_utc": capture.isoformat(),
            "completed_source_rows": len(frame),
        })
    return pd.concat(all_frames, ignore_index=True), audit


# Freeze rule is stronger than merely omitting this season from the remote
# downloader. A caller may pass a concatenated frame or forged source audit.
# Disallow 2026/27 rows, even if later excluded by the as-of feature cutoff.
PROTECTED_SEASON_START = datetime(2026, 7, 1)


def _assert_original_v2_source_embargo(history: pd.DataFrame, audit: list[dict], *,
                                      as_of_utc: datetime) -> None:
    codes = _source_codes()
    if len(audit) != len(codes):
        raise ValueError("original V2 source audit must include exact pre-freeze seasons")
    seen = set()
    for source in audit:
        code = source.get("season_code")
        if code not in codes or code in seen:
            raise ValueError("original V2 source audit includes a protected or duplicate season")
        seen.add(code)
        expected_url = (
            f"{PUBLIC_BASE}/{code}/"
            f"{SERIE_A_RUNTIME_CONFIG.historical_source.competition_code}.csv"
        )
        if (source.get("source_url") != expected_url
                or source.get("archived_source_name") != f"serie_a_{code}.csv"):
            raise ValueError("original V2 source audit has an unexpected URL or source file")
        sha = source.get("csv_sha256")
        if not isinstance(sha, str) or len(sha) != 64 or any(x not in "0123456789abcdef" for x in sha):
            raise ValueError("original V2 source audit contains invalid SHA256")
        collected = parse_utc(source["source_observed_at_utc"])
        if collected > as_of_utc:
            raise ValueError("original V2 source observation in the future")
        nrows = source.get("completed_source_rows")
        if not isinstance(nrows, int) or isinstance(nrows, bool) or nrows <= 0:
            raise ValueError("original V2 source audit has no completed rows")
    if "Date" not in history.columns or history.empty:
        raise ValueError("original V2 historical dates missing")
    dates = pd.to_datetime(history["Date"], dayfirst=True, format="mixed", errors="raise")
    if dates.isna().any() or dates.dt.tz is not None:
        raise ValueError("original V2 date-only historical record invalid")
    if (dates >= PROTECTED_SEASON_START).any():
        raise ValueError("protected Serie A 2026/27 outcomes cannot enter original V2 diagnostic")


def make_report(quotes: list[dict], history: pd.DataFrame, source_audit: list[dict], *,
                as_of_utc: datetime, _authorization: object | None = None) -> dict:
    require_v2_inference_access()
    _require_original_forward_source_first_authority(_authorization)
    if not source_audit:
        raise ValueError("history provenance required")
    if as_of_utc.tzinfo is None:
        raise ValueError("as-of timestamp needs UTC timezone")
    _assert_original_v2_source_embargo(
        history, source_audit, as_of_utc=as_of_utc.astimezone(timezone.utc)
    )
    quote_times = [parse_utc(q["snapshot_time_utc"]) for q in quotes]
    source_times = [parse_utc(entry["source_observed_at_utc"]) for entry in source_audit]
    manifest = build_manifest(history, quotes)
    original_inputs = manifest["feature_manifests"]
    # Completeness is reported on exact original 19-feature vectors, not a
    # tuned threshold, new predictor, or an additional eligibility gate.
    missingness = [{
        "event_id": item["event_id"],
        "home_team": item["home_team"],
        "away_team": item["away_team"],
        "observed_frozen_feature_count": item["observed_frozen_feature_count"],
        "median_imputed_frozen_feature_count": item["median_imputed_frozen_feature_count"],
        "history_coverage": item["history_coverage"],
    } for item in original_inputs]
    preview = shadow_preview(quotes, original_inputs, as_of_utc=as_of_utc)
    late_source_quotes = sum(any(t > quote for t in source_times) for quote in quote_times)
    # Date-only cutoff from original historical builder is NOT proof that this
    # downloaded file existed when the quotation was captured.
    assert not preview["eligible_for_product_publication"]
    assert all(not p["eligible_for_frozen_prospective_cohort"] for p in preview["previews"])
    return {
        "schema_version": "SERIE_A_V2_LIVE_DIAGNOSTIC_SOURCE_ATTESTATION_V1",
        "mode": "RESEARCH_ONLY_UNVERIFIED_PROVENANCE_NO_BET",
        "as_of_utc": as_of_utc.astimezone(timezone.utc).isoformat(),
        "frozen_candidate_sha256": manifest["candidate_sha256"],
        "historical_source": "FOOTBALL_DATA_CSV",
        "protect_2026_27_prospective_outcomes": True,
        "2026_27_public_results_downloaded": False,
        "history_stale_without_2026_27_form": True,
        "public_source_files": source_audit,
        "public_http_requests": len(source_audit),
        "paid_provider_requests": 0,
        "supabase_writes": 0,
        "model_training": False,
        "model_promotion": False,
        "independently_attested_feature_availability_at_quote": False,
        "quotes_with_source_observed_after_quote": late_source_quotes,
        "original_incumbent_asof_prediction_captured": False,
        "eligible_for_frozen_prospective_cohort": False,
        "eligible_for_product_publication": False,
        "no_bet": True,
        "history_rows": int(len(history)),
        "feature_count": manifest["feature_count"],
        "quoted_fixtures": len(quotes),
        "feature_rows_with_missing_values": sum(
            x["median_imputed_frozen_feature_count"] > 0 for x in missingness
        ),
        "feature_rows_all_median_imputed": sum(
            x["observed_frozen_feature_count"] == 0 for x in missingness
        ),
        "feature_rows_with_all_19_observed": sum(
            x["observed_frozen_feature_count"] == manifest["feature_count"] for x in missingness
        ),
        "per_fixture_feature_coverage": missingness,
        "diagnostic_scored": preview["scored"],
        "diagnostic_blocked": preview["blocked"],
        "diagnostic_previews": preview["previews"],
    }


def main() -> None:
    """Retired CLI: all live quote reads now belong to original-forward source-first."""
    require_v2_live_access()
    raise RuntimeError(
        "standalone free diagnostic CLI is retired; use serie_a_v2_forward_capture.py "
        "for the authenticated source-before-quote path"
    )

if __name__ == "__main__":
    main()
