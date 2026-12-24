"""Fail-closed provider-rights and private-artifact preflight for original V2 workflows."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import sys

from market_anchor_v2_source_capture_rights import require_personal_research_source_capture_scope
from market_anchor_v2_source_rights import require_personal_research_inference_scope
from market_anchor_v2_artifact_privacy import require_private_repository_for_source_artifacts
from market_anchor_v2_provider_policy_evidence import verify_checked_in_policy_evidence

RIGHTS_MANIFEST_PATH = Path(__file__).resolve().parent / "research" / "source_rights" / "football_data_co_uk.json"
EXPECTED_RIGHTS_MANIFEST_GIT_BLOB_SHA1 = "6a0fb50ec9564c14420b6f8642d229b866c6dcbb"


def git_blob_sha1(raw: bytes) -> str:
    header = f"blob {len(raw)}\0".encode("ascii")
    return hashlib.sha1(header + raw).hexdigest()


def require_v2_workflow_access() -> dict:
    try:
        raw = RIGHTS_MANIFEST_PATH.read_bytes()
    except OSError as exc:
        raise PermissionError("pinned provider rights manifest is missing; live V2 access is blocked") from exc
    actual_blob_sha1 = git_blob_sha1(raw)
    if actual_blob_sha1 != EXPECTED_RIGHTS_MANIFEST_GIT_BLOB_SHA1:
        raise PermissionError("provider rights manifest Git blob SHA-1 changed; live V2 access requires a reviewed rights recheck")

    policy_evidence = verify_checked_in_policy_evidence(
        manifest_path=RIGHTS_MANIFEST_PATH,
        repo_root=RIGHTS_MANIFEST_PATH.parents[2],
    )

    failures = []
    capture = None
    inference = None
    for name, check in (
        ("source capture", require_personal_research_source_capture_scope),
        ("frozen inference", require_personal_research_inference_scope),
    ):
        try:
            result = check()
            if name == "source capture":
                capture = result
            else:
                inference = result
        except PermissionError as exc:
            failures.append(f"{name}: {exc}")
    if failures:
        raise PermissionError("; ".join(failures))

    # No GitHub or other network endpoint is called until provider rights pass.
    privacy = require_private_repository_for_source_artifacts()
    return {
        "status": "CLEARED",
        "rights_manifest_git_blob_sha1": actual_blob_sha1,
        "policy_evidence": policy_evidence,
        "source_capture": capture,
        "frozen_inference": inference,
        "artifact_storage": privacy,
    }


def main() -> int:
    try:
        result = require_v2_workflow_access()
    except PermissionError as exc:
        print(f"BLOCKED: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
