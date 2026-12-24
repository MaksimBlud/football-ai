from __future__ import annotations

import ast
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pytest

from serie_a_v2_strikerapi_team_identity import (
    MERGED_SCHEMA_VERSION,
    TEAM_COUNT,
    TeamIdentityError,
    canonicalize_serie_a_team_name,
    merge_strikerapi_team_identity_manifests,
    validate_strikerapi_team_identity_response,
    verify_strikerapi_team_identity_manifest,
)


UTC = timezone.utc
START = datetime(2026, 12, 1, 9, 0, tzinfo=UTC)
RECEIVED = datetime(2026, 12, 1, 9, 0, 2, tzinfo=UTC)
QUOTE = datetime(2026, 12, 1, 10, 0, tzinfo=UTC)
NAMES = [
    "Inter", "Milan", "Roma", "Verona", "Atalanta BC",
    "Bologna", "Cagliari", "Como", "Cremonese", "Fiorentina",
    "Genoa", "Juventus", "Lazio", "Lecce", "Napoli",
    "Parma", "Pisa", "Sassuolo", "Torino", "Udinese",
]


def request_bytes(season: int = 2026) -> bytes:
    return json.dumps(
        {"league": "seriea", "season": season},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def response_bytes(season: int = 2026, names: list[str] | None = None) -> bytes:
    selected = names or NAMES
    teams = [
        {"team_id": str(100 + index), "abbrev": f"T{index:02d}", "name": name}
        for index, name in enumerate(selected)
    ]
    return json.dumps(
        {"data": {"season": season, "teams": teams, "count": len(teams)}},
        sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def validate(
    *,
    season: int = 2026,
    names: list[str] | None = None,
    request: bytes | None = None,
    response: bytes | None = None,
    request_started: datetime = START,
    response_received: datetime = RECEIVED,
    method: str = "POST",
    path: str = "/v1/list_teams",
) -> dict:
    raw_request = request if request is not None else request_bytes(season)
    raw_response = response if response is not None else response_bytes(season, names)
    return validate_strikerapi_team_identity_response(
        raw_request,
        raw_response,
        expected_request_sha256=hashlib.sha256(raw_request).hexdigest(),
        expected_response_sha256=hashlib.sha256(raw_response).hexdigest(),
        request_method=method,
        request_path=path,
        request_started_at_utc=request_started,
        response_received_at_utc=response_received,
        expected_season=season,
    )


def test_valid_identity_response_is_hashed_and_reduced_to_team_ids_and_canonical_names():
    manifest = validate()
    assert manifest["team_count"] == TEAM_COUNT
    assert manifest["season"] == 2026
    assert manifest["request"]["league"] == "seriea"
    assert manifest["source_receipt"]["identity_only"] is True
    assert manifest["source_receipt"]["outcome_fields_read"] is False
    assert manifest["source_receipt"]["odds_fields_read"] is False
    assert manifest["team_names_by_id"]["100"] == "Inter Milan"
    assert manifest["team_names_by_id"]["101"] == "AC Milan"
    assert manifest["team_names_by_id"]["102"] == "AS Roma"
    assert manifest["team_names_by_id"]["103"] == "Hellas Verona"
    assert manifest["team_names_by_id"]["104"] == "Atalanta"
    assert len(manifest["manifest_sha256"]) == 64
    assert set(manifest["teams"][0]) == {
        "team_id", "abbrev", "provider_name", "canonical_name"
    }


def test_identity_map_uses_the_same_alias_literal_as_the_frozen_v2_manifest():
    root = Path(__file__).resolve().parents[1]
    source = (root / "serie_a_v2_asof_feature_manifest.py").read_text(encoding="utf-8")
    parsed = ast.parse(source)
    assignment = next(
        node for node in parsed.body
        if isinstance(node, ast.Assign)
        and any(isinstance(target, ast.Name) and target.id == "V2_HISTORICAL_TEAM_ALIASES" for target in node.targets)
    )
    assert ast.literal_eval(assignment.value) == {
        "Atalanta BC": "Atalanta"
    }
    assert canonicalize_serie_a_team_name("Inter") == "Inter Milan"
    assert canonicalize_serie_a_team_name("Milan") == "AC Milan"
    assert canonicalize_serie_a_team_name("Roma") == "AS Roma"
    assert canonicalize_serie_a_team_name("Verona") == "Hellas Verona"
    assert canonicalize_serie_a_team_name("Atalanta BC") == "Atalanta"


def test_manifest_verification_checks_sha_and_required_team_ids():
    manifest = validate()
    mapping = verify_strikerapi_team_identity_manifest(
        manifest,
        expected_sha256=manifest["manifest_sha256"],
        required_team_ids=["100", "119"],
        quote_time_utc=QUOTE,
    )
    assert mapping["100"] == "Inter Milan"
    assert len(mapping) == TEAM_COUNT


def test_manifest_capture_must_precede_target_quote():
    manifest = validate()
    with pytest.raises(TeamIdentityError, match="must precede"):
        verify_strikerapi_team_identity_manifest(
            manifest, quote_time_utc=RECEIVED
        )


def test_manifest_tampering_is_rejected():
    manifest = validate()
    manifest["team_names_by_id"]["100"] = "Roma"
    with pytest.raises(TeamIdentityError, match="manifest SHA-256 mismatch"):
        verify_strikerapi_team_identity_manifest(manifest)


def test_wrong_request_or_response_sha_is_rejected():
    raw_request = request_bytes()
    raw_response = response_bytes()
    with pytest.raises(TeamIdentityError, match="request-body SHA-256 mismatch"):
        validate_strikerapi_team_identity_response(
            raw_request, raw_response,
            expected_request_sha256="0" * 64,
            expected_response_sha256=hashlib.sha256(raw_response).hexdigest(),
            request_method="POST", request_path="/v1/list_teams",
            request_started_at_utc=START, response_received_at_utc=RECEIVED,
            expected_season=2026,
        )
    with pytest.raises(TeamIdentityError, match="response-body SHA-256 mismatch"):
        validate_strikerapi_team_identity_response(
            raw_request, raw_response,
            expected_request_sha256=hashlib.sha256(raw_request).hexdigest(),
            expected_response_sha256="0" * 64,
            request_method="POST", request_path="/v1/list_teams",
            request_started_at_utc=START, response_received_at_utc=RECEIVED,
            expected_season=2026,
        )


@pytest.mark.parametrize(
    ("method", "path", "message"),
    [
        ("GET", "/v1/list_teams", "method must be POST"),
        ("POST", "/v1/get_game", "path must be /v1/list_teams"),
    ],
)
def test_wrong_method_or_path_fails_closed(method, path, message):
    with pytest.raises(TeamIdentityError, match=message):
        validate(method=method, path=path)


def test_request_must_contain_only_explicit_serie_a_league_and_season():
    extra = json.dumps(
        {"league": "seriea", "season": 2026, "game_ids": ["1"]},
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    with pytest.raises(TeamIdentityError, match="exactly league and season"):
        validate(request=extra)
    wrong_league = json.dumps(
        {"league": "soccer", "season": 2026},
        sort_keys=True,
        separators=(",", ":"),
    ).encode()
    with pytest.raises(TeamIdentityError, match="explicitly seriea"):
        validate(request=wrong_league)


def test_request_and_response_seasons_must_match_expected_season():
    with pytest.raises(TeamIdentityError, match="request season"):
        validate(season=2026, request=request_bytes(2025))
    with pytest.raises(TeamIdentityError, match="response season"):
        validate(season=2026, response=response_bytes(2025))


def test_wrong_team_count_duplicate_ids_abbreviations_and_canonical_names_fail():
    with pytest.raises(TeamIdentityError, match="exactly 20"):
        validate(names=NAMES[:-1])
    duplicate_ids = json.loads(response_bytes())
    duplicate_ids["data"]["teams"][1]["team_id"] = duplicate_ids["data"]["teams"][0]["team_id"]
    raw = json.dumps(duplicate_ids, sort_keys=True, separators=(",", ":")).encode()
    with pytest.raises(TeamIdentityError, match="duplicate team IDs"):
        validate(response=raw)
    duplicate_abbrev = json.loads(response_bytes())
    duplicate_abbrev["data"]["teams"][1]["abbrev"] = duplicate_abbrev["data"]["teams"][0]["abbrev"]
    raw = json.dumps(duplicate_abbrev, sort_keys=True, separators=(",", ":")).encode()
    with pytest.raises(TeamIdentityError, match="duplicate team abbreviations"):
        validate(response=raw)
    duplicate_names = list(NAMES)
    duplicate_names[1] = "Inter Milan"
    with pytest.raises(TeamIdentityError, match="duplicate canonical team names"):
        validate(names=duplicate_names)


def test_outcome_or_odds_fields_are_rejected_without_projecting_them():
    payload = json.loads(response_bytes())
    payload["data"]["teams"][0]["score"] = 2
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    with pytest.raises(TeamIdentityError, match="outcome/odds field"):
        validate(response=raw)
    payload = json.loads(response_bytes())
    payload["data"]["odds"] = []
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    with pytest.raises(TeamIdentityError, match="outcome/odds field"):
        validate(response=raw)


def test_duplicate_json_keys_and_non_finite_numbers_are_rejected():
    duplicate = b'{"league":"seriea","league":"soccer","season":2026}'
    with pytest.raises(TeamIdentityError, match="duplicate JSON key"):
        validate(request=duplicate)
    payload = json.loads(response_bytes())
    payload["data"]["teams"][0]["color_value"] = float("nan")
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()
    with pytest.raises(TeamIdentityError, match="non-finite"):
        validate(response=raw)


def test_invalid_capture_clock_is_rejected():
    with pytest.raises(TeamIdentityError, match="cannot be later"):
        validate(request_started=RECEIVED, response_received=START)
    with pytest.raises(TeamIdentityError, match="explicit UTC offset"):
        validate(request_started="2026-12-01T09:00:00", response_received=RECEIVED)


def test_multiple_season_manifests_merge_only_when_ids_keep_the_same_identity():
    first = validate(season=2025)
    second = validate(season=2026)
    merged = merge_strikerapi_team_identity_manifests(
        [first, second],
        required_team_ids=["100", "119"],
        quote_time_utc=QUOTE,
    )
    assert merged["schema_version"] == MERGED_SCHEMA_VERSION
    assert merged["seasons"] == [2025, 2026]
    assert merged["team_names_by_id"]["100"] == "Inter Milan"
    assert merged["team_count"] == TEAM_COUNT
    assert len(merged["source_manifest_sha256s"]) == 2
    assert len(merged["manifest_sha256"]) == 64


def test_provider_team_id_reuse_with_a_different_club_is_rejected():
    first = validate(season=2025)
    second_names = list(NAMES)
    second_names[0] = "Bologna"
    second_names[5] = "Inter"
    second = validate(season=2026, names=second_names)
    with pytest.raises(TeamIdentityError, match="reused a team ID"):
        merge_strikerapi_team_identity_manifests([first, second])


def test_required_unknown_team_id_and_duplicate_season_are_rejected():
    manifest = validate()
    with pytest.raises(TeamIdentityError, match="missing required team IDs"):
        verify_strikerapi_team_identity_manifest(manifest, required_team_ids=["missing"])
    with pytest.raises(TeamIdentityError, match="duplicate season"):
        merge_strikerapi_team_identity_manifests([manifest, manifest])


def _resign_manifest(manifest: dict) -> dict:
    value = dict(manifest)
    value.pop("manifest_sha256", None)
    canonical = json.dumps(
        value, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False
    ).encode("utf-8")
    value["manifest_sha256"] = hashlib.sha256(canonical).hexdigest()
    return value


def test_outcome_field_at_response_envelope_level_is_rejected():
    wrapped = {
        "data": json.loads(response_bytes())["data"],
        "result": "H",
    }
    raw = json.dumps(wrapped, sort_keys=True, separators=(",", ":")).encode()
    with pytest.raises(TeamIdentityError, match="outcome/odds field"):
        validate(response=raw)


def test_manifest_verifier_rechecks_capture_clock_consistency():
    manifest = validate()
    manifest["source_receipt"]["request_started_at_utc"] = "2026-12-01T09:00:03Z"
    manifest = _resign_manifest(manifest)
    with pytest.raises(TeamIdentityError, match="request start cannot be later"):
        verify_strikerapi_team_identity_manifest(manifest)


def test_manifest_verifier_rechecks_response_season():
    manifest = validate()
    manifest["response"]["season"] = 2025
    manifest = _resign_manifest(manifest)
    with pytest.raises(TeamIdentityError, match="response receipt season mismatch"):
        verify_strikerapi_team_identity_manifest(manifest)


def test_merged_manifest_retains_each_season_capture_receipt():
    first = validate(season=2025)
    second = validate(season=2026)
    merged = merge_strikerapi_team_identity_manifests([first, second])
    assert [item["season"] for item in merged["source_receipts"]] == [2025, 2026]
    assert [item["captured_at_utc"] for item in merged["source_receipts"]] == [
        RECEIVED.isoformat().replace("+00:00", "Z"),
        RECEIVED.isoformat().replace("+00:00", "Z"),
    ]
