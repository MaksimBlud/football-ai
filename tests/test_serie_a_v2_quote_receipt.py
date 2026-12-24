from __future__ import annotations

from datetime import datetime, timedelta, timezone
from io import BytesIO
import hashlib
import json
from pathlib import Path
import zipfile

import pytest

from serie_a_v2_quote_receipt import (
    ARTIFACT_NAME,
    FILENAME,
    SCHEMA_VERSION,
    build_quote_receipt as _build_quote_receipt,
    quote_row_sha256,
    verify_quote_receipt_archive,
    verify_saved_quote_row,
    write_quote_receipt,
)
from h2h_bookmaker_snapshot import build_h2h_provider_update_metadata
from save_serie_a_odds_snapshot import build_snapshot_rows


SOURCE_COMPLETED = datetime(2026, 10, 13, 15, 1, tzinfo=timezone.utc)
JOB_STARTED = datetime(2026, 10, 14, 5, 30, tzinfo=timezone.utc)
ARTIFACT_CREATED = datetime(2026, 10, 14, 6, 40, tzinfo=timezone.utc)
JOB_COMPLETED = datetime(2026, 10, 14, 6, 45, tzinfo=timezone.utc)


def quote_row():
    return {
        "created_at": "2026-10-14T06:01:00Z",
        "event_id": "event-123",
        "league": "SERIE_A",
        "home_team": "Juventus",
        "away_team": "Napoli",
        "commence_time_utc": "2026-10-14T08:00:00Z",
        "snapshot_time_utc": "2026-10-14T06:00:00Z",
        "home_odds": 1.92,
        "draw_odds": 3.45,
        "away_odds": 4.22,
    }


def synthetic_events_for_rows(rows, update_offsets=(30, 20)):
    unique_rows = {}
    for row in rows:
        unique_rows.setdefault(row["event_id"], row)
    events = []
    for row in unique_rows.values():
        snapshot = datetime.fromisoformat(row["snapshot_time_utc"].replace("Z", "+00:00"))
        outcomes = [
            {"name": row["home_team"], "price": row["home_odds"]},
            {"name": "Draw", "price": row["draw_odds"]},
            {"name": row["away_team"], "price": row["away_odds"]},
        ]
        bookmakers = []
        for index, offset in enumerate(update_offsets, start=1):
            updated_at = (snapshot - timedelta(seconds=offset)).isoformat()
            bookmakers.append({
                "key": f"book-{index}",
                "title": f"Book {index}",
                "markets": [{
                    "key": "h2h",
                    "last_update": updated_at,
                    "outcomes": outcomes,
                }],
            })
        events.append({
            "id": row["event_id"],
            "home_team": row["home_team"],
            "away_team": row["away_team"],
            "commence_time": row["commence_time_utc"],
            "bookmakers": bookmakers,
        })
    return events


def provider_metadata_for_rows(rows, update_offsets=(30, 20)):
    if not rows:
        return {}
    events = synthetic_events_for_rows(rows, update_offsets=update_offsets)
    return build_h2h_provider_update_metadata(
        events, snapshot_time_utc=rows[0]["snapshot_time_utc"]
    )


def build_receipt(rows, *, provider_update_metadata_by_event=None, update_offsets=(30, 20)):
    metadata = provider_update_metadata_by_event
    if metadata is None:
        metadata = provider_metadata_for_rows(rows, update_offsets=update_offsets)
    return _build_quote_receipt(
        rows,
        run_id=789,
        run_attempt=2,
        head_sha="c" * 40,
        provider_update_metadata_by_event=metadata,
    )


def receipt_archive(rows=None, *, provider_update_metadata_by_event=None, update_offsets=(30, 20)):
    selected_rows = [quote_row()] if rows is None else rows
    receipt = build_receipt(
        selected_rows,
        provider_update_metadata_by_event=provider_update_metadata_by_event,
        update_offsets=update_offsets,
    )
    bio = BytesIO()
    with zipfile.ZipFile(bio, "w") as archive:
        archive.writestr(FILENAME, json.dumps(receipt, sort_keys=True))
    raw = bio.getvalue()
    return receipt, raw, "sha256:" + hashlib.sha256(raw).hexdigest()


def verify(raw, digest, **overrides):
    args = {
        "artifact_digest": digest,
        "expected_run_id": 789,
        "expected_run_attempt": 2,
        "expected_head_sha": "c" * 40,
        "artifact_created_at": ARTIFACT_CREATED,
        "job_started_at": JOB_STARTED,
        "job_completed_at": JOB_COMPLETED,
        "source_parent_completed_at": SOURCE_COMPLETED,
    }
    args.update(overrides)
    return verify_quote_receipt_archive(raw, **args)


def test_receipt_contains_only_metadata_and_hashes_not_prices_or_outcomes():
    receipt, raw, _digest = receipt_archive()
    assert receipt["schema_version"] == SCHEMA_VERSION
    assert receipt["collector_run_id"] == 789
    assert receipt["collector_run_attempt"] == 2
    assert receipt["row_count"] == 1
    assert set(receipt["rows"][0]) == {
        "event_id", "snapshot_time_utc", "commence_time_utc", "created_at",
        "provider_last_update_min_utc", "provider_last_update_max_utc",
        "provider_bookmaker_count", "provider_updates",
        "provider_update_manifest_sha256", "row_sha256",
    }
    assert set(receipt["rows"][0]["provider_updates"][0]) == {
        "bookmaker_key", "last_update_utc"
    }
    assert receipt["rows"][0]["provider_bookmaker_count"] == 2
    receipt_text = json.dumps(receipt, sort_keys=True)
    assert "home_odds" not in receipt_text
    assert "1.92" not in receipt_text
    assert "home_goals" not in receipt_text
    assert ARTIFACT_NAME == "serie-a-quote-capture-receipt"


def test_receipt_sha_and_gitHub_artifact_digest_verify_and_bind_saved_row():
    _receipt, raw, digest = receipt_archive()
    verified = verify(raw, digest)
    entry = verify_saved_quote_row(quote_row(), verified["rows_by_key"])
    assert verified["row_count"] == 1
    assert len(verified["receipt_sha256"]) == 64
    assert entry["row_sha256"] == quote_row_sha256(quote_row())


def test_row_hash_normalizes_equivalent_utc_timestamp_representations():
    first = quote_row()
    second = dict(first)
    second["created_at"] = "2026-10-14T06:01:00+00:00"
    second["snapshot_time_utc"] = "2026-10-14T06:00:00+00:00"
    second["commence_time_utc"] = "2026-10-14T08:00:00+00:00"
    assert quote_row_sha256(first) == quote_row_sha256(second)


def test_changed_saved_price_fails_immutable_receipt_match():
    _receipt, raw, digest = receipt_archive()
    verified = verify(raw, digest)
    changed = quote_row()
    changed["home_odds"] = 1.91
    with pytest.raises(ValueError, match="differs from immutable collector receipt"):
        verify_saved_quote_row(changed, verified["rows_by_key"])


def test_changed_saved_created_at_fails_immutable_receipt_match():
    _receipt, raw, digest = receipt_archive()
    verified = verify(raw, digest)
    changed = quote_row()
    changed["created_at"] = "2026-10-14T06:02:00Z"
    with pytest.raises(ValueError, match="differs from immutable collector receipt"):
        verify_saved_quote_row(changed, verified["rows_by_key"])


def test_artifact_digest_mismatch_is_rejected():
    _receipt, raw, _digest = receipt_archive()
    with pytest.raises(ValueError, match="artifact digest mismatch"):
        verify(raw, "sha256:" + "0" * 64)


def test_receipt_rejects_artifact_created_outside_job_window():
    _receipt, raw, digest = receipt_archive()
    with pytest.raises(ValueError, match="created inside the completed collector job"):
        verify(
            raw,
            digest,
            artifact_created_at=datetime(2026, 10, 14, 6, 50, tzinfo=timezone.utc),
        )


def test_receipt_rejects_source_completion_after_quote_job_started():
    _receipt, raw, digest = receipt_archive()
    with pytest.raises(ValueError, match="violates source/job/snapshot/persistence/artifact chronology"):
        verify(
            raw,
            digest,
            source_parent_completed_at=datetime(2026, 10, 14, 5, 31, tzinfo=timezone.utc),
        )


def test_receipt_rejects_snapshot_before_quote_job_started():
    row = quote_row()
    row["snapshot_time_utc"] = "2026-10-14T05:29:00Z"
    row["created_at"] = "2026-10-14T05:31:00Z"
    receipt, raw, digest = receipt_archive([row])
    with pytest.raises(ValueError, match="violates source/job/snapshot/persistence/artifact chronology"):
        verify(raw, digest)


def test_receipt_rejects_duplicate_event_observation():
    with pytest.raises(ValueError, match="duplicate event observations"):
        build_receipt([quote_row(), quote_row()])


def test_receipt_rejects_outcome_fields():
    row = quote_row()
    row["home_goals"] = 2
    with pytest.raises(ValueError, match="outcome fields"):
        build_receipt([row])


def test_receipt_archive_requires_one_exact_file():
    receipt, _raw, _digest = receipt_archive()
    bio = BytesIO()
    with zipfile.ZipFile(bio, "w") as archive:
        archive.writestr(FILENAME, json.dumps(receipt))
        archive.writestr("extra.txt", "unexpected")
    raw = bio.getvalue()
    digest = "sha256:" + hashlib.sha256(raw).hexdigest()
    with pytest.raises(ValueError, match="exactly one frozen receipt file"):
        verify(raw, digest)



def test_collector_requests_database_generated_created_at_for_receipt():
    import pandas as pd
    from types import SimpleNamespace
    from save_serie_a_odds_snapshot import DB_COLUMNS, save_supabase

    row = {
        "league": "SERIE_A",
        "snapshot_time_utc": "2026-10-14T06:00:00+00:00",
        "event_id": "event-123",
        "commence_time_utc": "2026-10-14T08:00:00+00:00",
        "home_team": "Juventus",
        "away_team": "Napoli",
        "bookmakers_count": 3,
        "home_odds": 1.92,
        "draw_odds": 3.45,
        "away_odds": 4.22,
        "home_probability": 0.51,
        "draw_probability": 0.28,
        "away_probability": 0.21,
    }
    persisted = {
        **row,
        "created_at": "2026-10-14T06:01:00+00:00",
    }

    class Query:
        def __init__(self):
            self.selected = None
            self.upserted = None

        def upsert(self, rows, *, on_conflict):
            self.upserted = rows
            assert on_conflict == "league,snapshot_time_utc,event_id"
            return self

        def select(self, fields):
            self.selected = fields
            return self

        def execute(self):
            return SimpleNamespace(data=[persisted])

    class Client:
        def __init__(self):
            self.query = Query()

        def table(self, name):
            assert name == "odds_snapshots"
            return self.query

    client = Client()
    result = save_supabase(pd.DataFrame([row], columns=DB_COLUMNS), supabase_client=client, return_rows=True)
    assert result == [persisted]
    assert client.query.selected == ",".join((
        "created_at", "event_id", "league", "home_team", "away_team",
        "commence_time_utc", "snapshot_time_utc", "home_odds", "draw_odds", "away_odds",
    ))



@pytest.mark.parametrize(
    ("repository", "ref"),
    [
        ("MaksimBlud/football-ai", "refs/heads/feature"),
        ("fork/football-ai", "refs/heads/main"),
    ],
)
def test_paid_collector_refuses_non_main_context_before_provider_call(monkeypatch, repository, ref):
    import save_serie_a_odds_snapshot as collector

    monkeypatch.setenv("GITHUB_RUN_ID", "789")
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "1")
    monkeypatch.setenv("GITHUB_SHA", "c" * 40)
    monkeypatch.setenv("GITHUB_REPOSITORY", repository)
    monkeypatch.setenv("GITHUB_REF", ref)
    monkeypatch.setattr(
        collector,
        "get_h2h_odds",
        lambda *_args, **_kwargs: pytest.fail("paid provider must not be called outside repository main"),
    )
    with pytest.raises(RuntimeError, match="restricted to the exact repository main branch"):
        collector.main()


def test_paid_collector_requires_run_identity_before_provider_call(monkeypatch):
    import save_serie_a_odds_snapshot as collector

    monkeypatch.delenv("GITHUB_RUN_ID", raising=False)
    monkeypatch.setenv("GITHUB_RUN_ATTEMPT", "1")
    monkeypatch.setenv("GITHUB_SHA", "c" * 40)
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setattr(
        collector,
        "get_h2h_odds",
        lambda *_args, **_kwargs: pytest.fail("paid provider must not be called without run identity"),
    )
    with pytest.raises(RuntimeError, match="run identity before provider access"):
        collector.main()


def test_manual_quote_workflow_uploads_only_metadata_receipt_and_remains_explicitly_paid_manual():
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github" / "workflows" / "serie-a-odds-snapshots.yml"
    ).read_text(encoding="utf-8")
    assert "workflow_dispatch:" in workflow
    assert "enable_paid_collection:" in workflow
    assert "default: false" in workflow
    assert "if: ${{ inputs.enable_paid_collection == true }}" in workflow
    assert "schedule:" not in workflow
    assert "if: success() && hashFiles('artifacts/serie_a_quote_receipt.json') != ''" in workflow
    # Verified upstream action.yml at these exact commits uses Node 24.
    assert "uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1" in workflow
    assert "uses: actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0" in workflow
    assert "uses: actions/upload-artifact@b7c566a772e6b6bfb58ed0dc250532a479d7789f" in workflow
    assert "uses: actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02" not in workflow
    assert "name: serie-a-quote-capture-receipt" in workflow
    assert "path: artifacts/serie_a_quote_receipt.json" in workflow
    assert "retention-days: 90" in workflow


def test_frozen_v2_shadow_test_workflow_uses_node24_pinned_actions():
    workflow = (
        Path(__file__).resolve().parents[1]
        / ".github" / "workflows" / "serie-a-frozen-v2-shadow-tests.yml"
    ).read_text(encoding="utf-8")
    assert "uses: actions/checkout@8e8c483db84b4bee98b60c0593521ed34d9990e8" in workflow
    assert "uses: actions/setup-python@83679a892e2d95755f2dac6acb0bfd1e9ac5d548" in workflow
    assert "uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683" not in workflow
    assert "uses: actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065" not in workflow
    assert "schedule:" not in workflow


def test_write_quote_receipt_is_atomic_and_round_trips(tmp_path):
    receipt, _raw, _digest = receipt_archive()
    path = write_quote_receipt(receipt, output_path=tmp_path / "receipt.json")
    assert path.is_file()
    assert json.loads(path.read_text(encoding="utf-8")) == receipt
    assert not (tmp_path / "receipt.json.tmp").exists()


@pytest.mark.parametrize(
    "created_at",
    [
        "2026-10-14T05:59:59Z",  # an upsert conflict returning an older row
        "2026-10-14T06:00:00Z",  # persistence equal to the quote snapshot
        "2026-10-14T08:00:00Z",  # persistence equal to kickoff
        "2026-10-14T08:00:01Z",  # persistence after kickoff
    ],
)
def test_receipt_rejects_noncausal_database_persistence_time(created_at):
    row = quote_row()
    row["created_at"] = created_at
    with pytest.raises(ValueError, match="snapshot < created_at < kickoff"):
        build_receipt([row])

def test_provider_update_manifest_is_market_level_timestamp_only_and_deterministic():
    metadata = provider_metadata_for_rows([quote_row()])
    entry = metadata["event-123"]
    assert len(entry["provider_updates"]) == 2
    assert len(entry["provider_update_manifest_sha256"]) == 64
    assert all(set(item) == {"bookmaker_key", "last_update_utc"} for item in entry["provider_updates"])
    assert "home_odds" not in json.dumps(entry)
    assert "1.92" not in json.dumps(entry)


def test_provider_update_manifest_rejects_missing_market_last_update():
    event = synthetic_events_for_rows([quote_row()])[0]
    event["bookmakers"][0]["markets"][0].pop("last_update")
    with pytest.raises(ValueError, match="explicit-offset provider last_update"):
        build_h2h_provider_update_metadata(
            [event], snapshot_time_utc=quote_row()["snapshot_time_utc"]
        )


def test_provider_update_manifest_rejects_naive_market_last_update():
    event = synthetic_events_for_rows([quote_row()])[0]
    event["bookmakers"][0]["markets"][0]["last_update"] = "2026-10-14T05:59:30"
    with pytest.raises(ValueError, match="explicit-offset provider last_update"):
        build_h2h_provider_update_metadata(
            [event], snapshot_time_utc=quote_row()["snapshot_time_utc"]
        )


def test_provider_update_manifest_rejects_market_update_after_snapshot():
    with pytest.raises(ValueError, match="after the local snapshot or kickoff"):
        provider_metadata_for_rows([quote_row()], update_offsets=(-10, -20))


def test_quote_receipt_rejects_provider_update_before_source_archive_completion():
    receipt, raw, digest = receipt_archive(update_offsets=(15 * 60 * 60, 15 * 60 * 60 + 10))
    with pytest.raises(ValueError, match="not strictly after the source archive job"):
        verify(raw, digest)


def test_quote_receipt_rejects_missing_provider_update_metadata():
    with pytest.raises(ValueError, match="provider update metadata fields are not exact"):
        _build_quote_receipt(
            [quote_row()],
            run_id=789,
            run_attempt=2,
            head_sha="c" * 40,
            provider_update_metadata_by_event={},
        )


def test_quote_receipt_verifier_rejects_naive_provider_market_timestamp():
    metadata = {
        "event-123": {
            "provider_updates": [{
                "bookmaker_key": "book-a",
                "last_update_utc": "2026-10-14T05:59:30",
            }],
            "provider_update_manifest_sha256": "0" * 64,
        }
    }
    with pytest.raises(ValueError, match="provider last_update must be an explicit-offset timestamp"):
        build_receipt([quote_row()], provider_update_metadata_by_event=metadata)



def test_quote_receipt_rejects_provider_update_manifest_tampering():
    metadata = provider_metadata_for_rows([quote_row()])
    metadata["event-123"]["provider_update_manifest_sha256"] = "0" * 64
    with pytest.raises(ValueError, match="manifest SHA-256 mismatch"):
        build_receipt([quote_row()], provider_update_metadata_by_event=metadata)


def test_paid_snapshot_builder_excludes_live_and_past_events():
    row = quote_row()
    event = synthetic_events_for_rows([row])[0]
    event["commence_time"] = "2026-10-14T05:59:00Z"
    assert build_snapshot_rows([event], row["snapshot_time_utc"]).empty

