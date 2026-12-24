import hashlib
import json

import pytest

from serie_a_v2_github_timestamp_witness import (
    API_BASE,
    MARKER,
    GitHubTimeWitnessError,
    build_witness_payload,
    create_github_timestamp_witness,
    publish_bundle_witness,
    render_witness_body,
    verify_source_quote_timestamp_order,
    verify_witness_comment,
)

REPO = "MaksimBlud/football-ai"
ISSUE = 1252
OWNER = "MaksimBlud"
SOURCE_SHA = "a" * 64
QUOTE_SHA = "b" * 64
FIXTURE = {
    "game_id": "game-123",
    "home_team_id": "team-1",
    "away_team_id": "team-2",
    "kickoff_utc": "2027-01-02T18:00:00Z",
}


def comment(comment_id, kind, manifest_sha, created_at, source_witness=None):
    payload = build_witness_payload(
        kind=kind, repository=REPO, issue_number=ISSUE,
        bundle_manifest_sha256=manifest_sha, target_fixture=FIXTURE,
        source_witness=source_witness,
    )
    return {
        "id": comment_id,
        "user": {"login": OWNER},
        "issue_url": f"{API_BASE}/repos/{REPO}/issues/{ISSUE}",
        "created_at": created_at,
        "updated_at": created_at,
        "body": render_witness_body(payload),
    }


def verify_source(raw, sha=SOURCE_SHA):
    return verify_witness_comment(
        raw, repository=REPO, issue_number=ISSUE, expected_author=OWNER,
        kind="SOURCE_BUNDLE", manifest_sha256=sha, target_fixture=FIXTURE,
    )


def verify_quote(raw, source, sha=QUOTE_SHA):
    return verify_witness_comment(
        raw, repository=REPO, issue_number=ISSUE, expected_author=OWNER,
        kind="QUOTE_BUNDLE", manifest_sha256=sha, target_fixture=FIXTURE,
        source_witness=source,
    )


def valid_pair():
    source_raw = comment(1001, "SOURCE_BUNDLE", SOURCE_SHA, "2026-12-24T10:00:00Z")
    source = verify_source(source_raw)
    quote_raw = comment(1002, "QUOTE_BUNDLE", QUOTE_SHA, "2026-12-24T10:07:00Z", source)
    quote = verify_quote(quote_raw, source)
    return source_raw, source, quote_raw, quote


def test_source_witness_posts_only_manifest_hash_and_public_fixture_identity():
    raw, verified, _, _ = valid_pair()
    assert verified["comment_id"] == 1001
    assert verified["created_at_utc"] == "2026-12-24T10:00:00+00:00"
    body = raw["body"].lower()
    assert "odds" not in body
    assert "price" not in body
    assert "response.bin" not in body
    assert "home_goals" not in body


def test_quote_witness_binds_exact_source_comment_and_payload_digest():
    _, source, quote_raw, quote = valid_pair()
    assert quote["payload"]["source_witness_comment_id"] == source["comment_id"]
    assert quote["payload"]["source_witness_payload_sha256"] == source["payload_sha256"]
    assert quote_raw["updated_at"] == quote_raw["created_at"]


def test_source_quote_snapshot_and_kickoff_times_are_independently_ordered():
    _, source, _, quote = valid_pair()
    proof = verify_source_quote_timestamp_order(
        source, quote,
        [
            {"captured_at_utc": "2026-12-24T10:02:00Z"},
            {"captured_at_utc": "2026-12-24T10:06:00Z"},
        ],
        kickoff_utc=FIXTURE["kickoff_utc"],
    )
    assert proof["source_before_quote_server_time_attested"] is True
    assert proof["quote_bundle_existed_before_kickoff_server_time_attested"] is True
    assert proof["quote_receipt_eligible_for_evaluation"] is False


@pytest.mark.parametrize("bad_time", [
    "2026-12-24T09:59:59Z",
    "2026-12-24T10:00:00Z",
    "2026-12-24T10:07:01Z",
    "2027-01-02T18:00:00Z",
])
def test_quote_snapshots_outside_witness_window_are_rejected(bad_time):
    _, source, _, quote = valid_pair()
    with pytest.raises(GitHubTimeWitnessError):
        verify_source_quote_timestamp_order(
            source, quote, [{"captured_at_utc": bad_time}],
            kickoff_utc=FIXTURE["kickoff_utc"],
        )


def test_quote_witness_after_kickoff_is_rejected():
    source_raw = comment(1001, "SOURCE_BUNDLE", SOURCE_SHA, "2026-12-24T10:00:00Z")
    source = verify_source(source_raw)
    quote_raw = comment(1002, "QUOTE_BUNDLE", QUOTE_SHA, "2027-01-02T18:00:01Z", source)
    quote = verify_quote(quote_raw, source)
    with pytest.raises(GitHubTimeWitnessError):
        verify_source_quote_timestamp_order(
            source, quote, [{"captured_at_utc": "2026-12-24T10:02:00Z"}],
            kickoff_utc=FIXTURE["kickoff_utc"],
        )


@pytest.mark.parametrize("mutation", [
    lambda c: c.update({"updated_at": "2026-12-24T10:01:00Z"}),
    lambda c: c["user"].update({"login": "not-owner"}),
    lambda c: c.update({"issue_url": f"{API_BASE}/repos/{REPO}/issues/999"}),
    lambda c: c.update({"body": c["body"].replace(SOURCE_SHA, "f" * 64)}),
])
def test_tampered_or_untrusted_comments_are_rejected(mutation):
    raw = comment(1001, "SOURCE_BUNDLE", SOURCE_SHA, "2026-12-24T10:00:00Z")
    mutation(raw)
    with pytest.raises(GitHubTimeWitnessError):
        verify_source(raw)


def test_duplicate_json_keys_are_rejected():
    raw = comment(1001, "SOURCE_BUNDLE", SOURCE_SHA, "2026-12-24T10:00:00Z")
    raw["body"] = MARKER + '\n{"kind":"SOURCE_BUNDLE","kind":"QUOTE_BUNDLE"}'
    with pytest.raises(GitHubTimeWitnessError):
        verify_source(raw)


def test_witness_author_must_be_repository_owner():
    raw = comment(1001, "SOURCE_BUNDLE", SOURCE_SHA, "2026-12-24T10:00:00Z")
    with pytest.raises(GitHubTimeWitnessError):
        verify_witness_comment(
            raw, repository=REPO, issue_number=ISSUE, expected_author="other",
            kind="SOURCE_BUNDLE", manifest_sha256=SOURCE_SHA, target_fixture=FIXTURE,
        )


class FakeResponse:
    def __init__(self, status, url, data):
        self.status_code = status
        self.url = url
        self.history = []
        self.headers = {"Content-Type": "application/json"}
        self._data = data

    def json(self):
        return self._data


class FakeSession:
    def __init__(self, response_comment):
        self.response_comment = response_comment
        self.calls = []

    def post(self, url, **kwargs):
        self.calls.append(("POST", url, kwargs))
        return FakeResponse(201, url, {"id": self.response_comment["id"]})

    def get(self, url, **kwargs):
        self.calls.append(("GET", url, kwargs))
        return FakeResponse(200, url, self.response_comment)


def test_create_witness_posts_only_hashes_and_rereads_server_timestamp():
    raw = comment(1001, "SOURCE_BUNDLE", SOURCE_SHA, "2026-12-24T10:00:00Z")
    session = FakeSession(raw)
    result = create_github_timestamp_witness(
        session, token="ephemeral-test-token", kind="SOURCE_BUNDLE",
        repository=REPO, issue_number=ISSUE, expected_author=OWNER,
        manifest_sha256=SOURCE_SHA, target_fixture=FIXTURE,
    )
    assert result["comment_id"] == 1001
    assert [call[0] for call in session.calls] == ["POST", "GET"]
    posted_body = session.calls[0][2]["json"]["body"]
    assert SOURCE_SHA in posted_body
    assert "ephemeral-test-token" not in posted_body
    assert "home_ml" not in posted_body
    assert "response.bin" not in posted_body
    assert session.calls[0][2]["allow_redirects"] is False


def test_publish_bundle_witness_runs_existing_verifier_before_hashing(tmp_path):
    manifest = tmp_path / "manifest.json"
    manifest.write_bytes(b'{"private":"manifest-bytes"}')
    expected_sha = hashlib.sha256(manifest.read_bytes()).hexdigest()
    raw = comment(1001, "SOURCE_BUNDLE", expected_sha, "2026-12-24T10:00:00Z")
    session = FakeSession(raw)
    calls = []

    result = publish_bundle_witness(
        session, token="ephemeral-test-token", manifest_path=manifest,
        verify_bundle=lambda: calls.append("verified"), kind="SOURCE_BUNDLE",
        repository=REPO, issue_number=ISSUE, expected_author=OWNER,
        target_fixture=FIXTURE,
    )
    assert calls == ["verified"]


def test_private_bundle_witness_verifier_rechecks_both_manifests_and_exact_fixture(tmp_path, monkeypatch):
    import sys
    import types

    source_bundle = tmp_path / "source-bundle"
    quote_bundle = tmp_path / "quote-bundle"
    source_bundle.mkdir(mode=0o700)
    quote_bundle.mkdir(mode=0o700)
    source_manifest = b'{"source":"private-bundle-v1"}'
    (source_bundle / "manifest.json").write_bytes(source_manifest)
    source_validated = {
        "matches": {
            "game-123": {
                "source_receipt": {
                    "target_game_id": FIXTURE["game_id"],
                    "target_home_team_id": FIXTURE["home_team_id"],
                    "target_away_team_id": FIXTURE["away_team_id"],
                    "target_kickoff_utc": FIXTURE["kickoff_utc"],
                }
            }
        }
    }
    (source_bundle / "validated.json").write_text(json.dumps(source_validated), encoding="utf-8")
    quote_manifest = {
        "source_bundle_path": str(source_bundle.resolve()),
        "source_game_id": "game-123",
    }
    quote_manifest_bytes = json.dumps(quote_manifest, sort_keys=True, separators=(",", ":")).encode()
    (quote_bundle / "manifest.json").write_bytes(quote_manifest_bytes)
    quote_validated = {
        "target_game_id": FIXTURE["game_id"],
        "target_home_team_id": FIXTURE["home_team_id"],
        "target_away_team_id": FIXTURE["away_team_id"],
        "target_kickoff_utc": FIXTURE["kickoff_utc"],
        "snapshots": [{"captured_at_utc": "2026-12-24T10:03:00Z"}],
    }
    (quote_bundle / "validated.json").write_text(json.dumps(quote_validated), encoding="utf-8")
    fake_capture = types.SimpleNamespace(
        verify_private_capture_bundle=lambda path: {"response_body_sha256": "d" * 64}
    )
    fake_quote = types.SimpleNamespace(
        verify_private_target_quote_bundle=lambda path: {"response_body_sha256": "f" * 64}
    )
    monkeypatch.setitem(sys.modules, "serie_a_v2_strikerapi_private_capture", fake_capture)
    monkeypatch.setitem(sys.modules, "serie_a_v2_strikerapi_target_quote_capture", fake_quote)

    source_sha = hashlib.sha256(source_manifest).hexdigest()
    quote_sha = hashlib.sha256(quote_manifest_bytes).hexdigest()
    source_raw = comment(4001, "SOURCE_BUNDLE", source_sha, "2026-12-24T10:00:00Z")
    source_verified = verify_source(source_raw, source_sha)
    quote_raw = comment(4002, "QUOTE_BUNDLE", quote_sha, "2026-12-24T10:05:00Z", source_verified)
    from serie_a_v2_github_timestamp_witness import verify_private_bundle_time_witnesses
    proof = verify_private_bundle_time_witnesses(
        source_bundle, quote_bundle, source_raw, quote_raw,
        repository=REPO, issue_number=ISSUE, expected_author=OWNER,
    )
    assert proof["source_before_quote_server_time_attested"] is True
    assert proof["quote_bundle_existed_before_kickoff_server_time_attested"] is True
    assert proof["source_response_sha256"] == "d" * 64
    assert proof["quote_response_sha256"] == "f" * 64
    assert proof["quote_receipt_eligible_for_evaluation"] is False


def test_private_bundle_witness_verifier_rejects_wrong_source_bundle_path(tmp_path, monkeypatch):
    import sys
    import types

    source_bundle = tmp_path / "source"
    other_source = tmp_path / "other-source"
    quote_bundle = tmp_path / "quote"
    for path in (source_bundle, other_source, quote_bundle):
        path.mkdir(mode=0o700)
        (path / "manifest.json").write_text("{}", encoding="utf-8")
        (path / "validated.json").write_text("{}", encoding="utf-8")
    (quote_bundle / "manifest.json").write_text(
        json.dumps({"source_bundle_path": str(other_source.resolve()), "source_game_id": "game-123"}),
        encoding="utf-8",
    )
    fake_capture = types.SimpleNamespace(verify_private_capture_bundle=lambda path: {})
    fake_quote = types.SimpleNamespace(verify_private_target_quote_bundle=lambda path: {})
    monkeypatch.setitem(sys.modules, "serie_a_v2_strikerapi_private_capture", fake_capture)
    monkeypatch.setitem(sys.modules, "serie_a_v2_strikerapi_target_quote_capture", fake_quote)
    from serie_a_v2_github_timestamp_witness import verify_private_bundle_time_witnesses
    with pytest.raises(GitHubTimeWitnessError):
        verify_private_bundle_time_witnesses(
            source_bundle, quote_bundle, {}, {},
            repository=REPO, issue_number=ISSUE, expected_author=OWNER,
        )
