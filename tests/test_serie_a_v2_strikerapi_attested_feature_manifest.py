from __future__ import annotations

import hashlib
import json
from unittest.mock import Mock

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
    "kickoff_utc": "2026-12-03T20:00:00+00:00",
}
SOURCE_RECEIPT = {
    "target_game_id": "740916",
    "target_home_team_id": "MNC-ID",
    "target_away_team_id": "ARS-ID",
    "target_kickoff_utc": KICKOFF,
    "quote_time_utc": QUOTE_TIME,
    "captured_at_utc": "2026-12-02T16:50:00Z",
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


def schedule_payload(source=None, *, response_received_at_utc=RESPONSE_RECEIVED):
    return witness.build_schedule_witness_payload(
        request_body(),
        response_body(),
        target_game_id="740916",
        response_received_at_utc=response_received_at_utc,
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


def install_inputs(monkeypatch, *, schedule_created=SCHEDULE_CREATED,
                   manifest_sha=MANIFEST_SHA,
                   response_received_at_utc=RESPONSE_RECEIVED,
                   source_captured_at_utc=SOURCE_RECEIPT["captured_at_utc"]):
    source = source_comment()
    source_verified = verified_source()
    payload = schedule_payload(
        source_verified,
        response_received_at_utc=response_received_at_utc,
    )
    schedule = schedule_comment(created_at=schedule_created, payload=payload)
    comments = {10: source, 11: schedule}
    source_receipt = dict(SOURCE_RECEIPT)
    source_receipt["captured_at_utc"] = source_captured_at_utc
    monkeypatch.setattr(
        attested,
        "_load_verified_source_receipt",
        lambda *args: (dict(source_receipt), {
            "manifest_sha256": manifest_sha,
        }),
    )
    monkeypatch.setattr(
        attested.schedule_witness,
        "fetch_github_comment",
        lambda session, *, token, repository, comment_id: comments[comment_id],
    )


def call_builder(*, feature_as_of=QUOTE_TIME, response_override=None,
                 response_received_at_utc=RESPONSE_RECEIVED):
    return attested.build_strikerapi_attested_frozen_feature_manifest_from_private_bundle(
        "/private/source",
        "history-1",
        source_witness_comment_id=10,
        schedule_witness_comment_id=11,
        schedule_request_body=request_body(),
        schedule_response_body=response_override or response_body(),
        target_game_id="740916",
        schedule_response_received_at_utc=response_received_at_utc,
        feature_as_of_utc=feature_as_of,
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        token="test-token",
        session=object(),
    )


def test_feature_builder_runs_only_after_real_source_and_schedule_witness_validation(monkeypatch):
    install_inputs(monkeypatch)
    builder = Mock(return_value=base_manifest())
    monkeypatch.setattr(
        attested,
        "build_strikerapi_frozen_feature_manifest_from_private_bundle",
        builder,
    )
    result = call_builder()

    builder.assert_called_once()
    _, kwargs = builder.call_args
    assert kwargs["scheduled_fixture"] == schedule_payload()["target_fixture"]
    assert kwargs["feature_as_of_utc"] == "2026-12-02T18:10:00+00:00"

    assert result["candidate_sha256"] == FROZEN_SHA
    assert result["feature_count"] == 19
    assert result["source_witness_authenticated"] is True
    assert result["schedule_witness_authenticated"] is True
    assert result["fixture_identity_authenticated"] is True
    assert result["schedule_witness_server_time_before_feature_as_of"] is True
    assert result["schedule_response_time_server_attested"] is False
    assert result["source_capture_time_server_attested"] is False
    assert result["source_witness_server_time_before_schedule_witness"] is True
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
    install_inputs(monkeypatch)
    builder = Mock(return_value=base_manifest())
    monkeypatch.setattr(
        attested,
        "build_strikerapi_frozen_feature_manifest_from_private_bundle",
        builder,
    )
    with pytest.raises(attested.AttestedFeatureManifestError, match="witnesses must verify"):
        call_builder(response_override=response_body() + b"\n")
    builder.assert_not_called()


def test_caller_observation_clock_is_not_mistaken_for_server_time_evidence(monkeypatch):
    # The client clock can be earlier than the source witness. The exact
    # schedule response is independently bounded by the later GitHub witness.
    client_observed = "2026-12-02T16:55:00Z"
    install_inputs(monkeypatch, response_received_at_utc=client_observed)
    builder = Mock(return_value=base_manifest())
    monkeypatch.setattr(
        attested,
        "build_strikerapi_frozen_feature_manifest_from_private_bundle",
        builder,
    )

    result = call_builder(response_received_at_utc=client_observed)

    builder.assert_called_once()
    assert result["source_witness_created_at_utc"] == "2026-12-02T17:00:00+00:00"
    assert result["schedule_witness_created_at_utc"] == "2026-12-02T18:05:00+00:00"
    assert result["schedule_response_received_at_utc"] == "2026-12-02T16:55:00+00:00"
    assert result["schedule_response_time_server_attested"] is False
    assert result["source_capture_time_server_attested"] is False
    assert result["source_witness_server_time_before_schedule_witness"] is True
    assert result["schedule_witness_server_time_before_feature_as_of"] is True


def test_source_capture_client_clock_is_diagnostic_not_a_server_time_gate(monkeypatch):
    install_inputs(monkeypatch, source_captured_at_utc="2026-12-02T17:05:00Z")
    builder = Mock(return_value=base_manifest())
    monkeypatch.setattr(
        attested,
        "build_strikerapi_frozen_feature_manifest_from_private_bundle",
        builder,
    )

    result = call_builder()

    builder.assert_called_once()
    assert result["source_capture_client_time_utc"] == "2026-12-02T17:05:00+00:00"
    assert result["source_capture_time_server_attested"] is False
    assert result["source_witness_created_at_utc"] == "2026-12-02T17:00:00+00:00"
    assert result["schedule_witness_created_at_utc"] == "2026-12-02T18:05:00+00:00"
    assert result["source_witness_server_time_before_schedule_witness"] is True


def test_schedule_server_witness_must_precede_feature_as_of(monkeypatch):
    install_inputs(monkeypatch, schedule_created="2026-12-02T18:11:00Z")
    builder = Mock(return_value=base_manifest())
    monkeypatch.setattr(
        attested,
        "build_strikerapi_frozen_feature_manifest_from_private_bundle",
        builder,
    )
    with pytest.raises(attested.AttestedFeatureManifestError, match="server-time order"):
        call_builder()
    builder.assert_not_called()


def test_source_witness_manifest_sha_must_match_reverified_private_bundle(monkeypatch):
    install_inputs(monkeypatch, manifest_sha="e" * 64)
    builder = Mock(return_value=base_manifest())
    monkeypatch.setattr(
        attested,
        "build_strikerapi_frozen_feature_manifest_from_private_bundle",
        builder,
    )
    with pytest.raises(attested.AttestedFeatureManifestError, match="witnesses must verify"):
        call_builder()
    builder.assert_not_called()


def test_feature_as_of_must_match_verified_source_quote_time(monkeypatch):
    install_inputs(monkeypatch)
    fetch = Mock()
    monkeypatch.setattr(attested.schedule_witness, "fetch_github_comment", fetch)
    builder = Mock(return_value=base_manifest())
    monkeypatch.setattr(
        attested,
        "build_strikerapi_frozen_feature_manifest_from_private_bundle",
        builder,
    )
    with pytest.raises(attested.AttestedFeatureManifestError, match="equal the verified source receipt"):
        call_builder(feature_as_of="2026-12-02T18:11:00Z")
    fetch.assert_not_called()
    builder.assert_not_called()



def test_full_attested_path_builds_real_frozen_manifest_from_verified_private_bundle(tmp_path, monkeypatch):
    """Exercise the real private-bundle verifier and frozen builder, not mocked stand-ins."""
    import io
    from datetime import datetime, timedelta, timezone
    from types import SimpleNamespace

    import serie_a_v2_strikerapi_private_capture as private_capture
    from serie_a_v2_strikerapi_frozen_feature_manifest import CARD_FEATURES as FROZEN_CARD_FEATURES

    # Synthetic fixture only: bypass the production rights HOLD inside this offline integration test.
    monkeypatch.setattr(
        private_capture,
        "require_strikerapi_source_capture_authorized",
        lambda endpoint: {"test_only_authorized": True},
    )

    quote_time = datetime.fromisoformat(QUOTE_TIME.replace("Z", "+00:00"))
    kickoff = datetime.fromisoformat(KICKOFF.replace("Z", "+00:00"))
    request_started = datetime(2026, 12, 2, 16, 45, tzinfo=timezone.utc)
    response_received = datetime(2026, 12, 2, 16, 50, tzinfo=timezone.utc)
    names = {"MNC-ID": "Manchester City", "ARS-ID": "Arsenal"}

    items = []
    expected_games = {}
    game_ids = [str(740900 + index) for index in range(10)]
    first_day = datetime(2026, 11, 20, tzinfo=timezone.utc)
    for index, game_id in enumerate(game_ids):
        match_day = (first_day + timedelta(days=index)).date().isoformat()
        if index % 2 == 0:
            home_id, away_id = "MNC-ID", "ARS-ID"
        else:
            home_id, away_id = "ARS-ID", "MNC-ID"
        home_goals = index % 3
        away_goals = (index + 1) % 3
        result = "H" if home_goals > away_goals else "A" if home_goals < away_goals else "D"
        item = {
            "game": {
                "game_id": game_id,
                "season": 2026,
                "date": match_day,
                "status": "final",
                "stage": "Regular Season",
                "competition": "Italian Serie A",
                "starts_at": f"{match_day}T18:00:00.000Z",
                "updated_at": "2026-12-02T16:00:00Z",
                "result": result,
                "home": {"team_id": home_id, "name": names[home_id], "score": home_goals},
                "away": {"team_id": away_id, "name": names[away_id], "score": away_goals},
            },
            "team_stats": [
                {
                    "team_id": home_id,
                    "home": True,
                    "goals": home_goals,
                    "corners": 4 + index % 4,
                    "yellow_cards": 1,
                    "red_cards": 0,
                },
                {
                    "team_id": away_id,
                    "home": False,
                    "goals": away_goals,
                    "corners": 2 + index % 3,
                    "yellow_cards": 2,
                    "red_cards": 0,
                },
            ],
            "odds": [{"bookmaker": "example", "home": 1.8, "draw": 3.5, "away": 4.2}],
        }
        items.append(item)
        expected_games[game_id] = {
            "expected_season": 2026,
            "expected_match_date": match_day,
            "expected_stage": "Regular Season",
            "expected_competition": "Italian Serie A",
            "expected_home_team_id": home_id,
            "expected_away_team_id": away_id,
            "expected_target_game_id": "740916",
            "expected_target_home_team_id": "MNC-ID",
            "expected_target_away_team_id": "ARS-ID",
            "quote_time_utc": quote_time,
            "target_kickoff_utc": kickoff,
        }

    raw_body = canonical({"data": {"games": items, "game_count": len(items), "not_found": []}})

    class RawBody:
        def __init__(self, body):
            self.stream = io.BytesIO(body)

        def read(self, size, decode_content=False):
            return self.stream.read(size)

    class Response:
        def __init__(self, body, url):
            self.status_code = 200
            self.headers = {
                "content-type": "application/json; charset=utf-8",
                "content-length": str(len(body)),
                "content-encoding": "identity",
            }
            self.url = url
            self.history = []
            self.raw = RawBody(body)
            self.request = None

        def close(self):
            return None

    class Session:
        def __init__(self):
            self.calls = []

        def post(self, url, **kwargs):
            self.calls.append((url, kwargs))
            response = Response(raw_body, url)
            response.request = SimpleNamespace(
                method="POST",
                url=url,
                body=kwargs.get("data"),
                headers=dict(kwargs.get("headers") or {}),
            )
            return response

    clock_values = iter((request_started, response_received))
    session = Session()
    captured = private_capture.capture_strikerapi_prequote_batch(
        game_ids,
        expected_games=expected_games,
        api_key="synthetic-test-key",
        private_dir=tmp_path / "private",
        session=session,
        clock=lambda: next(clock_values),
    )
    bundle_path = captured["private_capture"]["bundle_path"]
    digests = captured["private_capture"]
    assert len(session.calls) == 1
    assert digests["manifest_sha256"]

    source = source_comment(manifest_sha=digests["manifest_sha256"])
    verified_source = witness.verify_source_bundle_witness_comment(
        source,
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        manifest_sha256=digests["manifest_sha256"],
        target_fixture=SOURCE_FIXTURE,
    )
    schedule = schedule_comment(payload=witness.build_schedule_witness_payload(
        request_body(),
        response_body(),
        target_game_id="740916",
        response_received_at_utc=RESPONSE_RECEIVED,
        source_witness=verified_source,
        repository=REPOSITORY,
        issue_number=ISSUE,
    ))
    comments = {10: source, 11: schedule}
    monkeypatch.setattr(
        attested.schedule_witness,
        "fetch_github_comment",
        lambda session, *, token, repository, comment_id: comments[comment_id],
    )

    result = attested.build_strikerapi_attested_frozen_feature_manifest_from_private_bundle(
        bundle_path,
        game_ids[0],
        source_witness_comment_id=10,
        schedule_witness_comment_id=11,
        schedule_request_body=request_body(),
        schedule_response_body=response_body(),
        target_game_id="740916",
        schedule_response_received_at_utc=RESPONSE_RECEIVED,
        feature_as_of_utc=QUOTE_TIME,
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        token="synthetic-github-token",
        session=object(),
    )

    features = result["feature_manifest"]["features"]
    assert result["historical_match_rows"] == 10
    assert result["candidate_sha256"] == FROZEN_SHA
    assert result["feature_count"] == 19
    assert len(features) == 19
    assert all(features[name] is None for name in FROZEN_CARD_FEATURES)
    assert (
        result["feature_manifest"]["observed_frozen_feature_count"]
        + result["feature_manifest"]["median_imputed_frozen_feature_count"]
        == 19
    )
    assert result["source_bundle_manifest_sha256"] == digests["manifest_sha256"]
    assert result["source_witness_authenticated"] is True
    assert result["schedule_witness_authenticated"] is True
    assert result["fixture_identity_authenticated"] is True
    assert result["quote_capture_verified"] is False
    assert result["market_anchor_available"] is False
    assert result["shadow_inference_executed"] is False
    assert result["target_outcomes_read"] is False
    assert result["target_outcomes_scored"] is False
    assert result["evaluation_gate_open"] is False
    assert result["no_bet"] is True


def test_full_witnessed_quote_to_real_frozen_features_reverifies_both_private_bundles(tmp_path, monkeypatch):
    """Exercise real source/quote bundle capture and the real frozen feature builder.

    Only the external GitHub comment transport is stubbed. Provider HTTP responses
    are synthetic, so this test spends no StrikerAPI credits.
    """
    import io
    from datetime import datetime, timedelta, timezone
    from pathlib import Path
    from types import SimpleNamespace

    import serie_a_v2_strikerapi_at_time_quote_source_bundle as source_bundle
    import serie_a_v2_strikerapi_private_capture as private_capture
    import serie_a_v2_strikerapi_at_time_quote_capture as at_time_capture
    import serie_a_v2_strikerapi_schedule_witness as schedule_witness
    from serie_a_v2_strikerapi_frozen_feature_manifest import CARD_FEATURES as FROZEN_CARD_FEATURES

    # Synthetic provider responses only: production rights gate remains HOLD and is tested separately.
    monkeypatch.setattr(
        private_capture,
        "require_strikerapi_source_capture_authorized",
        lambda endpoint: {"test_only_authorized": True},
    )
    monkeypatch.setattr(
        at_time_capture,
        "require_strikerapi_quote_capture_authorized",
        lambda endpoint: {"test_only_authorized": True},
    )

    quote_time = datetime.fromisoformat(QUOTE_TIME.replace("Z", "+00:00"))
    kickoff = datetime.fromisoformat(KICKOFF.replace("Z", "+00:00"))
    source_request_started = datetime(2026, 12, 2, 16, 45, tzinfo=timezone.utc)
    source_response_received = datetime(2026, 12, 2, 16, 50, tzinfo=timezone.utc)
    names = {"MNC-ID": "Manchester City", "ARS-ID": "Arsenal"}

    items = []
    expected_games = {}
    game_ids = [str(740900 + index) for index in range(10)]
    first_day = datetime(2026, 11, 20, tzinfo=timezone.utc)
    for index, game_id in enumerate(game_ids):
        match_day = (first_day + timedelta(days=index)).date().isoformat()
        if index % 2 == 0:
            home_id, away_id = "MNC-ID", "ARS-ID"
        else:
            home_id, away_id = "ARS-ID", "MNC-ID"
        home_goals = index % 3
        away_goals = (index + 1) % 3
        result = "H" if home_goals > away_goals else "A" if home_goals < away_goals else "D"
        items.append({
            "game": {
                "game_id": game_id,
                "season": 2026,
                "date": match_day,
                "status": "final",
                "stage": "Regular Season",
                "competition": "Italian Serie A",
                "starts_at": f"{match_day}T18:00:00.000Z",
                "updated_at": "2026-12-02T16:00:00Z",
                "result": result,
                "home": {"team_id": home_id, "name": names[home_id], "score": home_goals},
                "away": {"team_id": away_id, "name": names[away_id], "score": away_goals},
            },
            "team_stats": [
                {
                    "team_id": home_id,
                    "home": True,
                    "goals": home_goals,
                    "corners": 4 + index % 4,
                    "yellow_cards": 1,
                    "red_cards": 0,
                },
                {
                    "team_id": away_id,
                    "home": False,
                    "goals": away_goals,
                    "corners": 2 + index % 3,
                    "yellow_cards": 2,
                    "red_cards": 0,
                },
            ],
            "odds": [{"bookmaker": "example", "home": 1.8, "draw": 3.5, "away": 4.2}],
        })
        expected_games[game_id] = {
            "expected_season": 2026,
            "expected_match_date": match_day,
            "expected_stage": "Regular Season",
            "expected_competition": "Italian Serie A",
            "expected_home_team_id": home_id,
            "expected_away_team_id": away_id,
            "expected_target_game_id": "740916",
            "expected_target_home_team_id": "MNC-ID",
            "expected_target_away_team_id": "ARS-ID",
            "quote_time_utc": quote_time,
            "target_kickoff_utc": kickoff,
        }

    source_raw_body = canonical({
        "data": {"games": items, "game_count": len(items), "not_found": []}
    })

    class RawBody:
        def __init__(self, body):
            self.stream = io.BytesIO(body)

        def read(self, size, decode_content=False):
            return self.stream.read(size)

    class Response:
        def __init__(self, body, url, request_kwargs):
            self.status_code = 200
            self.headers = {
                "content-type": "application/json; charset=utf-8",
                "content-length": str(len(body)),
                "content-encoding": "identity",
            }
            self.url = url
            self.history = []
            self.raw = RawBody(body)
            self.request = SimpleNamespace(
                method="POST",
                url=url,
                body=request_kwargs.get("data"),
                headers=dict(request_kwargs.get("headers") or {}),
            )

        def close(self):
            return None

    class SourceSession:
        def __init__(self):
            self.calls = []

        def post(self, url, **kwargs):
            self.calls.append((url, kwargs))
            return Response(source_raw_body, url, kwargs)

    source_clock = iter((source_request_started, source_response_received))
    source_session = SourceSession()
    source_capture = private_capture.capture_strikerapi_prequote_batch(
        game_ids,
        expected_games=expected_games,
        api_key="synthetic-source-key",
        private_dir=tmp_path / "private-source",
        session=source_session,
        clock=lambda: next(source_clock),
    )
    source_bundle_path = source_capture["private_capture"]["bundle_path"]
    source_digests = source_capture["private_capture"]
    source_archive_bytes = source_bundle._verified_source_bundle_zip(Path(source_bundle_path))
    source_archive_sha = hashlib.sha256(source_archive_bytes).hexdigest()
    source_receipt, verified_source_digests = source_bundle.source_capture._load_verified_source_receipt(
        source_bundle_path, game_ids[0]
    )
    assert verified_source_digests["manifest_sha256"] == source_digests["manifest_sha256"]

    source = source_comment(manifest_sha=source_digests["manifest_sha256"])
    verified_source = schedule_witness.verify_source_bundle_witness_comment(
        source,
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        manifest_sha256=source_digests["manifest_sha256"],
        target_fixture=SOURCE_FIXTURE,
    )
    schedule = schedule_comment(payload=schedule_payload(verified_source))
    comments = {10: source, 11: schedule}
    monkeypatch.setattr(
        schedule_witness,
        "fetch_github_comment",
        lambda session, *, token, repository, comment_id: comments[comment_id],
    )

    quote_response = {
        "data": {
            "game": {
                "game_id": "740916",
                "home": "MNC",
                "away": "ARS",
                "scheduled_start": KICKOFF,
            },
            "market": "moneyline",
            "label": "moneyline (home, draw, away)",
            "requested_time": QUOTE_TIME,
            "books": [
                {
                    "bookmaker": "Bet365",
                    "at_time": {
                        "captured_at": "2026-12-02T18:09:00Z",
                        "minutes_before_time": 1.0,
                        "line": None,
                        "prices": '{"home":"2.10","draw":"3.40","away":"3.60","opaque":"RAW_QUOTE_MUST_NOT_LEAK"}',
                    },
                    "closing": {
                        "captured_at": "2026-12-03T19:05:29.665Z",
                        "minutes_before_start": 54.5,
                        "line": None,
                        "prices": '{"home":"1.80","draw":"3.70","away":"4.80"}',
                    },
                    "line_change": None,
                    "implied_probability_change": {"home": -0.034, "away": 0.011, "draw": 0.024},
                    "same_capture": False,
                },
                {
                    "bookmaker": "888sport",
                    "at_time": {
                        "captured_at": "2026-12-02T18:08:00Z",
                        "minutes_before_time": 2.0,
                        "line": None,
                        "prices": '{"home":"2.12","draw":"3.35","away":"3.55"}',
                    },
                    "closing": {
                        "captured_at": "2026-12-03T19:05:29.665Z",
                        "minutes_before_start": 54.5,
                        "line": None,
                        "prices": '{"home":"1.82","draw":"3.65","away":"4.70"}',
                    },
                    "line_change": None,
                    "implied_probability_change": {"home": -0.021, "away": 0.009, "draw": 0.012},
                    "same_capture": False,
                },
            ],
            "count": 10,
            "note": "Synthetic at-time response; closing fields are deliberately later.",
        }
    }
    quote_raw_body = canonical(quote_response)

    class QuoteSession:
        def __init__(self):
            self.calls = []

        def post(self, url, **kwargs):
            self.calls.append((url, kwargs))
            return Response(quote_raw_body, url, kwargs)

    quote_request_started = datetime(2026, 12, 2, 18, 10, 5, tzinfo=timezone.utc)
    quote_response_received = datetime(2026, 12, 2, 18, 10, 6, tzinfo=timezone.utc)
    quote_clock = iter((quote_request_started, quote_response_received))
    quote_session = QuoteSession()

    def fake_quote_witness(_session, **kwargs):
        assert kwargs["source_manifest_sha256"] == source_digests["manifest_sha256"]
        assert kwargs["quote_source_archive_sha256"] == source_archive_sha
        assert len(kwargs["quote_manifest_sha256"]) == 64
        assert len(kwargs["quote_snapshots"]) == 2
        return {
            "comment_id": 12,
            "created_at_utc": "2026-12-02T18:11:00+00:00",
            "payload_sha256": "f" * 64,
            "proof": {
                "source_before_schedule_server_time_attested": True,
                "schedule_before_quote_server_time_attested": True,
                "quote_receipt_eligible_for_evaluation": False,
            },
        }

    monkeypatch.setattr(schedule_witness, "create_quote_bundle_witness", fake_quote_witness)

    result = source_bundle.capture_strikerapi_at_time_and_build_attested_v2_input(
        source_bundle_path,
        game_ids[0],
        schedule_request_body=request_body(),
        schedule_response_body=response_body(),
        schedule_response_received_at_utc=RESPONSE_RECEIVED,
        source_witness_comment_id=10,
        schedule_witness_comment_id=11,
        github_token="synthetic-github-token",
        github_session=object(),
        repository=REPOSITORY,
        issue_number=ISSUE,
        expected_author=AUTHOR,
        api_key="synthetic-quote-key",
        private_dir=tmp_path / "private-quotes",
        session=quote_session,
        clock=lambda: next(quote_clock),
    )

    features = result["feature_manifest"]["features"]
    assert len(source_session.calls) == 1
    assert len(quote_session.calls) == 1
    assert result["candidate_sha256"] == FROZEN_SHA
    assert result["feature_count"] == 19
    assert len(features) == 19
    assert all(features[name] is None for name in FROZEN_CARD_FEATURES)
    assert (
        result["feature_manifest"]["observed_frozen_feature_count"]
        + result["feature_manifest"]["median_imputed_frozen_feature_count"]
        == 19
    )
    assert result["source_bundle_manifest_sha256"] == source_digests["manifest_sha256"]
    assert result["source_bundle_archive_sha256"] == source_archive_sha
    assert result["quote_bundle_source_archive_sha256"] == source_archive_sha
    assert result["source_before_quote_verified"] is True
    assert result["schedule_witness_authenticated"] is True
    assert result["quote_capture_verified"] is True
    assert result["feature_manifest_verified"] is True
    assert result["quote_witness_comment_id"] == 12
    assert {row["bookmaker"] for row in result["bookmaker_captures"]} == {"Bet365", "888sport"}
    assert result["market_anchor_available"] is False
    assert result["shadow_inference_executed"] is False
    assert result["target_outcomes_read"] is False
    assert result["target_outcomes_scored"] is False
    assert result["evaluation_gate_open"] is False
    assert result["eligible_for_frozen_prospective_cohort"] is False
    assert result["eligible_for_product_publication"] is False
    assert result["no_bet"] is True
    assert result["the_odds_api_calls"] == 0
    assert result["supabase_writes"] == 0
    assert result["production_artifact_changes"] == 0
    assert result["training_or_promotion"] is False
    assert "RAW_QUOTE_MUST_NOT_LEAK" not in repr(result)
    assert "prices_raw" not in result
