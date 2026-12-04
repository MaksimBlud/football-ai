"""Fail closed unless V2 raw-source artifacts will be stored in a private repo.

This check runs only after the explicit workflow-level live-access flag is set.
It reads GitHub repository metadata only; it does not access providers, Supabase,
odds, fixtures, model inputs, or outcomes.
"""
from __future__ import annotations

import json
import os
import re
import sys
from typing import Any, Callable
from urllib.request import Request, urlopen


GITHUB_API = "https://api.github.com"
REPOSITORY_PATTERN = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")


def verify_private_repository(
    repository: str,
    token: str,
    *,
    opener: Callable[..., Any] = urlopen,
) -> None:
    """Raise unless GitHub confirms the exact repository is private."""
    if not isinstance(repository, str) or not REPOSITORY_PATTERN.fullmatch(repository):
        raise ValueError("GITHUB_REPOSITORY must be an owner/name pair")
    if not isinstance(token, str) or not token.strip():
        raise ValueError("GITHUB_TOKEN is required for the private-storage preflight")

    request = Request(
        f"{GITHUB_API}/repos/{repository}",
        headers={
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "football-ai-v2-private-source-storage-gate",
        },
        method="GET",
    )
    with opener(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))

    if not isinstance(payload, dict):
        raise RuntimeError("GitHub repository metadata response is not an object")
    if str(payload.get("full_name", "")).casefold() != repository.casefold():
        raise RuntimeError("GitHub repository metadata did not match the requested repository")
    if payload.get("private") is not True:
        raise RuntimeError(
            "FAIL_CLOSED: V2 raw-source artifacts require a private GitHub repository; "
            "public Actions artifacts could redistribute provider source bytes"
        )


def main() -> int:
    repository = os.environ.get("GITHUB_REPOSITORY", "")
    token = os.environ.get("GITHUB_TOKEN", "")
    try:
        verify_private_repository(repository, token)
    except Exception as exc:
        print(f"FAIL_CLOSED: {exc}", file=sys.stderr)
        return 1
    print("PASS: repository is private; V2 source artifacts remain in private Actions storage")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
