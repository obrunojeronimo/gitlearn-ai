
"""Small, bounded GitHub REST client used for public repository discovery."""
import os
import re
import threading
import time
from urllib.parse import quote

import httpx
from dotenv import load_dotenv

load_dotenv()


class GitHubClient:

    MAX_QUERY_LENGTH = 256
    MAX_README_BYTES = 100_000
    REPOSITORY_RE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")
    SEARCH_INTERVAL_SECONDS = 6.1
    _search_lock = threading.Lock()
    _last_search_at = 0.0

    def __init__(
        self,
        *,
        token: str | None = None,
        client: httpx.Client | None = None,
        enforce_search_interval: bool = True,
    ):
        token = token if token is not None else os.getenv("GITHUB_TOKEN", "")

        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }

        if token:
            headers["Authorization"] = f"Bearer {token}"

        self.client = client or httpx.Client(
            base_url="https://api.github.com",
            headers=headers,
            timeout=httpx.Timeout(12.0, connect=5.0),
            follow_redirects=False,
        )
        if client is not None:
            self.client.headers.update(headers)
        self.enforce_search_interval = enforce_search_interval

    @classmethod
    def _wait_for_search_slot(cls) -> None:
        with cls._search_lock:
            now = time.monotonic()
            delay = cls.SEARCH_INTERVAL_SECONDS - (now - cls._last_search_at)
            if delay > 0:
                time.sleep(delay)
            cls._last_search_at = time.monotonic()

    def search_repositories(
        self,
        query: str,
        limit: int = 10
    ) -> list[dict]:

        query = query.strip()
        if not query or len(query) > self.MAX_QUERY_LENGTH:
            raise ValueError("A consulta deve ter entre 1 e 256 caracteres.")
        if not 1 <= limit <= 20:
            raise ValueError("O limite deve estar entre 1 e 20.")

        params = {
            "q": query,
            "per_page": limit,
            "page": 1
        }

        if self.enforce_search_interval:
            self._wait_for_search_slot()

        response = self.client.get(
            "/search/repositories",
            params=params
        )

        response.raise_for_status()

        data = response.json()

        items = data.get("items", [])
        return items if isinstance(items, list) else []

    def get_readme(self, full_name: str) -> str:

        if not isinstance(full_name, str) or not self.REPOSITORY_RE.fullmatch(full_name):
            raise ValueError("Identificador de repositório inválido.")

        with self.client.stream(
            "GET",
            f"/repos/{quote(full_name, safe='/')}/readme",
            headers={"Accept": "application/vnd.github.raw+json"},
        ) as response:
            if response.status_code == 404:
                return ""
            response.raise_for_status()
            content_length = response.headers.get("content-length")
            if content_length and int(content_length) > self.MAX_README_BYTES:
                return ""
            chunks = bytearray()
            for chunk in response.iter_bytes(chunk_size=8_192):
                chunks.extend(chunk)
                if len(chunks) > self.MAX_README_BYTES:
                    break
            return bytes(chunks[: self.MAX_README_BYTES]).decode("utf-8", errors="replace")

    def close(self):
        self.client.close()
