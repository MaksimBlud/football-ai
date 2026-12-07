import inspect

import market_anchor_1x2_v2_prospective_evaluation as evaluation
from market_anchor_v2_artifact_privacy import require_private_repository_for_source_artifacts
from serie_a_v2_current_form_forward_capture import _current_gate_freshness, _fixture_identity_sha256


def _source_ids():
    return {
        (f"2026-01-{day:02d}", f"Home {day}", f"Away {day}")
        for day in range(1, 31)
    }


def _source_meta(identities):
    return {
        "current_source_fixture_identities": set(identities),
        "feature_source_gate_attestation": {
            "gate_fixture_identity_count": len(identities),
            "gate_fixture_identity_sha256": _fixture_identity_sha256(set(identities)),
        },
    }


def test_source_archive_is_fresh_when_quote_date_gate_matches_hash_verified_source():
    source_ids = _source_ids()
    result = _current_gate_freshness(
        set(source_ids),
        _source_meta(source_ids),
        before_date_exclusive="2026-02-01",
    )

    assert result["fresh"] is True
    assert result["reason"] == "MATCH"
    assert result["current_gate_identity_count"] == 30
    assert result["missing_identity_count"] == 0
    assert result["target_outcomes_read"] is False


def test_source_archive_is_rejected_when_a_completed_fixture_is_missing_before_quote():
    source_ids = _source_ids()
    current_gate = set(source_ids) | {("2026-01-31", "New Home", "New Away")}

    result = _current_gate_freshness(
        current_gate,
        _source_meta(source_ids),
        before_date_exclusive="2026-02-01",
    )

    assert result["fresh"] is False
    assert result["reason"] == "SOURCE_ARCHIVE_MISSING_CURRENT_GATE_FIXTURES"
    assert result["missing_identity_count"] == 1
    assert result["target_outcomes_read"] is False


def test_quote_date_cutoff_excludes_same_day_and_future_fixtures():
    source_ids = _source_ids()
    current_gate = set(source_ids) | {
        ("2026-02-01", "Same Day", "Home"),
        ("2026-02-02", "Future", "Home"),
    }

    result = _current_gate_freshness(
        current_gate,
        _source_meta(source_ids),
        before_date_exclusive="2026-02-01",
    )

    assert result["fresh"] is True
    assert result["current_gate_identity_count"] == 30


def test_source_freshness_rejects_malformed_metadata_identity_set():
    result = _current_gate_freshness(
        {("2026-01-01", "Home", 2)},
        _source_meta(_source_ids()),
        before_date_exclusive="2026-02-01",
    )

    assert result["fresh"] is False
    assert result["reason"] == "CURRENT_GATE_IDENTITIES_MALFORMED"


def test_private_storage_transport_cannot_be_injected_by_caller():
    assert "get" not in inspect.signature(
        require_private_repository_for_source_artifacts
    ).parameters
