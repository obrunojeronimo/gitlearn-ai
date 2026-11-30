
import csv
import json
import math
import argparse

from pathlib import Path

from src.retrieval.hybrid_search import (
    HybridSearchEngine
)


RAW_PATH = Path(
    "data/raw/repositories_sql_baseline.json"
)

EVALUATION_PATH = Path(
    "data/evaluation/relevance_labels.csv"
)

QUERIES = {
    "Q01": "Quero aprender SQL do basico ao avancado",
    "Q02": "Quero aprender SQL com exercicios de JOIN",
    "Q03": "Quero aprender SQL para analise de dados"
}

METHODS = [
    "semantic",
    "lexical",
    "hybrid"
]


def load_repositories():

    return json.loads(
        RAW_PATH.read_text(encoding="utf-8")
    )


def generate_labels():

    if EVALUATION_PATH.exists():
        raise FileExistsError(
            "O arquivo de avaliacao ja existe."
        )

    repositories = sorted(
        load_repositories(),
        key=lambda repo: repo["full_name"].lower()
    )

    EVALUATION_PATH.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with EVALUATION_PATH.open(
        "w",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        writer = csv.writer(
            file,
            delimiter=";"
        )

        writer.writerow([
            "query_id",
            "query",
            "repository_id",
            "repository",
            "url",
            "relevance",
            "notes"
        ])

        for query_id, query in QUERIES.items():

            for repo in repositories:

                writer.writerow([
                    query_id,
                    query,
                    repo["id"],
                    repo["full_name"],
                    repo["url"],
                    "",
                    ""
                ])

    print("Arquivo gerado:", EVALUATION_PATH)

    print(
        "Total de avaliacoes:",
        len(QUERIES) * len(repositories)
    )


def load_labels():

    labels = {}

    with EVALUATION_PATH.open(
        encoding="utf-8-sig",
        newline=""
    ) as file:

        reader = csv.DictReader(
            file,
            delimiter=";"
        )

        for row in reader:

            value = row["relevance"].strip()

            if value not in ("0", "1", "2"):

                raise ValueError(
                    "Todas as relevancias devem "
                    "ser preenchidas com 0, 1 ou 2."
                )

            key = (
                row["query_id"],
                int(row["repository_id"])
            )

            if key in labels:
                raise ValueError(
                    "Avaliacao duplicada."
                )

            labels[key] = int(value)

    expected_keys = {
        (query_id, repo["id"])
        for query_id in QUERIES
        for repo in load_repositories()
    }

    if set(labels) != expected_keys:
        raise ValueError(
            "Base de avaliacoes incompleta "
            "ou inconsistente."
        )

    return labels


def dcg(relevances):

    return sum(
        (2 ** rel - 1)
        / math.log2(position + 2)

        for position, rel
        in enumerate(relevances)
    )


def calculate_metrics(
    results,
    ground_truth,
    k=5
):

    retrieved = [
        ground_truth[result["repository_id"]]
        for result in results[:k]
    ]

    relevant_retrieved = sum(
        rel >= 2
        for rel in retrieved
    )

    total_relevant = sum(
        rel >= 2
        for rel in ground_truth.values()
    )

    precision = relevant_retrieved / k

    recall = (
        relevant_retrieved / total_relevant
        if total_relevant else None
    )

    ideal = sorted(
        ground_truth.values(),
        reverse=True
    )[:k]

    ideal_dcg = dcg(ideal)

    ndcg = (
        dcg(retrieved) / ideal_dcg
        if ideal_dcg else None
    )

    reciprocal_rank = next(
        (
            1 / position
            for position, rel in enumerate(
                retrieved, start=1
            )
            if rel >= 2
        ),
        0.0
    )

    return {
        "precision": precision,
        "recall": recall,
        "ndcg": ndcg,
        "rr": reciprocal_rank
    }


def evaluate():

    labels = load_labels()

    engine = HybridSearchEngine()

    report = []

    for method in METHODS:

        print("\nMETODO:", method.upper())

        for query_id, query in QUERIES.items():

            truth = {
                repo_id: relevance

                for (qid, repo_id), relevance
                in labels.items()

                if qid == query_id
            }

            results = engine.search(
                query=query,
                method=method,
                top_k=5
            )

            metrics = calculate_metrics(
                results,
                truth
            )

            report.append({
                "method": method,
                "query_id": query_id,
                **metrics
            })

            print(query_id, metrics)

    print("\nRESULTADOS MEDIOS")

    for method in METHODS:

        rows = [
            row for row in report
            if row["method"] == method
        ]

        print("\n", method.upper())

        for metric in [
            "precision", "recall", "ndcg", "rr"
        ]:

            values = [
                row[metric]
                for row in rows
                if row[metric] is not None
            ]

            average = (
                sum(values) / len(values)
                if values else None
            )

            print(
                metric,
                round(average, 4)
                if average is not None else "N/A"
            )

    output = EVALUATION_PATH.parent / "results.json"

    output.write_text(
        json.dumps(report, indent=2),
        encoding="utf-8"
    )

    print("\nRelatorio salvo:", output)


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "action",
        choices=["generate", "evaluate"]
    )

    args = parser.parse_args()

    if args.action == "generate":
        generate_labels()
    else:
        evaluate()
