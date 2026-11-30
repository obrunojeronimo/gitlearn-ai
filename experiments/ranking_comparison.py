
from src.retrieval.semantic_search import SemanticSearchEngine


engine = SemanticSearchEngine()

query = "Quero aprender SQL com exercicios praticos"

for method in ["max", "mean_top3"]:

    print("\n" + "=" * 60)

    print(f"METODO: {method}")

    results = engine.search(
        query=query,
        top_k=10,
        aggregation=method
    )

    for position, result in enumerate(
        results,
        start=1
    ):

        print(
            f"{position:02d} | "
            f"{result['score']:.4f} | "
            f"{result['repository']} | "
            f"Chunks: {result['total_chunks']}"
        )
