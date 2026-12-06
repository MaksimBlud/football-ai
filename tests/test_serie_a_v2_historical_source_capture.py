from __future__ import annotations

import builtins
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

import pytest

import serie_a_v2_historical_source_capture as capture
from serie_a_v2_live_diagnostic_report import _source_codes

NOW = datetime(2026, 12, 6, 4, 0, tzinfo=timezone.utc)


def _fake_fetch(*, capture_dir: Path, corrupt: bool = False, future: bool = False):
    audit = []
    for code in _source_codes():
        name = f"serie_a_{code}.csv"
        raw = f"synthetic historical season {code}\n".encode()
        capture_dir.mkdir(parents=True, exist_ok=True)
        (capture_dir / name).write_bytes(raw + (b"tamper" if corrupt and not audit else b""))
        audit.append({
            "season_code": code,
            "source_url": f"https://www.football-data.co.uk/mmz4281/{code}/I1.csv",
            "csv_sha256": hashlib.sha256(raw).hexdigest(),
            "archived_source_name": name,
            "source_observed_at_utc": (
                "2026-12-06T04:01:00Z" if future else "2026-12-06T03:59:00Z"
            ),
            "completed_source_rows": 12,
        })
    return [{"historical_row": 1}], audit


def _env(monkeypatch):
    monkeypatch.setenv("GITHUB_REPOSITORY", capture.REPOSITORY)
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setenv("GITHUB_EVENT_NAME", "workflow_dispatch")


def test_source_only_capture_writes_exact_historical_bytes_and_no_forecasts(tmp_path, monkeypatch):
    _env(monkeypatch)
    raw_dir = tmp_path / "raw"
    output = tmp_path / "out" / "manifest.json"
    report = capture.capture_source_archive(
        output=output,
        raw_source_dir=raw_dir,
        now=NOW,
        fetch_history=_fake_fetch,
        access_check=lambda: {"scope": "SYNTHETIC_TEST_ONLY"},
    )
    saved = json.loads(output.read_text(encoding="utf-8"))
    assert report == saved
    assert report["mode"] == "ORIGINAL_V2_SOURCE_ARCHIVE_ONLY_NO_QUOTES_NO_FORECAST"
    assert report["frozen_candidate_sha256"] == capture.FROZEN_SHA
    assert report["source_file_count"] == len(_source_codes()) == 10
    assert report["public_source_files"] == report["source_files"]
    assert report["2026_27_public_results_downloaded"] is False
    assert report["protect_2026_27_prospective_outcomes"] is True
    assert "2627" not in _source_codes()
    assert report["quotes_read"] == 0
    assert report["supabase_reads"] == report["supabase_writes"] == 0
    assert report["paid_provider_requests"] == 0
    assert report["target_outcomes_read"] is False
    assert report["forecasts_created"] == 0
    assert report["eligible_for_frozen_prospective_cohort"] is False
    assert report["eligible_for_product_publication"] is False
    assert report["no_bet"] is True
    assert all(
        hashlib.sha256((raw_dir / row["archived_source_name"]).read_bytes()).hexdigest()
        == row["csv_sha256"]
        for row in report["source_files"]
    )


@pytest.mark.parametrize(
    ("key", "value", "message"),
    [
        ("GITHUB_REPOSITORY", "someone/else", "canonical GitHub repository"),
        ("GITHUB_REF", "refs/heads/research", "canonical main ref"),
        ("GITHUB_EVENT_NAME", "push", "forbidden on push"),
    ],
)
def test_wrong_repository_or_ref_stops_before_rights_or_io(
    tmp_path, monkeypatch, key, value, message
):
    _env(monkeypatch)
    monkeypatch.setenv(key, value)
    calls = []
    with pytest.raises(RuntimeError, match=message):
        capture.capture_source_archive(
            output=tmp_path / "out" / "manifest.json",
            raw_source_dir=tmp_path / "raw",
            now=NOW,
            fetch_history=lambda **kwargs: calls.append("fetch"),
            access_check=lambda: calls.append("rights"),
        )
    assert calls == []
    assert not (tmp_path / "raw").exists()
    assert not (tmp_path / "out").exists()


def test_denied_source_rights_stop_before_public_request_or_directory_creation(tmp_path, monkeypatch):
    _env(monkeypatch)
    calls = []

    def denied():
        calls.append("rights")
        raise PermissionError("provider source-capture rights unresolved")

    with pytest.raises(PermissionError, match="rights unresolved"):
        capture.capture_source_archive(
            output=tmp_path / "out" / "manifest.json",
            raw_source_dir=tmp_path / "raw",
            now=NOW,
            fetch_history=lambda **kwargs: calls.append("fetch"),
            access_check=denied,
        )
    assert calls == ["rights"]
    assert not (tmp_path / "raw").exists()
    assert not (tmp_path / "out").exists()


def test_source_bytes_must_match_each_recorded_sha_before_manifest_write(tmp_path, monkeypatch):
    _env(monkeypatch)
    output = tmp_path / "out" / "manifest.json"
    with pytest.raises(ValueError, match="do not match"):
        capture.capture_source_archive(
            output=output,
            raw_source_dir=tmp_path / "raw",
            now=NOW,
            fetch_history=lambda **kwargs: _fake_fetch(corrupt=True, **kwargs),
            access_check=lambda: None,
        )
    assert not output.exists()


def test_future_source_observation_is_rejected(tmp_path, monkeypatch):
    _env(monkeypatch)
    output = tmp_path / "out" / "manifest.json"
    with pytest.raises(ValueError, match="later than capture completion"):
        capture.capture_source_archive(
            output=output,
            raw_source_dir=tmp_path / "raw",
            now=NOW,
            fetch_history=lambda **kwargs: _fake_fetch(future=True, **kwargs),
            access_check=lambda: None,
        )
    assert not output.exists()


def test_source_only_collector_never_imports_database_or_supabase(tmp_path, monkeypatch):
    _env(monkeypatch)
    original_import = builtins.__import__

    def guarded_import(name, *args, **kwargs):
        if name in {"database", "supabase"}:
            raise AssertionError(f"source-only capture attempted forbidden import: {name}")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", guarded_import)
    capture.capture_source_archive(
        output=tmp_path / "out" / "manifest.json",
        raw_source_dir=tmp_path / "raw",
        now=NOW,
        fetch_history=_fake_fetch,
        access_check=lambda: None,
    )


def test_source_workflow_keeps_schedule_default_deny_and_push_guard():
    workflow_path = (
        Path(__file__).resolve().parents[1]
        / ".github" / "workflows" / "serie-a-v2-free-real-quote-diagnostic.yml"
    )
    workflow = workflow_path.read_text(encoding="utf-8")
    assert 'cron: "13 6 * * *"' in workflow
    assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in workflow
    assert "github.event_name != 'push'" in workflow
    assert "python serie_a_v2_historical_source_capture.py" in workflow
    assert "python serie_a_v2_live_diagnostic_report.py" not in workflow
    assert "SUPABASE_URL" not in workflow
    assert "SUPABASE_KEY" not in workflow
    source_step = workflow.split(
        "      - name: Fetch and SHA-archive pre-freeze public source only (no quotes or inference)",
        1,
    )[1].split(
        "      - name: Recheck provider rights and private archive storage before any source artifact upload",
        1,
    )[0]
    upload_step = workflow.split(
        "      - name: Archive source-only manifest and exact public CSV bytes for provenance",
        1,
    )[1]
    output_path = next(
        line.strip().split()[1]
        for line in source_step.splitlines()
        if "--output " in line
    )
    assert output_path == "artifacts/serie_a_v2_historical_source_manifest.json"
    assert output_path in upload_step
