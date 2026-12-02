"""Fail-closed pagination validation for GitHub Actions artifact catalogs."""
from __future__ import annotations

from typing import Any, Mapping


def validate_artifact_catalog_page(
    payload: Mapping[str, Any],
    *,
    page: int,
    page_size: int,
    max_pages: int,
    expected_total: int | None,
    label: str,
) -> tuple[list[Any], int, bool]:
    """Validate exact page cardinality and a stable bounded total_count."""
    if not isinstance(payload, Mapping):
        raise ValueError(f"{label} listing is not an object")
    if type(page) is not int or page < 1:
        raise ValueError(f"{label} listing has an invalid page number")
    if type(page_size) is not int or page_size < 1:
        raise ValueError(f"{label} listing has an invalid page size")
    if type(max_pages) is not int or max_pages < 1 or page > max_pages:
        raise ValueError(f"{label} listing exceeds its pagination safety bound")

    total_count = payload.get("total_count")
    artifacts = payload.get("artifacts")
    if type(total_count) is not int or total_count < 0:
        raise ValueError(f"{label} listing has an invalid total_count")
    if total_count > page_size * max_pages:
        raise ValueError(f"{label} pagination exceeds its safety bound")
    if expected_total is not None and total_count != expected_total:
        raise ValueError(f"{label} total_count changed during pagination")
    if not isinstance(artifacts, list):
        raise ValueError(f"{label} listing lacks an artifacts array")

    expected_page_count = min(
        page_size,
        max(total_count - ((page - 1) * page_size), 0),
    )
    if len(artifacts) != expected_page_count:
        raise ValueError(f"{label} pagination is incomplete or inconsistent")
    return artifacts, total_count, page * page_size < total_count
