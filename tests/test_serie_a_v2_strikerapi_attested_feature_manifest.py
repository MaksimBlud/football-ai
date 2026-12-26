from __future__ import annotations

import hashlib
import json
from unittest.mock import patch

import pytest

import serie_a_v2_strikerapi_attested_feature_manifest as attested
import serie_a_v2_strikerapi_schedule_witness as witness


REPOSITORY = "MaksimBlud/football-ai"
ISSUE = 777
AUTHOR = "MaksimBlud"
QUOTE_TIME = "2026-12-02T18:10:00Z"
KICKOFF = "2026-12-03T20:00:00Z"
RESPONSE_RECEIVED = "2026-12-02T18:00:00Z"
SOURCE_CREATED = "2026-12-02T17:00:00Z"
SCHEDULE_CREATED = "2026-12-02T18:05:00Z"
MANIFEST_SHA = "b" * 64
FROZEN_SHA = "a9d5abc2eee762991a5272d8bb530f76cd008b4b4a3eb48ff2072f374626ade6"

SOURCE_FIXTURE = {
    "game_id": "740916",
    "home_team_id": "MNC-ID",
    "away_team_id": "ARS-ID",
    "kickoff_utc": KICKOFF,
}
SOURCE_RECEIPT = {
    "target_game_id": "740916",
    "target_home_team_id": "MNC-ID",
    "target_away_team_id": "ARS-ID",
    "target_kickoff_utc": KICKOFF,
    "quote_time_utc": QUOTE_TIME,
}
DIGESTS = {"manifest_sha256": MANIFEST_SHA}


def canonical(value):
    return json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")


def request_body():
    return canonical({
        "league": "seriea",
        "season": 2026,
        "stage": "league",
        "status": "scheduled",
        "limit": 200,
        "offset": 0,
    })


def response_body():
    data = {
        "games": [{
            "game_id": "740916",
            "season": 2026,
            "stage": "Regular Season",
            "date": "2026-12-03",
            "starts_at": KICKOFF,
            "status": "scheduled",
            "status_detail": "Thu, Dec 3rd at 3:00 PM UTC",
            "home": {
                "team_id": "MNC-ID",
                "abbrev": "MNC",
                "name": "Manchester City",
                "score": None,
            },
            "away": {
                "team_id": "ARS-ID",
                "abbrev": "ARS",
                "name": "Arsenal",
                "score": None,
            },
            "result": None,
            "neutral_site": None,
            "venue": "Etihad Stadium",
            "city": "Manchester",
            "attendance": None,
            "updated_at": "2026-12-02T16:00:00Z",
            "shot_coverage": None,
        }],
        "count": 1,
        "next_offset": None,
        "summary": {
            "scope": "every final match the filters match, not only this page",
            "games": 0,
            "goals_per_game": 0,
            "over_1_5": 0,
            "over_2_5": 0,
            "over_3_5": 0,
            "both_teams_scored": 0,
            "home_win": 0,
            "draw": 0,
            "away_win": 0,
        },
    }
    return canonical({"data": data})


def source_comment(*, manifest_sha=MANIFEST_SHA):
    payload = {
        "schema_version": witness.SOURCE_WITNESS_SCHEMA,
        "kind": "SOURCE_BUNDLE",
        "repository": REPOSITORY,
        "issue_number": ISSUE,
        "bundle_manifest_sha256": manifest_sha,
        "target_fixture": SOURCE_FIXTURE,
    }
    return {
        "id": 10,
        "user": {"login": AUTHOR},
        "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
        "created_at": SOURCE_CREATED,
        "updated_at": SOURCE_CREATED,
        "body": witness.SOURCE_WITNESS_MARKER + "\n" + canonical(payload).decode("utf-8"),
    }


def verified_source():
    return witness.verify_source_bundle_witness_comment(
        source_comment(),
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        manifest_sha256=MANIFEST_SHA,
        target_fixture=SOURCE_FIXTURE,
    )


def schedule_payload(source=None):
    return witness.build_schedule_witness_payload(
        request_body(),
        response_body(),
        target_game_id="740916",
        response_received_at_utc=RESPONSE_RECEIVED,
        source_witness=source or verified_source(),
        repository=REPOSITORY,
        issue_number=ISSUE,
    )


def schedule_comment(*, created_at=SCHEDULE_CREATED, payload=None):
    payload = payload or schedule_payload()
    return {
        "id": 11,
        "user": {"login": AUTHOR},
        "issue_url": f"https://api.github.com/repos/{REPOSITORY}/issues/{ISSUE}",
        "created_at": created_at,
        "updated_at": created_at,
        "body": witness.SCHEDULE_WITNESS_MARKER + "\n" + canonical(payload).decode("utf-8"),
    }


def base_manifest():
    return {
        "candidate_sha256": FROZEN_SHA,
        "feature_count": 19,
        "source_bundle_verified": True,
        "source_before_quote_verified": True,
        "source_target_fixture_identity_verified": True,
        "schedule_witness_authenticated": False,
        "fixture_identity_authenticated": False,
        "quote_capture_verified": False,
        "market_anchor_available": False,
        "shadow_inference_executed": False,
        "target_outcomes_read": False,
        "target_outcomes_scored": False,
        "evaluation_gate_open": False,
        "eligible_for_frozen_prospective_cohort": False,
        "eligible_for_product_publication": False,
        "no_bet": True,
    }


def run_builder(monkeypatch, *, schedule_created=SCHEDULE_CREATED,
                response_override=None, manifest_sha=MANIFEST_SHA,
                feature_as_of=QUOTE_TIME):
    source = source_comment(manifest_sha=manifest_sha)
    source_verified = witness.verify_source_bundle_witness_comment(
        source,
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        manifest_sha256=manifest_sha,
        target_fixture=SOURCE_FIXTURE,
    )
    payload = schedule_payload(source_verified)
    schedule = schedule_comment(
        created_at=schedule_created,
        payload=payload,
    )
    comments = {10: source, 11: schedule}
    monkeypatch.setattr(
        attested,
        "_load_verified_source_receipt",
        lambda *args: (dict(SOURCE_RECEIPT), dict(DIGESTS)),
    )
    monkeypatch.setattr(
        attested.schedule_witness,
        "fetch_github_comment",
        lambda session, *, token, repository, comment_id: comments[comment_id],
    )
    feature_builder = monkeypatch.setattr(
        attested,
        "build_strikerapi_frozen_feature_manifest_from_private_bundle",
        lambda *args, **kwargs: base_manifest(),
    )
    result = attested.build_strikerapi_attested_frozen_feature_manifest_from_private_bundle(
        "/private/source",
        "history-1",
        source_witness_comment_id=10,
        schedule_witness_comment_id=11,
        schedule_request_body=request_body(),
        schedule_response_body=response_override or response_body(),
        target_game_id="740916",
        schedule_response_received_at_utc=RESPONSE_RECEIVED,
        feature_as_of_utc=feature_as_of,
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        token="test-token",
        session=object(),
    )
    return result


def test_feature_builder_runs_only_after_real_source_and_schedule_witness_validation(monkeypatch):
    with patch.object(
        attested,
        "build_strikerapi_frozen_feature_manifest_from_private_bundle",
        wraps=attested.build_strikerapi_frozen_feature_manifest_from_private_bundle,
    ) as unused:
        pass
    result = run_builder(monkeypatch)
    assert result["candidate_sha256"] == FROZEN_SHA
    assert result["feature_count"] == 19
    assert result["source_witness_authenticated"] is True
    assert result["schedule_witness_authenticated"] is True
    assert result["fixture_identity_authenticated"] is True
    assert result["schedule_witness_server_time_before_feature_as_of"] is True
    assert result["source_witness_comment_id"] == 10
    assert result["schedule_witness_comment_id"] == 11
    assert result["schedule_request_sha256"] == hashlib.sha256(request_body()).hexdigest()
    assert result["schedule_response_sha256"] == hashlib.sha256(response_body()).hexdigest()
    assert result["quote_capture_verified"] is False
    assert result["market_anchor_available"] is False
    assert result["shadow_inference_executed"] is False
    assert result["target_outcomes_read"] is False
    assert result["target_outcomes_scored"] is False
    assert result["evaluation_gate_open"] is False
    assert result["eligible_for_frozen_prospective_cohort"] is False
    assert result["eligible_for_product_publication"] is False
    assert result["no_bet"] is True
    assert result["paid_provider_requests"] == 0
    assert result["database_writes"] == 0
    assert result["production_artifact_changes"] == 0
    assert result["training_or_promotion"] is False


def test_modified_schedule_response_bytes_are_rejected_before_feature_build(monkeypatch):
    source = source_comment()
    source_verified = verified_source()
    payload = schedule_payload(source_verified)
    schedule = schedule_comment(payload=payload)
    comments = {10: source, 11: schedule}
    monkeypatch.setattr(
        attested,
        "_load_verified_source_receipt",
        lambda *args: (dict(SOURCE_RECEIPT), dict(DIGESTS)),
    )
    monkeypatch.setattr(
        attested.schedule_witness,
        "fetch_github_comment",
        lambda session, *, token, repository, comment_id: comments[comment_id],
    )
    builder = monkeypatch.spy(attested, "build_strikerapi_frozen_feature_manifest_from_private_bundle")
    with pytest.raises(attested.AttestedFeatureManifestError, match="witnesses must verify"):
        attested.build_strikerapi_attested_frozen_feature_manifest_from_private_bundle(
            "/private/source", "history-1",
            source_witness_comment_id=10, schedule_witness_comment_id=11,
            schedule_request_body=request_body(),
            schedule_response_body=response_body() + b"\n",
            target_game_id="740916",
            schedule_response_received_at_utc=RESPONSE_RECEIVED,
            feature_as_of_utc=QUOTE_TIME,
            repository=REPOSITORY, issue_number=ISSUE,
            expected_author=AUTHOR, token="test-token", session=object(),
        )
    builder.assert_not_called()


def test_schedule_server_witness_must_precede_feature_as_of(monkeypatch):
    source = source_comment()
    source_verified = verified_source()
    payload = schedule_payload(source_verified)
    schedule = schedule_comment(created_at="2026-12-02T18:11:00Z", payload=payload)
    comments = {10: source, 11: schedule}
    monkeypatch.setattr(
        attested,
        "_load_verified_source_receipt",
        lambda *args: (dict(SOURCE_RECEIPT), dict(DIGESTS)),
    )
    monkeypatch.setattr(
        attested.schedule_witness,
        "fetch_github_comment",
        lambda session, *, token, repository, comment_id: comments[comment_id],
    )
    builder = monkeypatch.spy(attested, "build_strikerapi_frozen_feature_manifest_from_private_bundle")
    with pytest.raises(attested.AttestedFeatureManifestError, match="server-time order"):
        attested.build_strikerapi_attested_frozen_feature_manifest_from_private_bundle(
            "/private/source", "history-1",
            source_witness_comment_id=10, schedule_witness_comment_id=11,
            schedule_request_body=request_body(), schedule_response_body=response_body(),
            target_game_id="740916",
            schedule_response_received_at_utc=RESPONSE_RECEIVED,
            feature_as_of_utc=QUOTE_TIME,
            repository=REPOSITORY, issue_number=ISSUE,
            expected_author=AUTHOR, token="test-token", session=object(),
        )
    builder.assert_not_called()


def test_source_witness_manifest_sha_must_match_reverified_private_bundle(monkeypatch):
    source = source_comment()
    schedule = schedule_comment()
    comments = {10: source, 11: schedule}
    monkeypatch.setattr(
        attested,
        "_load_verified_source_receipt",
        lambda *args: (dict(SOURCE_RECEIPT), {"manifest_sha256": "e" * 64}),
    )
    monkeypatch.setattr(
        attested.schedule_witness,
        "fetch_github_comment",
        lambda session, *, token, repository, comment_id: comments[comment_id],
    )
    builder = monkeypatch.spy(attested, "build_strikerapi_frozen_feature_manifest_from_private_bundle")
    with pytest.raises(attested.AttestedFeatureManifestError, match="witnesses must verify"):
        attested.build_strikerapi_attested_frozen_feature_manifest_from_private_bundle(
            "/private/source", "history-1",
            source_witness_comment_id=10, schedule_witness_comment_id=11,
            schedule_request_body=request_body(), schedule_response_body=response_body(),
            target_game_id="740916",
            schedule_response_received_at_utc=RESPONSE_RECEIVED,
            feature_as_of_utc=QUOTE_TIME,
            repository=REPOSITORY, issue_number=ISSUE,
            expected_author=AUTHOR, token="test-token", session=object(),
        )
    builder.assert_not_called()


def test_feature_as_of_must_match_verified_source_quote_time(monkeypatch):
    monkeypatch.setattr(
        attested,
        "_load_verified_source_receipt",
        lambda *args: (dict(SOURCE_RECEIPT), dict(DIGESTS)),
    )
    fetch = monkeypatch.spy(attested.schedule_witness, "fetch_github_comment")
    with pytest.raises(attested.AttestedFeatureManifestError, match="equal the verified source receipt"):
        attested.build_strikerapi_attested_frozen_feature_manifest_from_private_bundle(
            "/private/source", "history-1",
            source_witness_comment_id=10, schedule_witness_comment_id=11,
            schedule_request_body=request_body(), schedule_response_body=response_body(),
            target_game_id="740916",
            schedule_response_received_at_utc=RESPONSE_RECEIVED,
            feature_as_of_utc="2026-12-02T18:11:00Z",
            repository=REPOSITORY, issue_number=ISSUE,
            expected_author=AUTHOR, token="test-token", session=object(),
        )
    fetch.assert_not_called()
