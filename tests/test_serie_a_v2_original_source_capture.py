from datetime import datetime, timezone
from io import BytesIO
import json
from pathlib import Path
import zipfile

import pandas as pd
import pytest

import serie_a_v2_original_source_capture as capture
from serie_a_v2_prequote_source_archive_gate import ARCHIVE_REPORT, SOURCE_DIR, verify_archive


UTC = timezone.utc
NOW = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
OBSERVED = datetime(2026, 12, 1, 10, 0, 30, tzinfo=UTC)
ARCHIVED = datetime(2026, 12, 1, 10, 1, tzinfo=UTC)


def _csv_history(code):
    season_year = 2000 + int(code[:2])
    return (
        "Date,HomeTeam,AwayTeam,FTHG,FTAG,FTR,HC,AC,HY,AY,HR,AR\\n"
        f"01/10/{season_year},Juventus,Napoli,1,0,H,4,3,2,1,0,0\\n"
    ).encode()


def _fake_history(*, get, capture_dir):
    capture_dir.mkdir(parents=True, exist_ok=True)
    frames = []
    audit = []
    for code in capture._source_codes():
        raw = _csv_history(code)
        (capture_dir / f"serie_a_{code}.csv").write_bytes(raw)
        frames.append(pd.read_csv(BytesIO(raw), low_memory=False))
        audit.append({
            "season_code": code,
            "source_url": (
                f"{capture.PUBLIC_BASE}/{code}/"
                f"{capture.SERIE_A_RUNTIME_CONFIG.historical_source.competition_code}.csv"
            ),
            "csv_sha256": __import__("hashlib").sha256(raw).hexdigest(),
            "archived_source_name": f"serie_a_{code}.csv",
            "source_observed_at_utc": OBSERVED.isoformat(),
            "completed_source_rows": 1,
        })
    return pd.concat(frames, ignore_index=True), audit


def _access():
    return {
        "access_scope": "ORIGINAL_V2_SOURCE_CAPTURE_ONLY",
        "rights": {
            "provider": "Football-Data.co.uk",
            "scope_status": "GRANTED",
            "rights_manifest_sha256": "a" * 64,
        },
        "artifact_privacy": {
            "private": True,
            "storage_policy": "PRIVATE_GITHUB_ACTIONS_ARTIFACTS",
        },
    }


def test_source_rights_are_checked_before_filesystem_or_public_http(monkeypatch, tmp_path):
    output_dir = tmp_path / "source"
    report_path = tmp_path / ARCHIVE_REPORT

    def deny():
        raise PermissionError("provider source capture rights are not granted")

    def forbidden_history(**_kwargs):
        pytest.fail("public historical source must not be requested before source rights")

    monkeypatch.setattr(capture, "require_v2_source_capture_access", deny)
    with pytest.raises(PermissionError, match="source capture rights"):
        capture.capture_original_source_archive(
            output_dir=output_dir,
            report_path=report_path,
            now=NOW,
            history_fetch=forbidden_history,
        )
    assert not output_dir.exists()
    assert not report_path.exists()


def test_original_source_archive_contains_only_exact_ten_frozen_old_seasons(monkeypatch, tmp_path):
    output_dir = tmp_path / "serie_a_v2_source_capture"
    report_path = tmp_path / ARCHIVE_REPORT
    monkeypatch.setattr(capture, "require_v2_source_capture_access", _access)

    report = capture.capture_original_source_archive(
        output_dir=output_dir,
        report_path=report_path,
        now=NOW,
        history_fetch=_fake_history,
        clock=lambda: ARCHIVED,
    )

    assert len(list(output_dir.glob("*.csv"))) == 10
    assert {p.name for p in output_dir.glob("*.csv")} == {
        f"serie_a_{code}.csv" for code in capture._source_codes()
    }
    assert report["mode"] == "SOURCE_ARCHIVE_ONLY_NO_PREDICTION_NO_BET"
    assert report["frozen_candidate_sha256"] == capture.FROZEN_SHA
    assert report["source_file_count"] == 10
    assert report["historical_match_rows"] == 10
    assert report["2026_27_public_results_downloaded"] is False
    assert report["protect_2026_27_prospective_outcomes"] is True
    assert report["protected_2026_27_results_read"] is False
    assert report["quotes_read"] == 0
    assert report["forecasts_created"] == 0
    assert report["model_inference_performed"] is False
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False
    assert report["paid_provider_calls"] == 0
    assert report["supabase_reads"] == report["supabase_writes"] == 0
    assert json.loads(report_path.read_text(encoding="utf-8")) == report

    artifact = tmp_path / "source-artifact.zip"
    with zipfile.ZipFile(artifact, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(output_dir.iterdir()):
            archive.write(path, f"{SOURCE_DIR}{path.name}")
        archive.write(report_path, ARCHIVE_REPORT)
    verified = verify_archive(artifact, [], as_of_utc=ARCHIVED)
    assert verified["archived_csv_count"] == 10
    assert verified["historical_match_rows"] == 10
    assert verified["quotes_checked"] == 0
    assert verified["github_digest_matched"] is False
    assert verified["eligible_for_frozen_prospective_cohort"] is False
    assert verified["no_bet"] is True


def test_source_audit_timestamp_after_archive_fails_without_publishing(monkeypatch, tmp_path):
    output_dir = tmp_path / "source"
    report_path = tmp_path / ARCHIVE_REPORT
    monkeypatch.setattr(capture, "require_v2_source_capture_access", _access)

    def future_history(*, get, capture_dir):
        history, audit = _fake_history(get=get, capture_dir=capture_dir)
        for item in audit:
            item["source_observed_at_utc"] = datetime(2026, 12, 1, 10, 2, tzinfo=UTC).isoformat()
        return history, audit

    with pytest.raises(ValueError, match="later than archive creation"):
        capture.capture_original_source_archive(
            output_dir=output_dir,
            report_path=report_path,
            now=NOW,
            history_fetch=future_history,
            clock=lambda: ARCHIVED,
        )
    assert not output_dir.exists()
    assert not report_path.exists()


def test_source_collector_is_not_a_quote_reader_or_model_inference_entrypoint():
    source = Path(capture.__file__).read_text(encoding="utf-8")
    assert "SUPABASE_URL" not in source
    assert "SUPABASE_KEY" not in source
    assert "fetch_saved_upcoming_serie_a_quotes" not in source
    assert "shadow_preview(" not in source
    assert "CURRENT_URL" not in source
    assert "FROZEN_SHA" in source
    assert "verify_archive(" in source
