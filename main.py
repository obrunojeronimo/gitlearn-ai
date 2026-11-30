
import json

from pathlib import Path
from datetime import datetime, timezone

from src.ingestion.github_client import GitHubClient


def main():

    topic = input("Qual tema você deseja estudar? ").strip()

    if not topic:
        print("Informe um tema válido.")
        return

    github = GitHubClient()

    learning_terms = [
        "tutorial",
        "exercises",
        "course"
    ]

    repositories = {}

    try:

        for term in learning_terms:

            query = (
                f"{topic} {term} "
                "in:name,description,readme "
                "is:public archived:false"
            )

            print(f"\nPesquisando: {query}")

            results = github.search_repositories(
                query=query,
                limit=10
            )

            for repo in results:

                repositories[repo["id"]] = repo

        dataset = []

        for repo in repositories.values():

            print(f"Coletando: {repo['full_name']}")

            readme = github.get_readme(
                repo["full_name"]
            )

            record = {
                "id": repo["id"],
                "name": repo["name"],
                "full_name": repo["full_name"],
                "description": repo["description"],
                "url": repo["html_url"],
                "stars": repo["stargazers_count"],
                "forks": repo["forks_count"],
                "language": repo["language"],
                "topics": repo.get("topics", []),
                "created_at": repo["created_at"],
                "updated_at": repo["updated_at"],
                "pushed_at": repo["pushed_at"],
                "license": (
                    repo.get("license") or {}
                ).get("spdx_id"),
                "readme": readme,
                "collected_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            dataset.append(record)

        output_dir = Path("data/raw")

        output_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        output_file = output_dir / "repositories.json"

        with output_file.open(
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                dataset,
                file,
                ensure_ascii=False,
                indent=4
            )

        print("\nColeta finalizada.")
        print(f"Repositórios coletados: {len(dataset)}")
        print(f"Arquivo gerado: {output_file}")

    finally:

        github.close()


if __name__ == "__main__":
    main()
