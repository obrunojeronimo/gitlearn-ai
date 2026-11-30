
import time

import faiss
import numpy as np

from src.retrieval.vector_index import VectorIndex
from src.retrieval.semantic_search import SemanticSearchEngine


def numpy_search(embeddings, query, top_k):

    scores = embeddings @ query

    indices = np.argsort(
        -scores,
        kind="stable"
    )[:top_k]

    return scores[indices], indices


def benchmark(function, repetitions=100):

    times = []

    # Warm-up
    for _ in range(10):
        function()

    for _ in range(repetitions):

        start = time.perf_counter_ns()

        function()

        elapsed = (
            time.perf_counter_ns() - start
        )

        times.append(elapsed / 1_000_000)

    return {
        "median_ms": np.median(times),
        "p95_ms": np.percentile(times, 95),
        "mean_ms": np.mean(times)
    }


def main():

    engine = SemanticSearchEngine()

    embeddings = engine.embeddings

    print("FAISS:", faiss.__version__)
    print("NumPy:", np.__version__)
    print("Shape:", embeddings.shape)

    start = time.perf_counter()

    index = VectorIndex(
        dimension=embeddings.shape[1]
    )

    index.build(embeddings)

    build_time = (
        time.perf_counter() - start
    ) * 1000

    print(f"Vetores: {index.total_vectors}")

    print(
        f"Construcao do indice: "
        f"{build_time:.4f} ms"
    )

    queries = [
        "Quero aprender SQL",
        "Exercicios praticos de JOIN",
        "SQL para analise de dados",
        "Funcoes de agregacao GROUP BY",
        "I want to learn SQL",
        "Quero aprender React"
    ]

    for query in queries:

        query_vector = engine.model.encode_query(
            query
        )

        for top_k in [10, len(embeddings)]:

            numpy_scores, numpy_ids = numpy_search(
                embeddings,
                query_vector,
                top_k
            )

            faiss_scores, faiss_ids = index.search(
                query_vector,
                top_k
            )

            overlap = len(
                set(numpy_ids) & set(faiss_ids)
            ) / top_k

            max_difference = np.max(
                np.abs(
                    numpy_scores - faiss_scores
                )
            )

            numpy_stats = benchmark(
                lambda: numpy_search(
                    embeddings,
                    query_vector,
                    top_k
                )
            )

            faiss_stats = benchmark(
                lambda: index.search(
                    query_vector,
                    top_k
                )
            )

            print("\n" + "=" * 60)
            print("Consulta:", query)
            print("Top-K:", top_k)

            print(
                f"Coincidencia dos IDs: "
                f"{overlap:.2%}"
            )

            print(
                f"Maior diferenca dos scores: "
                f"{max_difference:.8f}"
            )

            print(
                f"NumPy mediana: "
                f"{numpy_stats['median_ms']:.6f} ms"
            )

            print(
                f"NumPy P95: "
                f"{numpy_stats['p95_ms']:.6f} ms"
            )

            print(
                f"FAISS mediana: "
                f"{faiss_stats['median_ms']:.6f} ms"
            )

            print(
                f"FAISS P95: "
                f"{faiss_stats['p95_ms']:.6f} ms"
            )

    print("\nBenchmark finalizado.")


if __name__ == "__main__":
    main()
