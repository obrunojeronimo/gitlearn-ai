
import time

from src.retrieval.semantic_search import SemanticSearchEngine


def main():

    print("=" * 60)
    print("GITLEARN AI")
    print("Semantic Repository Discovery")
    print("=" * 60)

    print("\nCarregando motor semantico...")

    engine = SemanticSearchEngine()

    print(
        f"Chunks indexados: {len(engine.chunks)}"
    )

    print("\nMotor de busca pronto.")
    print("Digite 'sair' para encerrar.")

    while True:

        query = input(
            "\nO que voce deseja aprender? "
        ).strip()

        if query.lower() == "sair":
            break

        if not query:
            continue

        start_time = time.perf_counter()

        results = engine.search(
            query=query,
            top_k=10,
            aggregation="mean_top3"
        )

        elapsed = (
            time.perf_counter() - start_time
        )

        print(f"\nConsulta: {query}")
        print(f"Resultados: {len(results)}")
        print(f"Tempo de busca: {elapsed:.4f}s")

        for position, result in enumerate(
            results,
            start=1
        ):

            print("\n" + "-" * 60)

            print(
                f"{position}. {result['repository']}"
            )

            print(
                f"Score semantico: "
                f"{result['score']:.4f}"
            )

            print(
                f"Estrelas: {result['stars']}"
            )

            print(
                f"Chunks: {result['total_chunks']}"
            )

            print(f"URL: {result['url']}")

            print("\nEvidencia textual:")

            print(
                result["best_chunk"][:350]
            )

    print("\nGitLearn AI encerrado.")


if __name__ == "__main__":

    try:
        main()

    except (KeyboardInterrupt, EOFError):

        print("\nGitLearn AI encerrado.")
