"""Canonical-repository binding for direct original-V2 rights gates."""
import pytest

import market_anchor_v2_direct_access as direct_access


@pytest.mark.parametrize(
    "gate,rights_module,rights_name",
    [
        (
            direct_access.require_v2_inference_access,
            "market_anchor_v2_source_rights",
            "require_personal_research_inference_scope",
        ),
        (
            direct_access.require_v2_source_capture_access,
            "market_anchor_v2_source_capture_rights",
            "require_personal_research_source_capture_scope",
        ),
    ],
)
def test_direct_access_rejects_noncanonical_repository_before_rights_or_privacy(
    monkeypatch, gate, rights_module, rights_name
):
    import importlib
    rights = importlib.import_module(rights_module)
    import market_anchor_v2_artifact_privacy as privacy

    monkeypatch.setenv("GITHUB_REPOSITORY", "attacker/other-private-repo")
    monkeypatch.setattr(
        rights, rights_name,
        lambda: pytest.fail("provider rights must not be checked for a noncanonical repository"),
    )
    monkeypatch.setattr(
        privacy, "require_private_repository_for_source_artifacts",
        lambda **_kwargs: pytest.fail("privacy lookup must not target a caller-selected repository"),
    )

    with pytest.raises(PermissionError, match="exact canonical MaksimBlud/football-ai"):
        gate()


@pytest.mark.parametrize(
    "gate,rights_module,rights_name",
    [
        (
            direct_access.require_v2_inference_access,
            "market_anchor_v2_source_rights",
            "require_personal_research_inference_scope",
        ),
        (
            direct_access.require_v2_source_capture_access,
            "market_anchor_v2_source_capture_rights",
            "require_personal_research_source_capture_scope",
        ),
    ],
)
def test_direct_access_binds_private_storage_check_to_canonical_repository(
    monkeypatch, gate, rights_module, rights_name
):
    import importlib
    rights = importlib.import_module(rights_module)
    import market_anchor_v2_artifact_privacy as privacy

    calls = []
    monkeypatch.setenv("GITHUB_REPOSITORY", direct_access.EXPECTED_SOURCE_REPOSITORY)
    monkeypatch.setattr(
        rights, rights_name,
        lambda: calls.append("rights") or {"scope_status": "SYNTHETIC_TEST_ONLY"},
    )

    def private_check(*, repository=None):
        import os
        calls.append(("privacy", repository, os.environ.get("GITHUB_REPOSITORY")))
        assert repository == direct_access.EXPECTED_SOURCE_REPOSITORY
        assert os.environ.get("GITHUB_REPOSITORY") == direct_access.EXPECTED_SOURCE_REPOSITORY
        return {"private": True, "storage_policy": "SYNTHETIC_TEST_ONLY"}

    monkeypatch.setattr(privacy, "require_private_repository_for_source_artifacts", private_check)
    result = gate()

    assert calls == [
        "rights",
        (
            "privacy",
            direct_access.EXPECTED_SOURCE_REPOSITORY,
            direct_access.EXPECTED_SOURCE_REPOSITORY,
        ),
    ]
    assert result["artifact_privacy"]["private"] is True
