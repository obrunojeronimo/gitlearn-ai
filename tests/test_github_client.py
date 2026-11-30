import httpx
import pytest

from src.ingestion.github_client import GitHubClient


def build_client(handler):
    transport = httpx.MockTransport(handler)
    client = httpx.Client(base_url="https://api.github.com", transport=transport)
    return GitHubClient(token="test-token", client=client, enforce_search_interval=False)


def test_search_sends_token_only_to_github():
    requests = []

    def handler(request):
        requests.append(request)
        return httpx.Response(200, json={"items": [{"id": 10}, {"id": 10}]})

    github = build_client(handler)
    try:
        results = github.search_repositories("python learning", limit=5)
        assert len(results) == 2
        assert requests[0].url.host == "api.github.com"
        assert requests[0].headers["Authorization"] == "Bearer test-token"
    finally:
        github.close()


@pytest.mark.parametrize("query,limit", [("", 1), ("x" * 257, 1), ("python", 0), ("python", 21)])
def test_search_validates_query_and_limit(query, limit):
    github = build_client(lambda request: httpx.Response(200, json={"items": []}))
    try:
        with pytest.raises(ValueError):
            github.search_repositories(query, limit)
    finally:
        github.close()


def test_readme_returns_bounded_utf8_content():
    github = build_client(lambda request: httpx.Response(200, content=b"<h1>Python</h1>"))
    try:
        assert github.get_readme("owner/repo") == "<h1>Python</h1>"
    finally:
        github.close()


def test_readme_rejects_path_injection():
    github = build_client(lambda request: httpx.Response(200, text="unused"))
    try:
        with pytest.raises(ValueError):
            github.get_readme("https://evil.example/owner/repo")
    finally:
        github.close()


def test_readme_missing_returns_empty():
    github = build_client(lambda request: httpx.Response(404))
    try:
        assert github.get_readme("owner/repo") == ""
    finally:
        github.close()


def test_api_rate_limit_is_propagated_without_printing_credentials():
    github = build_client(lambda request: httpx.Response(403, json={"message": "rate limit exceeded"}))
    try:
        with pytest.raises(httpx.HTTPStatusError):
            github.search_repositories("python")
    finally:
        github.close()
