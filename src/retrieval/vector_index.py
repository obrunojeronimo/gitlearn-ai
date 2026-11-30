
import faiss
import numpy as np


class VectorIndex:

    def __init__(self, dimension: int):

        self.dimension = dimension

        self.index = faiss.IndexFlatIP(
            dimension
        )

    def build(self, embeddings: np.ndarray):

        vectors = np.ascontiguousarray(
            embeddings,
            dtype=np.float32
        )

        if vectors.ndim != 2:
            raise ValueError("Matriz invalida.")

        if vectors.shape[1] != self.dimension:
            raise ValueError("Dimensao incompativel.")

        if not np.isfinite(vectors).all():
            raise ValueError("Vetores invalidos.")

        norms = np.linalg.norm(vectors, axis=1)

        if not np.allclose(norms, 1.0, atol=1e-5):
            raise ValueError("Vetores nao normalizados.")

        self.index.reset()

        self.index.add(vectors)

    def search(
        self,
        query_vector: np.ndarray,
        top_k: int = 10
    ):

        if top_k <= 0:
            raise ValueError("top_k invalido.")

        if self.index.ntotal == 0:
            raise ValueError("Indice vazio.")

        query = np.ascontiguousarray(
            query_vector,
            dtype=np.float32
        ).reshape(1, -1)

        if query.shape[1] != self.dimension:
            raise ValueError("Dimensao incompativel.")

        if not np.isfinite(query).all():
            raise ValueError("Consulta invalida.")

        if not np.isclose(np.linalg.norm(query), 1.0):
            raise ValueError("Consulta nao normalizada.")

        top_k = min(top_k, self.index.ntotal)

        scores, indices = self.index.search(
            query,
            top_k
        )

        return scores[0], indices[0]

    @property
    def total_vectors(self) -> int:

        return self.index.ntotal
