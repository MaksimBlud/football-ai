from datetime import datetime, timezone

import pytest

import market_anchor_1x2_v2_completed_fixture_gate as gate
import market_anchor_v2_direct_access as direct_access


class ExplodingClient:
    def table(self, *_args, **_kwargs):
        raise AssertionError("Supabase client must not be touched before access preflight")


def _allow_context(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")


def test_direct_completed_fixture_reader_is_default_denied_before_rights_or_supabase(monkeypatch):
    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)
    calls = []
    monkeypatch.setattr(direct_access, "require_v2_live_inference_access", lambda: calls.append("rights"))

    with pytest.raises(PermissionError, match="default-denied"):
        gate.read_completed_fixture_gate(ExplodingClient())

    assert calls == []


def test_direct_completed_fixture_reader_requires_canonical_main_before_rights(monkeypatch):
    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "another/repository")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/feature")
    calls = []
    monkeypatch.setattr(direct_access, "require_v2_live_inference_access", lambda: calls.append("rights"))

    with pytest.raises(PermissionError, match="canonical repository on main"):
        gate.read_completed_fixture_gate(ExplodingClient())

    assert calls == []


def test_direct_completed_fixture_reader_requires_provider_rights_before_supabase(monkeypatch):
    _allow_context(monkeypatch)
    calls = []

    def deny_rights():
        calls.append("rights")
        raise PermissionError("provider inference rights denied")

    monkeypatch.setattr(direct_access, "require_v2_live_inference_access", deny_rights)

    with pytest.raises(PermissionError, match="provider inference rights denied"):
        gate.read_completed_fixture_gate(ExplodingClient())

    assert calls == ["rights"]


def test_direct_completed_fixture_reader_runs_rights_before_identity_query(monkeypatch):
    _allow_context(monkeypatch)
    calls = []
    expected = ({("2026-12-01", "Home", "Away")}, {"target_outcomes_read": False})
    monkeypatch.setattr(direct_access, "require_v2_live_inference_access", lambda: calls.append("rights"))
    monkeypatch.setattr(
        gate,
        "_read_completed_fixture_gate_at",
        lambda client, *, captured_at: (
            calls.append(("query", captured_at)),
            expected,
        )[1],
    )
    monkeypatch.setattr(
        gate,
        "_now_utc",
        lambda: datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc),
    )

    result = gate.read_completed_fixture_gate(object())

    assert result == expected
    assert calls == [
        "rights",
        ("query", datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)),
    ]
