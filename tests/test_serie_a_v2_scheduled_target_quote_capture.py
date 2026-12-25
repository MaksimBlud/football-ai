from __future__ import annotations

import hashlib
from datetime import datetime
from pathlib import Path

import pytest

import serie_a_v2_github_timestamp_witness as witness
import serie_a_v2_schedule_source_binding as binding
import serie_a_v2_strikerapi_scheduled_target_quote_capture as scheduled


REPOSITORY = "MaksimBlud/football-ai"
ISSUE = 987
AUTHOR = "MaksimBlud"
KICKOFF = "2027-01-02T11:30:00+00:00"
PDF = b"%PDF-1.4 synthetic pinned official schedule bytes"
MANIFEST_SHA = "b" * 64
SOURCE_RECEIPT = {
    "raw_response_sha256": "a" * 64,
    "captured_at_utc": "2026-12-20T09:00:00Z",
    "provider_updated_at_utc": "2026-12-20T08:55:00Z",
    "target_kickoff_utc": KICKOFF,
    "request_league": "seriea",
    "target_game_id": "game-123",
    "target_home_team_id": "team-1",
    "target_away_team_id": "team-2",
    "source_before_quote": True,
    "target_quote_is_pre_match": True,
    "provider_updated_before_capture": True,
}
TARGET_FIXTURE = {
    "game_id": "game-123",
    "home_team_id": "team-1",
    "away_team_id": "team-2",
    "kickoff_utc": KICKOFF,
}


def canonical(value):
    import json
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"),
        ensure_ascii=False, allow_nan=False,
    ).encode("utf-8")


def schedule_receipt():
    rows = [{
        "home": "CAGLIARI", "away": "GENOA",
        "kickoff_local": "02/01/2027 12:30", "kickoff_utc": KICKOFF,
    }]
    for index in range(9):
        rows.append({
            "home": f"HOME {index}", "away": f"AWAY {index}",
            "kickoff_local": "03/01/2027 15:00",
            "kickoff_utc": f"2027-01-03T{12 + index:02d}:00:00+00:00",
        })
    return {
        "schema_version": binding.SCHEDULE_RECEIPT_SCHEMA,
        "source_name": "Lega Serie A official match program",
        "source_url": binding.SOURCE_URL,
        "pdf_sha256": hashlib.sha256(PDF).hexdigest(),
        "page_number": 10,
        "current_matchday": 16,
        "target_matchday": 17,
        "document_printed_at_local": "2026-12-16T16:01:50+01:00",
        "document_printed_at_utc": "2026-12-16T15:01:50+00:00",
        "fixture_count": 10,
        "fixtures": rows,
        "target_fixture": {
            "home": "CAGLIARI", "away": "GENOA",
            "kickoff_local": "2027-01-02T12:30:00+01:00",
            "kickoff_utc": KICKOFF,
        },
        "server_time_attested": False,
        "schedule_receipt_eligible_for_quote": False,
        "target_outcomes_read": False,
    }


class FakeResponse:
    def __init__(self, url, payload, *, status=200, history=()):
        self.url = url
        self.payload = payload
        self.status_code = status
        self.history = history
        self.headers = {"Content-Type": "application/json"}
        self.closed = False

    def json(self):
        return self.payload

    def close(self):
        self.closed = True


class FakeStrikerApiSession:
    def post(self, *args, **kwargs):
        raise AssertionError("provider HTTP is patched in these offline tests")


class FakeGitHubSession:
    def __init__(self, comments, *, redirect_ids=()):
        self.comments = comments
        self.redirect_ids = set(redirect_ids)
        self.calls = []

    def get(self, url, **kwargs):
        self.calls.append(("GET", url, kwargs))
        comment_id = int(url.rsplit("/", 1)[1])
        return FakeResponse(
            url, self.comments[comment_id],
            history=(object(),) if comment_id in self.redirect_ids else (),
        )

    def post(self, url, **kwargs):
        self.calls.append(("POST", url, kwargs))
        raise AssertionError("quote witness publisher is patched in these offline tests")


def source_comment():
    payload = witness.build_witness_payload(
        kind="SOURCE_BUNDLE",
        repository=REPOSITORY,
        issue_number=ISSUE,
        bundle_manifest_sha256=MANIFEST_SHA,
        target_fixture=TARGET_FIXTURE,
    )
    return {
        "id": 10,
        "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
        "user": {"login": AUTHOR},
        "created_at": "2026-12-20T10:00:00Z",
        "updated_at": "2026-12-20T10:00:00Z",
        "body": witness.render_witness_body(payload),
    }


def verified_source(comment):
    return witness.verify_witness_comment(
        comment,
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        kind="SOURCE_BUNDLE",
        manifest_sha256=MANIFEST_SHA,
        target_fixture=TARGET_FIXTURE,
    )


def schedule_comment(source):
    official = schedule_receipt()["target_fixture"]
    provider_fixture = {
        **TARGET_FIXTURE,
        "home_team": official["home"],
        "away_team": official["away"],
    }
    payload = binding.build_schedule_source_binding_payload(
        canonical(schedule_receipt()), PDF, source, provider_fixture,
        repository=REPOSITORY, issue_number=ISSUE,
    )
    return {
        "id": 11,
        "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
        "user": {"login": AUTHOR},
        "created_at": "2026-12-20T10:01:00Z",
        "updated_at": "2026-12-20T10:01:00Z",
        "body": binding.render_schedule_binding_body(payload),
    }


def quote_witness(source, *, created_at="2026-12-20T10:03:00Z"):
    payload = witness.build_witness_payload(
        kind="QUOTE_BUNDLE",
        repository=REPOSITORY,
        issue_number=ISSUE,
        bundle_manifest_sha256="c" * 64,
        target_fixture=TARGET_FIXTURE,
        source_witness=source,
    )
    return {
        "comment_id": 12,
        "created_at_utc": created_at,
        "payload": payload,
        "payload_sha256": hashlib.sha256(canonical(payload)).hexdigest(),
    }


def valid_result(bundle_path, *, home_name="Cagliari", snapshot_time="2026-12-20T10:02:00Z"):
    return {
        "target_game_id": "game-123",
        "target_home_team_id": "team-1",
        "target_away_team_id": "team-2",
        "target_home_team_name": home_name,
        "target_away_team_name": "Genoa",
        "target_kickoff_utc": KICKOFF,
        "target_outcome_fields_used": False,
        "quote_receipt_eligible_for_evaluation": False,
        "snapshots": [{
            "captured_at_utc": snapshot_time,
            "bookmaker": "book-a",
            "home_ml": 100,
            "draw_ml": 250,
            "away_ml": 300,
        }],
        "private_capture": {"bundle_path": str(bundle_path)},
    }


def clock_values(*values):
    iterator = iter(values)
    return lambda: datetime.fromisoformat(next(iterator).replace("Z", "+00:00"))


def setup_capture(monkeypatch, tmp_path, *, schedule_created="2026-12-20T10:01:00Z",
                  source_captured_at_utc=SOURCE_RECEIPT["captured_at_utc"],
                  result=None, redirect_ids=()):
    monkeypatch.setattr(binding, "EXPECTED_PDF_SHA256", hashlib.sha256(PDF).hexdigest())
    schedule = schedule_receipt()
    monkeypatch.setattr(scheduled, "build_schedule_receipt", lambda pdf_bytes, target_home, target_away: schedule)
    source = source_comment()
    source_receipt = dict(SOURCE_RECEIPT)
    source_receipt["captured_at_utc"] = source_captured_at_utc
    source_verified = verified_source(source)
    schedule_c = schedule_comment(source_verified)
    schedule_c["created_at"] = schedule_created
    schedule_c["updated_at"] = schedule_created
    github = FakeGitHubSession({10: source, 11: schedule_c}, redirect_ids=redirect_ids)

    source_bundle = tmp_path / "source-bundle"
    source_bundle.mkdir()
    bundle = tmp_path / "private-quote-bundle"
    bundle.mkdir()
    (bundle / "manifest.json").write_bytes(b'{"private":"manifest"}')

    digests = {
        "manifest_sha256": MANIFEST_SHA,
        "request_body_sha256": "c" * 64,
        "response_body_sha256": "d" * 64,
        "validated_projection_sha256": "e" * 64,
    }
    monkeypatch.setattr(
        scheduled, "_load_verified_source_receipt",
        lambda path, game_id: (dict(source_receipt), dict(digests)),
    )
    monkeypatch.setattr(
        scheduled, "verify_private_target_quote_bundle",
        lambda path: {"manifest_sha256": "c" * 64},
    )
    published = []
    def fake_publish(session, **kwargs):
        kwargs["verify_bundle"]()
        published.append(True)
        return quote_witness(kwargs["source_witness"])
    monkeypatch.setattr(scheduled, "publish_bundle_witness", fake_publish)

    provider_sent = []
    selected_result = result or valid_result(bundle)
    def fake_capture(*args, **kwargs):
        for _ in range(3):
            kwargs["clock"]()
        provider_sent.append(True)
        return dict(selected_result)
    monkeypatch.setattr(scheduled, "capture_strikerapi_target_quote", fake_capture)

    output = scheduled.capture_strikerapi_scheduled_target_quote
    args = (source_bundle, "previous-game-001")
    kwargs = {
        "api_key": "test-key-not-persisted",
        "private_dir": tmp_path / "private-quotes",
        "strikerapi_session": FakeStrikerApiSession(),
        "github_session": github,
        "github_token": "test-github-token",
        "repository": REPOSITORY,
        "issue_number": ISSUE,
        "expected_author": AUTHOR,
        "source_witness_comment_id": 10,
        "schedule_binding_comment_id": 11,
        "schedule_receipt_bytes": canonical(schedule),
        "pdf_bytes": PDF,
        "clock": clock_values(
            "2026-12-20T10:01:30Z",
            "2026-12-20T10:01:40Z",
            "2026-12-20T10:02:30Z",
        ),
    }
    return output, args, kwargs, provider_sent, published, github


def test_source_age_guard_accepts_exact_24_hour_boundary():
    source = scheduled._utc("2026-12-20T10:00:00Z", "source")
    quote = scheduled._utc("2026-12-21T10:00:00Z", "quote")
    assert scheduled._source_age_seconds(source, quote) == 24 * 60 * 60


def test_source_age_guard_rejects_one_second_over_24_hours():
    source = scheduled._utc("2026-12-20T10:00:00Z", "source")
    quote = scheduled._utc("2026-12-21T10:00:01Z", "quote")
    with pytest.raises(scheduled.ScheduledTargetQuoteCaptureError, match="24-hour freshness limit"):
        scheduled._source_age_seconds(source, quote)


def test_source_age_guard_rejects_clock_before_source_capture():
    source = scheduled._utc("2026-12-20T10:00:01Z", "source")
    quote = scheduled._utc("2026-12-20T10:00:00Z", "quote")
    with pytest.raises(scheduled.ScheduledTargetQuoteCaptureError, match="24-hour freshness limit"):
        scheduled._source_age_seconds(source, quote)


def test_source_older_than_24_hours_blocks_before_provider_request(monkeypatch, tmp_path):
    output, args, kwargs, provider_sent, published, _ = setup_capture(
        monkeypatch, tmp_path, source_captured_at_utc="2026-12-19T09:00:00Z",
    )
    with pytest.raises(scheduled.ScheduledTargetQuoteCaptureError, match="24-hour freshness limit"):
        output(*args, **kwargs)
    assert provider_sent == []
    assert published == []


def test_source_capture_after_server_witness_blocks_before_provider_request(monkeypatch, tmp_path):
    output, args, kwargs, provider_sent, published, _ = setup_capture(
        monkeypatch, tmp_path, source_captured_at_utc="2026-12-20T10:00:01Z",
    )
    with pytest.raises(
        scheduled.ScheduledTargetQuoteCaptureError,
        match="source capture timestamp is after its GitHub server-time witness",
    ):
        output(*args, **kwargs)
    assert provider_sent == []
    assert published == []


def test_manual_capture_requires_verified_source_schedule_quote_identity_and_time_order(monkeypatch, tmp_path):
    output, args, kwargs, provider_sent, published, github = setup_capture(monkeypatch, tmp_path)
    result = output(*args, **kwargs)
    assert provider_sent == [True]
    assert published == [True]
    assert len(github.calls) == 2
    assert result["provider_quote_fixture_identity"]["provider_quote_fixture_identity_matches_official_schedule"] is True
    assert result["schedule_source_quote_proof"]["schedule_receipt_bound_to_source_bundle"] is True
    assert result["schedule_source_quote_proof"]["quote_receipt_eligible_for_evaluation"] is False
    assert result["quote_receipt_eligible_for_evaluation"] is False
    assert result["target_outcomes_read"] is False
    freshness = result["source_freshness_proof"]
    assert freshness["max_source_age_seconds"] == 24 * 60 * 60
    assert freshness["source_capture_precedes_source_server_witness"] is True
    assert freshness["freshness_checked_at_preflight_request_and_response"] is True
    assert len(freshness["source_age_samples_seconds"]) == 3
    assert freshness["latest_source_age_seconds_at_quote"] == max(freshness["source_age_samples_seconds"])


def test_schedule_witness_after_preflight_blocks_before_provider_request(monkeypatch, tmp_path):
    output, args, kwargs, provider_sent, published, _ = setup_capture(
        monkeypatch, tmp_path, schedule_created="2026-12-20T10:04:00Z",
    )
    with pytest.raises(scheduled.ScheduledTargetQuoteCaptureError, match="after the schedule witness"):
        output(*args, **kwargs)
    assert provider_sent == []
    assert published == []


def test_provider_team_name_mismatch_blocks_quote_witness_publication(monkeypatch, tmp_path):
    output, args, kwargs, provider_sent, published, _ = setup_capture(monkeypatch, tmp_path)
    selected_bundle = Path(kwargs["private_dir"]).parent / "private-quote-bundle"
    def mismatched_capture(*a, **k):
        for _ in range(3):
            k["clock"]()
        return valid_result(selected_bundle, home_name="Inter")
    monkeypatch.setattr(scheduled, "capture_strikerapi_target_quote", mismatched_capture)
    with pytest.raises(scheduled.ScheduledTargetQuoteCaptureError, match="do not match the official schedule"):
        output(*args, **kwargs)
    assert published == []


def test_quote_snapshot_before_schedule_witness_blocks_quote_witness_publication(monkeypatch, tmp_path):
    output, args, kwargs, provider_sent, published, _ = setup_capture(monkeypatch, tmp_path)
    selected_bundle = Path(kwargs["private_dir"]).parent / "private-quote-bundle"
    def early_snapshot_capture(*a, **k):
        for _ in range(3):
            k["clock"]()
        return valid_result(selected_bundle, snapshot_time="2026-12-20T10:00:30Z")
    monkeypatch.setattr(scheduled, "capture_strikerapi_target_quote", early_snapshot_capture)
    with pytest.raises(scheduled.ScheduledTargetQuoteCaptureError, match="follow the schedule witness"):
        output(*args, **kwargs)
    assert published == []


def test_github_redirect_blocks_before_provider_request(monkeypatch, tmp_path):
    output, args, kwargs, provider_sent, published, _ = setup_capture(
        monkeypatch, tmp_path, redirect_ids=(10,),
    )
    with pytest.raises(scheduled.ScheduledTargetQuoteCaptureError, match="without redirects"):
        output(*args, **kwargs)
    assert provider_sent == []
    assert published == []


def test_edited_source_witness_blocks_before_provider_request(monkeypatch, tmp_path):
    output, args, kwargs, provider_sent, published, github = setup_capture(monkeypatch, tmp_path)
    github.comments[10]["updated_at"] = "2026-12-20T10:00:01Z"
    with pytest.raises(scheduled.ScheduledTargetQuoteCaptureError, match="source-bundle GitHub"):
        output(*args, **kwargs)
    assert provider_sent == []
    assert published == []
