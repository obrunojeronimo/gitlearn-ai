
import numpy as np

from sentence_transformers import SentenceTransformer


class EmbeddingModel:

    MODEL_NAME = "intfloat/multilingual-e5-small"

    def __init__(self, device: str = "cpu"):

        self.model = SentenceTransformer(
            self.MODEL_NAME,
            device=device
        )

    @property
    def dimension(self) -> int:

        return self.model.get_embedding_dimension()

    @property
    def tokenizer(self):
        return self.model.tokenizer

    def encode_documents(
        self,
        documents: list[str],
        batch_size: int = 16
    ) -> np.ndarray:

        if not documents:
            raise ValueError("Nenhum documento informado.")
        if batch_size <= 0:
            raise ValueError("batch_size deve ser positivo.")

        passages = [
            f"passage: {document}"
            for document in documents
        ]

        embeddings = self.model.encode(
            passages,
            batch_size=batch_size,
            normalize_embeddings=True,
            convert_to_numpy=True,
            show_progress_bar=False
        )

        return embeddings.astype(np.float32)

    def encode_query(
        self,
        query: str
    ) -> np.ndarray:

        if not query.strip():
            raise ValueError("Consulta vazia.")

        embedding = self.model.encode(
            [f"query: {query}"],
            normalize_embeddings=True,
            convert_to_numpy=True
        )

        return embedding[0].astype(np.float32)


if __name__ == "__main__":

    model = EmbeddingModel()

    print("Modelo:", model.MODEL_NAME)
    print("Dimensao:", model.dimension)

    embedding = model.encode_query(
        "Quero aprender SQL"
    )

    print("Shape:", embedding.shape)
    print("Primeiros valores:", embedding[:10])
    print("Norma:", np.linalg.norm(embedding))
