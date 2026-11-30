
import os
import httpx

from dotenv import load_dotenv


load_dotenv()


class GitHubClient:

    def __init__(self):

        token = os.getenv("GITHUB_TOKEN")

        headers = {
            "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"
        }

        if token:
            headers["Authorization"] = f"Bearer {token}"

        self.client = httpx.Client(
            base_url="https://api.github.com",
            headers=headers,
            timeout=30.0,
            follow_redirects=True
        )

    def search_repositories(
        self,
        query: str,
        limit: int = 10
    ) -> list[dict]:

        params = {
            "q": query,
            "per_page": limit,
            "page": 1
        }

        response = self.client.get(
            "/search/repositories",
            params=params
        )

        response.raise_for_status()

        data = response.json()

        if data.get("incomplete_results"):
            print("Aviso: busca retornou resultados parciais.")

        return data.get("items", [])

    def get_readme(self, full_name: str) -> str:

        response = self.client.get(
            f"/repos/{full_name}/readme",
            headers={
                "Accept": "application/vnd.github.raw+json"
            }
        )

        if response.status_code == 404:
            return ""

        response.raise_for_status()

        return response.text

    def close(self):
        self.client.close()
