
import json
import hashlib
import numpy as np

from pathlib import Path
from collections import defaultdict

from src.embeddings.embedding_model import EmbeddingModel


class SemanticSearchEngine:

    def __init__(self):

        chunks_path = Path(
            "data/processed/repository_chunks.json"
        )

        vectors_path = Path(
            "data/vector_store/embeddings.npy"
        )

        metadata_path = Path(
            "data/vector_store/metadata.json"
        )

        raw_data = chunks_path.read_bytes()

        self.chunks = json.loads(raw_data)

        self.embeddings = np.load(
            vectors_path,
            allow_pickle=False
        )

        self.metadata = json.loads(
            metadata_path.read_text(
                encoding="utf-8"
            )
        )

        self._validate_data(raw_data)

        self.model = EmbeddingModel()

        if self.model.dimension != self.embeddings.shape[1]:
            raise ValueError(
                "Dimensao do modelo incompativel."
            )

    def _validate_data(self, raw_data: bytes):

        current_hash = hashlib.sha256(
            raw_data
        ).hexdigest()

        if current_hash != self.metadata["source_sha256"]:
            raise ValueError(
                "Os documentos foram alterados. "
                "Gere os embeddings novamente."
            )

        if not self.chunks:
            raise ValueError("Base vazia.")

        expected_shape = (
            len(self.chunks),
            self.metadata["dimensions"]
        )

        if self.embeddings.shape != expected_shape:
            raise ValueError(
                "Dimensoes inconsistentes."
            )

        if self.metadata["model"] != EmbeddingModel.MODEL_NAME:
            raise ValueError(
                "Modelo de embeddings incompativel."
            )

        chunk_ids = [
            chunk["chunk_id"]
            for chunk in self.chunks
        ]

        if chunk_ids != self.metadata["chunk_ids"]:
            raise ValueError(
                "Ordem dos chunks inconsistente."
            )

        if not np.isfinite(self.embeddings).all():
            raise ValueError(
                "Vetores invalidos."
            )

        norms = np.linalg.norm(
            self.embeddings,
            axis=1
        )

        if not np.allclose(norms, 1.0, atol=1e-5):
            raise ValueError(
                "Vetores nao normalizados."
            )

    def search(
        self,
        query: str,
        top_k: int = 10,
        aggregation: str = "max"
    ) -> list[dict]:

        if top_k <= 0:
            raise ValueError("top_k deve ser positivo.")

        if aggregation not in ("max", "mean_top3"):
            raise ValueError("Agregacao invalida.")

        query_vector = self.model.encode_query(
            query
        )

        scores = self.embeddings @ query_vector

        grouped_results = defaultdict(list)

        for index, score in enumerate(scores):

            chunk = self.chunks[index]

            grouped_results[
                chunk["repository_id"]
            ].append(
                {
                    "chunk": chunk,
                    "score": float(score)
                }
            )

        results = []

        for repository_id, matches in grouped_results.items():

            matches.sort(
                key=lambda item: item["score"],
                reverse=True
            )

            best_match = matches[0]
            best_chunk = best_match["chunk"]

            if aggregation == "max":

                final_score = best_match["score"]

            else:

                best_scores = [
                    match["score"]
                    for match in matches[:3]
                ]

                final_score = float(
                    np.mean(best_scores)
                )

            result = {
                "repository_id": repository_id,
                "repository": best_chunk["repository_name"],
                "url": best_chunk["url"],
                "description": best_chunk["description"],
                "score": final_score,
                "best_chunk_score": best_match["score"],
                "stars": best_chunk["stars"],
                "topics": best_chunk["topics"],
                "total_chunks": len(matches),
                "best_chunk": best_chunk["text"],
                "chunk_id": best_chunk["chunk_id"]
            }

            results.append(result)

        results.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        return results[:top_k]
