from datetime import datetime
import inspect
from pathlib import Path

import ast
import json
from types import SimpleNamespace
from typing import Any

import pytest

from market_anchor_v2_source_rights import DEFAULT_RIGHTS_MANIFEST_PATH, require_personal_research_inference_scope

ROOT = Path(__file__).resolve().parents[1]
WORKFLOW = ROOT / ".github" / "workflows" / "market-anchor-1x2-v2-prospective-evaluation.yml"

PROSPECTIVE_GITHUB_API = "https://api.github.com/repos/MaksimBlud/football-ai"


def _load_prospective_github_json():
    source_path = ROOT / "market_anchor_1x2_v2_prospective_evaluation.py"
    tree = ast.parse(source_path.read_text(encoding="utf-8"))
    function = next(
        node for node in tree.body
        if isinstance(node, ast.FunctionDef) and node.name == "_github_json"
    )
    isolated = ast.Module(body=[function], type_ignores=[])
    namespace = {
        "GITHUB_API": PROSPECTIVE_GITHUB_API,
        "requests": SimpleNamespace(get=lambda *_args, **_kwargs: None),
        "Any": Any,
    }
    exec(compile(ast.fix_missing_locations(isolated), str(source_path), "exec"), namespace)
    return namespace["_github_json"]



def test_prospective_evaluation_workflow_is_main_only_and_has_no_schedule_or_paid_provider():
    text = WORKFLOW.read_text(encoding="utf-8")
    trigger = text.split("concurrency:", 1)[0]
    assert "workflow_dispatch:" in trigger
    assert "workflow_run:" in trigger
    assert "Serie A V2 Current-Form Forward-Only Preview" in trigger
    assert "schedule:" not in trigger
    assert "pull_request:" not in trigger
    assert "push:" not in trigger
    assert "The Odds API" not in text
    assert "odds-api" not in text.lower()
    assert "  actions: read" in text and "  contents: read" in text
    job = text.split("  evaluate-market-only:", 1)[1]
    guard = "if: " + "$" + "{{ github.ref == 'refs/heads/main' &&"
    assert guard in job and job.index(guard) < job.index("    env:")
    assert "github.event_name == 'workflow_dispatch'" in job
    assert "github.event_name == 'workflow_run'" in job
    assert "github.event.workflow.path == '.github/workflows/serie-a-v2-current-form-forward-preview.yml'" in job
    assert "github.event.workflow_run.event == 'schedule'" in job
    assert "github.event.workflow_run.event == 'workflow_dispatch'" in job
    assert "github.event.workflow_run.event == 'workflow_run'" in job
    assert "github.event_name != 'workflow_run'" not in job
    assert "github.event.workflow_run.event != 'pull_request'" not in job
    assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in text
    job_header = job.split("    steps:", 1)[0]
    assert "SUPABASE_URL:" not in job_header
    assert "SUPABASE_KEY:" not in job_header
    assert "GITHUB_TOKEN:" not in job_header
    live_step = job.split(
        "      - name: Verify source-before-quote artifacts and evaluate only after the frozen gate",
        1,
    )[1].split("      - name: Archive metrics-only research report", 1)[0]
    assert "if: " + "$" + "{{ env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' && github.event_name != 'push' && github.ref == 'refs/heads/main' }}" in live_step
    assert "SUPABASE_URL: " + "$" + "{{ secrets.SUPABASE_URL }}" in live_step
    assert "SUPABASE_KEY: " + "$" + "{{ secrets.SUPABASE_KEY }}" in live_step
    assert "GITHUB_TOKEN: " + "$" + "{{ github.token }}" in live_step
    assert "GITHUB_REPOSITORY: " + "$" + "{{ github.repository }}" in job
    assert "market_anchor_v2_artifact_privacy.py" in job
    assert "market_anchor_1x2_v2_prospective_evaluation.py" in job
    upload_step = job.split("      - name: Archive metrics-only research report", 1)[1]
    assert "if: " + "$" + "{{ success() && env.MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED == 'true' && github.event_name != 'push' && github.ref == 'refs/heads/main' }}" in upload_step
    assert "actions/upload-artifact@ea165f8d65b6e75b540449e92b4886f43607fa02" in upload_step
    assert "actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683" in job
    assert "actions/setup-python@a26af69be951a213d495a4c3e4e4022e16d87065" in job
    assert "retention-days: 90" in job



def test_source_preflight_and_outcome_evaluator_share_one_gate_snapshot():
    script = (ROOT / "market_anchor_1x2_v2_prospective_evaluation.py").read_text(encoding="utf-8")
    assert "read_completed_primary_event_identities" not in script
    assert "current_gate = " not in script
    assert "def verify_source_preflight(completed_identities, gate_attestation, _required_archives):" in script
    assert "preflight=verify_source_preflight" in script
    assert "current_gate_identities=set(completed_identities)" in script



def test_live_evaluation_checks_ai_usage_rights_before_external_reads():
    script = (ROOT / "market_anchor_1x2_v2_prospective_evaluation.py").read_text(encoding="utf-8")
    main = script[script.index("def main()"):]
    guard = main.find("require_personal_research_inference_scope()")
    assert guard >= 0
    for side_effect in ("from supabase import create_client", "run_live_evaluation("):
        position = main.find(side_effect)
        assert position >= 0
        assert guard < position


def test_current_policy_blocks_live_v2_evaluation_without_provider_issued_inference_scope():
    manifest = json.loads(DEFAULT_RIGHTS_MANIFEST_PATH.read_text(encoding="utf-8"))
    assert manifest["research_inference_permitted"] is False
    assert manifest["provider_issued_ai_inference_license"] is False
    assert manifest["commercial_use_permitted"] is False
    assert manifest["public_product_use_permitted"] is False
    with pytest.raises(PermissionError, match="frozen-inference scope remains unresolved"):
        require_personal_research_inference_scope(DEFAULT_RIGHTS_MANIFEST_PATH)


class _ProspectiveGithubJsonResponse:
    def __init__(self, url, status_code, payload=None):
        self.url = url
        self.status_code = status_code
        self.payload = payload
        self.json_called = False

    def json(self):
        self.json_called = True
        return self.payload


def test_push_triggered_forward_run_is_rejected_by_artifact_verifier():
    from market_anchor_1x2_v2_prospective_evaluation import verify_forward_run
    from market_anchor_1x2_v2_forward_artifact_adapter import FORWARD_WORKFLOW_NAME, FORWARD_WORKFLOW_PATH

    url = PROSPECTIVE_GITHUB_API + "/actions/runs/789"
    response = _ProspectiveGithubJsonResponse(url, 200, {
        "id": 789,
        "path": FORWARD_WORKFLOW_PATH + "@refs/heads/main",
        "name": FORWARD_WORKFLOW_NAME,
        "head_branch": "main",
        "head_sha": "c" * 40,
        "status": "completed",
        "conclusion": "success",
        "event": "push",
        "created_at": "2026-10-19T05:20:00Z",
        "updated_at": "2026-10-19T05:32:00Z",
    })
    artifact = {
        "run_id": 789,
        "head_sha": "c" * 40,
        "created_at": datetime.fromisoformat("2026-10-19T05:31:30+00:00"),
    }

    with pytest.raises(ValueError, match="exact successful main V2 forward workflow"):
        verify_forward_run(artifact, "read-only-test-token", get=lambda _url, **_kwargs: response)


def test_prospective_github_api_json_disables_redirects_and_rejects_302_before_body_read():
    github_json = _load_prospective_github_json()
    url = PROSPECTIVE_GITHUB_API + "/actions/artifacts?per_page=1"
    response = _ProspectiveGithubJsonResponse(url, 302, {"artifacts": []})
    request = {}

    def fake_get(request_url, **kwargs):
        request["url"] = request_url
        request.update(kwargs)
        return response

    with pytest.raises(RuntimeError, match="HTTP 302"):
        github_json(url, "read-only-test-token", get=fake_get)

    assert request["url"] == url
    assert request["allow_redirects"] is False
    assert response.json_called is False


def test_prospective_github_api_json_rejects_unexpected_response_url():
    github_json = _load_prospective_github_json()
    url = PROSPECTIVE_GITHUB_API + "/actions/runs/123"
    response = _ProspectiveGithubJsonResponse("https://attacker.example/forged", 200, {"id": 123})
    request = {}

    def fake_get(request_url, **kwargs):
        request["allow_redirects"] = kwargs.get("allow_redirects")
        return response

    with pytest.raises(ValueError, match="response URL mismatch"):
        github_json(url, "read-only-test-token", get=fake_get)

    assert request["allow_redirects"] is False
    assert response.json_called is False


def test_prospective_github_api_json_accepts_exact_http_200_without_redirects():
    github_json = _load_prospective_github_json()
    url = PROSPECTIVE_GITHUB_API + "/actions/artifacts?per_page=1"
    response = _ProspectiveGithubJsonResponse(url, 200, {"artifacts": []})
    request = {}

    def fake_get(request_url, **kwargs):
        request["allow_redirects"] = kwargs.get("allow_redirects")
        return response

    assert github_json(url, "read-only-test-token", get=fake_get) == {"artifacts": []}
    assert request["allow_redirects"] is False
    assert response.json_called is True


def test_live_market_only_bridge_uses_guarded_runner_and_lazy_outcome_callback(monkeypatch):
    import hashlib

    import market_anchor_1x2_v2_prospective_evaluation as live

    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setattr(live, "require_personal_research_inference_scope", lambda: None)
    monkeypatch.setattr(
        live,
        "require_private_repository_for_source_artifacts",
        lambda repository, token: {
            "repository": repository,
            "private": True,
            "storage_policy": "PRIVATE_GITHUB_ACTIONS_ARTIFACTS",
        },
    )

    rows = []
    candidates = []
    for index in range(30):
        row = {
            "match_date": "2026-11-01",
            "home_team": f"Home {index:02d}",
            "away_team": f"Away {index:02d}",
            "kickoff_utc": f"2026-11-01T{index % 24:02d}:00:00Z",
            "source_artifact_id": 999,
            "source_archive_sha256": "b" * 64,
        }
        rows.append(row)
        candidates.append({
            "row": row,
            "provenance": {"source_artifact_id": 999},
        })

    raw_archive = b"synthetic-forward-artifact"
    artifact = {
        "artifact_id": 123,
        "sha256": hashlib.sha256(raw_archive).hexdigest(),
        "created_at_utc": "2026-11-01T12:00:00Z",
    }
    forward_run = {"run_id": 456, "head_sha": "a" * 40}
    embedded_source = {999: b"synthetic-source-archive"}
    verified_source_sha = "b" * 64
    captured = {}
    call_order = []

    monkeypatch.setattr(live, "discover_forward_artifacts", lambda token, get: [artifact])
    monkeypatch.setattr(live, "verify_forward_run", lambda item, token, get: forward_run)
    monkeypatch.setattr(live, "get_archive", lambda artifact_id, token, get: raw_archive)
    monkeypatch.setattr(live, "extract_forward_artifact", lambda raw: ({}, embedded_source))
    monkeypatch.setattr(
        live, "normalize_forward_report",
        lambda report, forward_artifact_id, forward_run: candidates,
    )
    monkeypatch.setattr(
        live, "select_first_eligible_forecasts",
        lambda items: (items, {"selected": len(items)}),
    )
    monkeypatch.setattr(
        live, "verify_source_artifacts_for_candidates",
        lambda items, token, current_gate_identities, get: {999: verified_source_sha},
    )

    def evaluate_market_only(
        client, selected_rows, *, _authorization, preflight, on_outcome_read
    ):
        assert _authorization is live._LIVE_RUNNER_INTERNAL_AUTHORITY
        captured["client"] = client
        captured["selected_rows"] = list(selected_rows)
        identities = {
            (row["match_date"], row["home_team"], row["away_team"])
            for row in selected_rows
        }
        proof = preflight(
            identities,
            {
                "selected_columns": ["match_date", "home_team", "away_team"],
                "completed_fixture_identity_sha256": "c" * 64,
            },
            {999: "b" * 64},
        )
        assert proof["verified_source_archive_sha256"] == {999: verified_source_sha}
        call_order.append("source_preflight")
        on_outcome_read()
        call_order.append("lazy_outcome_read")
        return {
            "status": "EVALUATED_MARKET_ONLY_DIAGNOSTIC",
            "target_outcomes_read": True,
            "target_outcomes_scored": True,
            "scored_forecasts": len(identities),
        }

    monkeypatch.setattr(
        live, "_evaluate_live_market_only_from_supabase_unchecked", evaluate_market_only
    )

    client = object()
    report = live.run_live_evaluation(
        client,
        "read-only-test-token",
        get=lambda *_args, **_kwargs: None,
    )

    expected_identities = {
        (row["match_date"], row["home_team"], row["away_team"])
        for row in rows
    }
    assert report["status"] == "EVALUATED_MARKET_ONLY_DIAGNOSTIC"
    assert report["target_outcomes_read"] is True
    assert captured["client"] is client
    assert captured["selected_rows"] == rows
    assert call_order == ["source_preflight", "lazy_outcome_read"]
    assert report["source_archives_reverified"] == 1
    assert report["source_archive_sha256"] == {"999": verified_source_sha}
    assert report["selected_unique_fixture_forecasts"] == len(expected_identities)



class _PrivateRepositoryResponse:
    def __init__(self, private):
        self.status_code = 200
        self.url = PROSPECTIVE_GITHUB_API
        self.private = private

    def json(self):
        return {"full_name": "MaksimBlud/football-ai", "private": self.private}


def test_public_repository_blocks_before_forward_artifact_listing_or_supabase_reads(monkeypatch):
    import market_anchor_1x2_v2_prospective_evaluation as live
    import market_anchor_v2_artifact_privacy as privacy

    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setattr(live, "require_personal_research_inference_scope", lambda: None)
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    calls = []

    def fake_get(url, **kwargs):
        calls.append((url, kwargs))
        return _PrivateRepositoryResponse(False)

    def forbidden_artifact_listing(*_args, **_kwargs):
        pytest.fail("public repository must be rejected before artifact listing")

    class Client:
        def table(self, _name):
            pytest.fail("public repository must be rejected before any Supabase read")

    monkeypatch.setattr(live, "discover_forward_artifacts", forbidden_artifact_listing)
    monkeypatch.setattr(privacy.requests, "get", fake_get)

    with pytest.raises(PermissionError, match="private GitHub repository"):
        live.run_live_evaluation(
            Client(),
            "synthetic-read-only-token",
            get=fake_get,
        )

    assert len(calls) == 1
    assert calls[0][0] == PROSPECTIVE_GITHUB_API
    assert calls[0][1]["allow_redirects"] is False


def test_private_repository_gate_precedes_forward_artifact_listing(monkeypatch):
    import market_anchor_1x2_v2_prospective_evaluation as live
    import market_anchor_v2_artifact_privacy as privacy

    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    monkeypatch.setattr(live, "require_personal_research_inference_scope", lambda: None)
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    calls = []

    def fake_get(url, **kwargs):
        calls.append("privacy")
        return _PrivateRepositoryResponse(True)

    def empty_artifact_listing(token, get):
        calls.append("artifact_listing")
        return []

    monkeypatch.setattr(live, "discover_forward_artifacts", empty_artifact_listing)
    monkeypatch.setattr(privacy.requests, "get", fake_get)

    report = live.run_live_evaluation(
        object(),
        "synthetic-read-only-token",
        get=fake_get,
    )

    assert calls == ["privacy", "artifact_listing"]
    assert report["status"] == "NO_FORWARD_ARTIFACTS"
    assert report["private_storage_verified"] is True
    assert report["target_outcomes_read"] is False
    assert report["target_outcomes_scored"] is False


def test_private_storage_gate_is_before_artifact_listing_in_live_evaluator_source():
    source = (ROOT / "market_anchor_1x2_v2_prospective_evaluation.py").read_text(encoding="utf-8")
    live = source[source.index("def run_live_evaluation"):source.index("def main()")]
    privacy = live.find("require_private_repository_for_source_artifacts(")
    artifact_listing = live.find("discover_forward_artifacts(")
    assert privacy >= 0
    assert artifact_listing >= 0
    assert privacy < artifact_listing

def test_private_repository_gate_uses_non_injectable_read_only_github_lookup(monkeypatch):
    import market_anchor_v2_artifact_privacy as privacy
    from market_anchor_v2_artifact_privacy import require_private_repository_for_source_artifacts

    repository = "MaksimBlud/football-ai"
    url = f"https://api.github.com/repos/{repository}"
    calls = []

    class Response:
        status_code = 200

        def __init__(self, response_url, payload):
            self.url = response_url
            self.payload = payload

        def json(self):
            return self.payload

    def fake_get(requested_url, **kwargs):
        calls.append((requested_url, kwargs))
        return Response(url, {"full_name": repository, "private": True})

    monkeypatch.setattr(privacy.requests, "get", fake_get)
    assert "get" not in inspect.signature(require_private_repository_for_source_artifacts).parameters
    result = require_private_repository_for_source_artifacts(repository, "synthetic-token")
    assert result["private"] is True
    assert result["storage_policy"] == "PRIVATE_GITHUB_ACTIONS_ARTIFACTS"
    assert len(calls) == 1
    assert calls[0][0] == url
    assert calls[0][1]["allow_redirects"] is False

    monkeypatch.setattr(
        privacy.requests,
        "get",
        lambda requested_url, **kwargs: Response(
            requested_url, {"full_name": repository, "private": False}
        ),
    )
    with pytest.raises(PermissionError, match="private GitHub repository"):
        require_private_repository_for_source_artifacts(repository, "synthetic-token")

    monkeypatch.setattr(
        privacy.requests,
        "get",
        lambda *_args, **_kwargs: Response(
            "https://attacker.example/redirect", {"full_name": repository, "private": True}
        ),
    )
    with pytest.raises(PermissionError, match="privacy lookup failed"):
        require_private_repository_for_source_artifacts(repository, "synthetic-token")

def test_prospective_evaluator_workflow_uses_the_frozen_python_lock():
    text = WORKFLOW.read_text(encoding="utf-8")
    assert "python -m pip install -r research/locks/market-anchor-v2-forward-py312.lock" in text
    assert "python -m pip install pandas numpy scipy scikit-learn requests supabase python-dotenv pytest" not in text
    assert "workflow_dispatch:" in text
    assert "schedule:" not in text
    assert 'MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED: "false"' in text




def test_direct_live_runner_requires_provider_inference_rights_before_private_or_artifact_reads(monkeypatch):
    import market_anchor_1x2_v2_prospective_evaluation as live

    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/main")
    calls = []

    def deny_rights():
        calls.append("provider_rights")
        raise PermissionError("frozen-inference scope remains unresolved")

    def forbidden(*_args, **_kwargs):
        pytest.fail("provider rights must be checked before private storage or artifact reads")

    monkeypatch.setattr(live, "require_personal_research_inference_scope", deny_rights)
    monkeypatch.setattr(live, "require_private_repository_for_source_artifacts", forbidden)
    monkeypatch.setattr(live, "discover_forward_artifacts", forbidden)

    with pytest.raises(PermissionError, match="frozen-inference scope remains unresolved"):
        live.run_live_evaluation(object(), "read-only-test-token")

    assert calls == ["provider_rights"]


def test_direct_live_runner_provider_rights_precede_privacy_and_artifact_reads_in_source():
    source = (ROOT / "market_anchor_1x2_v2_prospective_evaluation.py").read_text(encoding="utf-8")
    live = source[source.index("def run_live_evaluation"):source.index("def main()")]
    rights = live.find("require_personal_research_inference_scope()")
    privacy = live.find("require_private_repository_for_source_artifacts(")
    artifacts = live.find("discover_forward_artifacts(")
    assert rights >= 0 and privacy >= 0 and artifacts >= 0
    assert rights < privacy < artifacts


def test_direct_live_runner_does_not_accept_a_caller_supplied_observation_clock():
    import market_anchor_1x2_v2_prospective_evaluation as live

    assert "now" not in inspect.signature(live.run_live_evaluation).parameters



def test_direct_live_runner_rejects_non_main_ref_before_provider_rights_or_external_reads(monkeypatch):
    import market_anchor_1x2_v2_prospective_evaluation as live

    monkeypatch.setenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", "true")
    monkeypatch.setenv("GITHUB_REPOSITORY", "MaksimBlud/football-ai")
    monkeypatch.setenv("GITHUB_REF", "refs/heads/research/unmerged-v2")
    calls = []

    monkeypatch.setattr(live, "require_personal_research_inference_scope", lambda: calls.append("rights"))
    monkeypatch.setattr(live, "require_private_repository_for_source_artifacts", lambda *_a, **_k: calls.append("privacy"))
    monkeypatch.setattr(live, "discover_forward_artifacts", lambda *_a, **_k: pytest.fail("artifact discovery must not run off main"))

    with pytest.raises(PermissionError, match="canonical repository on main"):
        live.run_live_evaluation(object(), "read-only-test-token")

    assert calls == []


def test_run_live_evaluation_default_deny_precedes_private_lookup_and_artifact_reads(monkeypatch):
    import market_anchor_1x2_v2_prospective_evaluation as live

    monkeypatch.delenv("MARKET_ANCHOR_V2_LIVE_ACCESS_ALLOWED", raising=False)

    def forbidden(*_args, **_kwargs):
        pytest.fail("default-denied evaluator must stop before any external read")

    monkeypatch.setattr(live, "require_private_repository_for_source_artifacts", forbidden)
    monkeypatch.setattr(live, "discover_forward_artifacts", forbidden)
    with pytest.raises(PermissionError, match="not explicitly true"):
        live.run_live_evaluation(object(), "read-only-test-token")
