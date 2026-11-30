"""Compare semantic similarity for a small set of historical example passages."""
from src.embeddings.embedding_model import EmbeddingModel


def main():
    model = EmbeddingModel()
    documents = [
        "Learn SQL with practical JOIN exercises.",
        "Python programming for data science.",
        "Introduction to Docker and Kubernetes.",
        "Curso de banco de dados relacionais com SQL.",
        "Training large language models with PyTorch.",
    ]
    query = "Quero aprender SQL com exercicios praticos"
    document_vectors = model.encode_documents(documents)
    query_vector = model.encode_query(query)
    scores = document_vectors @ query_vector
    results = sorted(zip(documents, scores), key=lambda item: item[1], reverse=True)

    print(f"\nConsulta: {query}\n")
    for position, (document, score) in enumerate(results, start=1):
        print(f"{position}. {document}")
        print(f"Similaridade: {score:.4f}\n")


if __name__ == "__main__":
    main()
