
import re
import json
import html

from pathlib import Path
from collections import defaultdict

from src.retrieval.bm25 import BM25

from src.retrieval.semantic_search import (
    SemanticSearchEngine
)


class HybridSearchEngine:

    def __init__(self):

        self.semantic = SemanticSearchEngine()

        raw_path = Path(
            "data/raw/repositories.json"
        )

        self.repositories = json.loads(
            raw_path.read_text(encoding="utf-8")
        )

        self.repositories.sort(
            key=lambda repo: repo["id"]
        )

        raw_ids = {
            repo["id"]
            for repo in self.repositories
        }

        indexed_ids = {
            chunk["repository_id"]
            for chunk in self.semantic.chunks
        }

        if raw_ids != indexed_ids:
            raise ValueError(
                "As bases lexical e semantica "
                "possuem repositorios diferentes."
            )

        self.documents = [
            self.build_document(repo)
            for repo in self.repositories
        ]

        self.lexical = BM25(
            self.documents,
            k1=1.5,
            b=0.75
        )

    @staticmethod
    def build_document(repo: dict) -> str:

        text = " ".join([
            repo["name"],
            repo.get("description") or "",
            " ".join(repo.get("topics", [])),
            repo.get("readme") or ""
        ])

        # Remove comentarios HTML
        text = re.sub(
            r"<!--.*?-->",
            " ",
            text,
            flags=re.DOTALL
        )

        # Remove imagens Markdown
        text = re.sub(
            r"!\[[^\]]*\]\([^)]*\)",
            " ",
            text
        )

        # Remove tags HTML
        text = re.sub(
            r"<[^>]+>",
            " ",
            text
        )

        # Preserva rotulos de links Markdown
        text = re.sub(
            r"\[([^\]]+)\]\([^)]*\)",
            r"\1",
            text
        )

        # Remove URLs
        text = re.sub(
            r"https?://\S+",
            " ",
            text
        )

        text = html.unescape(text)

        return re.sub(
            r"\s+", " ", text
        ).strip()

    def search(
        self,
        query: str,
        top_k: int = 10,
        method: str = "hybrid",
        rrf_k: int = 60
    ) -> list[dict]:

        if not query.strip():
            raise ValueError("Consulta vazia.")

        if top_k <= 0 or rrf_k <= 0:
            raise ValueError("Parametros invalidos.")

        if method not in (
            "semantic", "lexical", "hybrid"
        ):
            raise ValueError("Metodo invalido.")

        if method == "semantic":

            return self.semantic.search(
                query,
                top_k=top_k,
                aggregation="mean_top3"
            )

        lexical_scores = self.lexical.score(
            query
        )

        lexical_results = []

        for repo, score in zip(
            self.repositories,
            lexical_scores
        ):

            if score > 0:

                lexical_results.append({
                    "repository_id": repo["id"],
                    "repository": repo["full_name"],
                    "url": repo["url"],
                    "score": score
                })

        lexical_results.sort(
            key=lambda item: (
                -item["score"],
                item["repository_id"]
            )
        )

        if method == "lexical":
            return lexical_results[:top_k]

        semantic_results = self.semantic.search(
            query=query,
            top_k=len(self.repositories),
            aggregation="mean_top3"
        )

        fusion_scores = defaultdict(float)

        for ranking in [
            semantic_results,
            lexical_results
        ]:

            for position, result in enumerate(
                ranking, start=1
            ):

                repository_id = (
                    result["repository_id"]
                )

                fusion_scores[repository_id] += (
                    1 / (rrf_k + position)
                )

        lexical_by_id = {
            result["repository_id"]: result["score"]
            for result in lexical_results
        }

        results = []

        for result in semantic_results:

            repository_id = result["repository_id"]

            results.append({
                **result,
                "semantic_score": result["score"],
                "lexical_score": lexical_by_id.get(
                    repository_id, 0.0
                ),
                "score": fusion_scores[repository_id]
            })

        results.sort(
            key=lambda item: (
                -item["score"],
                item["repository_id"]
            )
        )

        return results[:top_k]
