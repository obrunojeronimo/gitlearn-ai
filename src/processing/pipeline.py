
import json

from pathlib import Path

from src.processing.text_processor import TextProcessor


def main():

    input_path = Path(
        "data/raw/repositories.json"
    )

    output_path = Path(
        "data/processed/repository_chunks.json"
    )

    with input_path.open(
        "r",
        encoding="utf-8"
    ) as file:

        repositories = json.load(file)

    processor = TextProcessor()

    dataset = []

    for repo in repositories:

        readme = processor.clean_text(
            repo.get("readme") or ""
        )

        description = processor.clean_text(
            repo.get("description") or ""
        )

        if readme:
            text = readme
            source = "readme"
        else:
            text = description or repo["name"]
            source = "metadata"

        chunks = processor.chunk_text(text)

        for index, chunk in enumerate(chunks):

            record = {
                "chunk_id": f"{repo['id']}_{index}",
                "repository_id": repo["id"],
                "repository_name": repo["full_name"],
                "url": repo["url"],
                "description": description,
                "chunk_index": index,
                "text": chunk,
                "source": source,
                "word_count": len(chunk.split()),
                "stars": repo["stars"],
                "topics": repo.get("topics", []),
                "pushed_at": repo["pushed_at"]
            }

            dataset.append(record)

        print(
            f"{repo['full_name']}: "
            f"{len(chunks)} chunks"
        )

    output_path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    with output_path.open(
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            dataset,
            file,
            ensure_ascii=False,
            indent=2
        )

    print("\nProcessamento finalizado.")
    print(f"Repositorios: {len(repositories)}")
    print(f"Chunks gerados: {len(dataset)}")
    print(f"Arquivo: {output_path}")


if __name__ == "__main__":
    main()
