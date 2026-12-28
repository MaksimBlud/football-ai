"""Offline security regressions for original V2 source-artifact transport."""
import pytest

import serie_a_v2_forward_capture as forward_capture


LOCATION = (
    "https://productionresultssa0.blob.core.windows.net/"
    "actions-results/container/archive.zip?sig=synthetic"
)


class FakeResponse:
    def __init__(self, status, url, *, headers=None, data=None, chunks=None, history=()):
        self.status_code = status
        self.url = url
        self.headers = headers or {}
        self._data = data
        self._chunks = chunks
        self.history = history
        self.closed = False

    def json(self):
        return self._data

    def iter_content(self, chunk_size):
        assert chunk_size == 64 * 1024
        yield from (self._chunks or [])

    def close(self):
        self.closed = True


def enable_manual_access(monkeypatch):
    monkeypatch.setenv(forward_capture.LIVE_ACCESS_FLAG, "true")
    monkeypatch.setenv(forward_capture.PROVIDER_RIGHTS_FLAG, "true")
    monkeypatch.setenv(forward_capture.PRIVATE_STORAGE_FLAG, "true")


def private_repo_response():
    return FakeResponse(
        200,
        forward_capture.GITHUB_API,
        data={"full_name": forward_capture.REPOSITORY, "private": True},
    )


def test_public_repository_is_rejected_before_artifact_zip_request(monkeypatch):
    enable_manual_access(monkeypatch)
    calls = []

    def get(url, **kwargs):
        calls.append((url, kwargs))
        return FakeResponse(
            200,
            forward_capture.GITHUB_API,
            data={"full_name": forward_capture.REPOSITORY, "private": False},
        )

    with pytest.raises(PermissionError, match="repository to be private"):
        forward_capture.get_archive(123, token="synthetic-token", get=get)
    assert [url for url, _ in calls] == [forward_capture.GITHUB_API]


def test_private_repository_guard_rejects_redirect_and_wrong_identity(monkeypatch):
    enable_manual_access(monkeypatch)

    redirected = FakeResponse(
        200, "https://evil.example/repository",
        data={"full_name": forward_capture.REPOSITORY, "private": True},
        history=(object(),),
    )
    with pytest.raises(ValueError, match="exact HTTP 200"):
        forward_capture.require_private_repository(
            token="synthetic-token",
            get=lambda url, **kwargs: redirected,
        )
    assert redirected.closed is True

    wrong = FakeResponse(
        200, forward_capture.GITHUB_API,
        data={"full_name": "someone/else", "private": True},
    )
    with pytest.raises(ValueError, match="identity mismatch"):
        forward_capture.require_private_repository(
            token="synthetic-token",
            get=lambda url, **kwargs: wrong,
        )
    assert wrong.closed is True


def test_get_archive_uses_exact_302_and_fetches_signed_url_without_github_token(monkeypatch):
    enable_manual_access(monkeypatch)
    body = b"PK\\x03\\x04synthetic-zip"
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"
    repo_response = private_repo_response()
    api_response = FakeResponse(302, api_url, headers={"Location": LOCATION})
    storage_response = FakeResponse(
        200,
        LOCATION,
        headers={"Content-Length": str(len(body)), "Content-Encoding": "identity"},
        chunks=[body[:4], body[4:]],
    )
    calls = []

    def get(url, **kwargs):
        calls.append((url, kwargs))
        if url == forward_capture.GITHUB_API:
            return repo_response
        if url == api_url:
            return api_response
        if url == LOCATION:
            return storage_response
        raise AssertionError(f"unexpected URL: {url}")

    assert forward_capture.get_archive(123, token="synthetic-token", get=get) == body
    assert [url for url, _ in calls] == [forward_capture.GITHUB_API, api_url, LOCATION]
    assert calls[1][1]["allow_redirects"] is False
    assert calls[2][1]["allow_redirects"] is False
    assert calls[2][1]["stream"] is True
    assert calls[2][1]["headers"] == {"Accept-Encoding": "identity"}
    assert "Authorization" not in calls[2][1]["headers"]
    assert repo_response.closed and api_response.closed and storage_response.closed


def test_get_archive_rejects_api_response_that_is_not_one_exact_302(monkeypatch):
    enable_manual_access(monkeypatch)
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"
    repo_response = private_repo_response()
    api_response = FakeResponse(200, api_url, headers={"Location": LOCATION})
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        return repo_response if url == forward_capture.GITHUB_API else api_response

    with pytest.raises(ValueError, match="un-followed HTTP 302"):
        forward_capture.get_archive(123, token="synthetic-token", get=get)
    assert calls == [forward_capture.GITHUB_API, api_url]
    assert api_response.closed


def test_get_archive_rejects_untrusted_signed_storage_location(monkeypatch):
    enable_manual_access(monkeypatch)
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"
    repo_response = private_repo_response()
    api_response = FakeResponse(
        302, api_url,
        headers={"Location": "https://evil.example/actions-results/a.zip?sig=x"},
    )
    calls = []

    def get(url, **kwargs):
        calls.append(url)
        return repo_response if url == forward_capture.GITHUB_API else api_response

    with pytest.raises(ValueError, match="origin or URL shape"):
        forward_capture.get_archive(123, token="synthetic-token", get=get)
    assert calls == [forward_capture.GITHUB_API, api_url]


def test_get_archive_rejects_storage_redirect_and_unexpected_encoding(monkeypatch):
    enable_manual_access(monkeypatch)
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"
    repo_response = private_repo_response()
    api_response = FakeResponse(302, api_url, headers={"Location": LOCATION})
    redirected = FakeResponse(200, LOCATION, headers={}, history=(object(),))
    calls = []

    def get_redirect(url, **kwargs):
        calls.append(url)
        return {forward_capture.GITHUB_API: repo_response, api_url: api_response, LOCATION: redirected}[url]

    with pytest.raises(ValueError, match="un-followed HTTP 200"):
        forward_capture.get_archive(123, token="synthetic-token", get=get_redirect)
    assert calls == [forward_capture.GITHUB_API, api_url, LOCATION]
    assert redirected.closed

    repo_response = private_repo_response()
    api_response = FakeResponse(302, api_url, headers={"Location": LOCATION})
    encoded = FakeResponse(200, LOCATION, headers={"Content-Encoding": "gzip"}, chunks=[b"abc"])

    def get_encoded(url, **kwargs):
        return {forward_capture.GITHUB_API: repo_response, api_url: api_response, LOCATION: encoded}[url]

    with pytest.raises(ValueError, match="content encoding"):
        forward_capture.get_archive(123, token="synthetic-token", get=get_encoded)
    assert encoded.closed


def test_get_archive_enforces_streamed_size_and_content_length(monkeypatch):
    enable_manual_access(monkeypatch)
    monkeypatch.setattr(forward_capture, "MAX_ZIP_BYTES", 4)
    api_url = f"{forward_capture.GITHUB_API}/actions/artifacts/123/zip"

    def run_with_storage(storage):
        repo_response = private_repo_response()
        api_response = FakeResponse(302, api_url, headers={"Location": LOCATION})

        def get(url, **kwargs):
            return {forward_capture.GITHUB_API: repo_response, api_url: api_response, LOCATION: storage}[url]

        return forward_capture.get_archive(123, token="synthetic-token", get=get)

    oversized = FakeResponse(200, LOCATION, headers={}, chunks=[b"12345"])
    with pytest.raises(ValueError, match="oversized source archive"):
        run_with_storage(oversized)
    assert oversized.closed

    monkeypatch.setattr(forward_capture, "MAX_ZIP_BYTES", 10)
    mismatch = FakeResponse(
        200, LOCATION,
        headers={"Content-Length": "6"},
        chunks=[b"12345"],
    )
    with pytest.raises(ValueError, match="Content-Length mismatch"):
        run_with_storage(mismatch)
    assert mismatch.closed


def test_get_archive_rejects_redirect_location_traversal_and_credentials():
    invalid = [
        "http://productionresultssa0.blob.core.windows.net/actions-results/a.zip?sig=x",
        "https://evil.example/actions-results/a.zip?sig=x",
        "https://user@productionresultssa0.blob.core.windows.net/actions-results/a.zip?sig=x",
        "https://productionresultssa0.blob.core.windows.net:444/actions-results/a.zip?sig=x",
        "https://productionresultssa0.blob.core.windows.net/actions-results/../a.zip?sig=x",
        "https://productionresultssa0.blob.core.windows.net/actions-results/a.zip",
    ]
    for location in invalid:
        with pytest.raises(ValueError, match="origin or URL shape"):
            forward_capture._validated_artifact_download_location(location)
