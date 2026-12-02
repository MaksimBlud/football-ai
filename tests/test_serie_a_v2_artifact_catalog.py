import pytest

from serie_a_v2_artifact_catalog import validate_artifact_catalog_page


def test_artifact_catalog_accepts_complete_single_page():
    items = [{"id": i} for i in range(3)]
    page, total, has_more = validate_artifact_catalog_page(
        {"total_count": 3, "artifacts": items},
        page=1, page_size=100, max_pages=3, expected_total=None,
        label="source artifact",
    )
    assert page == items
    assert total == 3
    assert has_more is False


def test_artifact_catalog_accepts_exact_multi_page_sequence():
    first = [{"id": i} for i in range(100)]
    second = [{"id": 100}]
    page1, total1, more1 = validate_artifact_catalog_page(
        {"total_count": 101, "artifacts": first},
        page=1, page_size=100, max_pages=3, expected_total=None,
        label="source artifact",
    )
    page2, total2, more2 = validate_artifact_catalog_page(
        {"total_count": 101, "artifacts": second},
        page=2, page_size=100, max_pages=3, expected_total=total1,
        label="source artifact",
    )
    assert page1 == first and more1 is True
    assert page2 == second and more2 is False
    assert total2 == 101


@pytest.mark.parametrize(
    "payload",
    [
        {"total_count": 101, "artifacts": [{"id": i} for i in range(99)]},
        {"total_count": 2, "artifacts": [{"id": 1}, {"id": 2}, {"id": 3}]},
        {"total_count": 0, "artifacts": [{"id": 1}]},
    ],
)
def test_artifact_catalog_rejects_short_or_long_pages(payload):
    with pytest.raises(ValueError, match="pagination is incomplete"):
        validate_artifact_catalog_page(
            payload, page=1, page_size=100, max_pages=3,
            expected_total=None, label="source artifact",
        )


@pytest.mark.parametrize("bad_total", [None, True, -1, "1"])
def test_artifact_catalog_rejects_invalid_total_count(bad_total):
    with pytest.raises(ValueError, match="invalid total_count"):
        validate_artifact_catalog_page(
            {"total_count": bad_total, "artifacts": []},
            page=1, page_size=100, max_pages=3,
            expected_total=None, label="source artifact",
        )


def test_artifact_catalog_rejects_total_count_changes_between_pages():
    with pytest.raises(ValueError, match="total_count changed"):
        validate_artifact_catalog_page(
            {"total_count": 102, "artifacts": [{"id": 100}]},
            page=2, page_size=100, max_pages=3,
            expected_total=101, label="source artifact",
        )


def test_artifact_catalog_rejects_catalog_beyond_page_bound():
    with pytest.raises(ValueError, match="safety bound"):
        validate_artifact_catalog_page(
            {"total_count": 301, "artifacts": [{"id": 1}]},
            page=1, page_size=100, max_pages=3,
            expected_total=None, label="source artifact",
        )


def test_artifact_catalog_rejects_invalid_page_parameters():
    with pytest.raises(ValueError, match="page number"):
        validate_artifact_catalog_page(
            {"total_count": 0, "artifacts": []},
            page=0, page_size=100, max_pages=3,
            expected_total=None, label="source artifact",
        )
