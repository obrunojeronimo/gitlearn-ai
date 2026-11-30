
import json
import time
import hashlib

import numpy as np

from pathlib import Path
from datetime import datetime, timezone

from src.embeddings.embedding_model import EmbeddingModel


def main():

    input_path = Path(
        "data/processed/repository_chunks.json"
    )

    output_dir = Path("data/vector_store")

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    start_time = time.perf_counter()

    raw_data = input_path.read_bytes()

    chunks = json.loads(raw_data)

    if not chunks:
        raise ValueError("Base de chunks vazia.")

    documents = [
        chunk["text"]
        for chunk in chunks
    ]

    print(f"Documentos carregados: {len(documents)}")

    print("Carregando modelo de embeddings...")

    model = EmbeddingModel()

    # Verifica documentos acima do limite do modelo
    tokenized = model.model.tokenizer(
        [f"passage: {text}" for text in documents],
        truncation=False,
        padding=False
    )

    token_limit = model.model.max_seq_length

    oversized = sum(
        len(tokens) > token_limit
        for tokens in tokenized["input_ids"]
    )

    print(f"Limite de tokens: {token_limit}")
    print(f"Chunks acima do limite: {oversized}")

    print("Gerando embeddings...")

    embeddings = model.encode_documents(
        documents,
        batch_size=16
    )

    if not np.isfinite(embeddings).all():
        raise ValueError("Embeddings invalidos.")

    if embeddings.shape != (
        len(chunks),
        model.dimension
    ):
        raise ValueError("Dimensoes inconsistentes.")

    norms = np.linalg.norm(
        embeddings,
        axis=1
    )

    if not np.allclose(norms, 1.0, atol=1e-5):
        raise ValueError("Vetores nao normalizados.")

    np.save(
        output_dir / "embeddings.npy",
        embeddings
    )

    elapsed = time.perf_counter() - start_time

    metadata = {
        "model": model.MODEL_NAME,
        "documents": len(documents),
        "dimensions": model.dimension,
        "dtype": str(embeddings.dtype),
        "normalized": True,
        "batch_size": 16,
        "max_tokens": token_limit,
        "oversized_chunks": oversized,
        "source_sha256": hashlib.sha256(
            raw_data
        ).hexdigest(),
        "chunk_ids": [
            chunk["chunk_id"]
            for chunk in chunks
        ],
        "processing_seconds": round(elapsed, 2),
        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    with (
        output_dir / "metadata.json"
    ).open("w", encoding="utf-8") as file:

        json.dump(
            metadata,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("\nProcessamento finalizado.")
    print(f"Shape: {embeddings.shape}")
    print(f"Tipo: {embeddings.dtype}")
    print(f"Norma media: {norms.mean():.6f}")
    print(f"Tempo total: {elapsed:.2f} segundos")
    print(f"Memoria: {embeddings.nbytes / 1024**2:.2f} MB")
    print(f"Arquivos salvos em: {output_dir}")


if __name__ == "__main__":
    main()
