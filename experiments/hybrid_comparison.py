
from src.retrieval.hybrid_search import (
    HybridSearchEngine
)


def main():

    engine = HybridSearchEngine()

    queries = [
        "Quero aprender SQL com exercicios de JOIN",
        "Quero aprender SQL para analise de dados",
        "Quero aprender SQL com Databricks",
        "Quero aprender GROUP BY",
        "I want to learn SQL for data analysis",
        "Quero aprender React"
    ]

    methods = [
        "semantic",
        "lexical",
        "hybrid"
    ]

    for query in queries:

        print("\n" + "=" * 70)
        print("CONSULTA:", query)

        for method in methods:

            print("\nMETODO:", method.upper())

            results = engine.search(
                query=query,
                top_k=5,
                method=method
            )

            if not results:
                print("Nenhum resultado lexical.")

            for position, result in enumerate(
                results, start=1
            ):

                print(
                    f"{position:02d} | "
                    f"{result['score']:.6f} | "
                    f"{result['repository']}"
                )


if __name__ == "__main__":
    main()
