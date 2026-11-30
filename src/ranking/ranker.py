"""Bounded semantic ranking for dynamically discovered repositories."""
import re
import unicodedata

import numpy as np

from src.processing.text_processor import TextProcessor

MAX_REPOSITORIES = 16
MAX_README_CHARACTERS = 30_000
MAX_CHUNKS_PER_REPOSITORY = 3
MINIMUM_RESULT_SCORE = 0.20
EDUCATIONAL = re.compile(
    r"\b(courses?|tutorials?|exercises?|learning|lessons?|curriculum|"
    r"assignments?|cursos?|exercicios?|aulas?|aprenda|praticas?|"
    r"roadmap|workshop|beginners?|projects?|projetos?)\b"
)


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", (text or "").casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def topic_query(topic: str) -> str:
    """Allow common programming names while removing GitHub query syntax."""
    if not isinstance(topic, str):
        return ""
    topic = re.sub(r"[^\w\s.+#-]", " ", topic, flags=re.UNICODE)
    return " ".join(topic.split())[:100]


def expand_github_queries(topic: str) -> list[str]:
    """Small bilingual discovery expansion; topic remains unrestricted by domain."""
    topic = topic_query(topic)
    if not topic:
        raise ValueError("Informe um tema válido.")
    suffix = "is:public archived:false"
    return [
        f'"{topic}" in:name,description {suffix}',
        f'"{topic}" tutorial OR course OR learning in:name,description,readme {suffix}',
        f'"{topic}" exercises OR projects OR practice in:name,description,readme {suffix}',
    ]


def deduplicate_repositories(groups: list[list[dict]], limit: int = MAX_REPOSITORIES) -> list[dict]:
    if limit <= 0:
        raise ValueError("O limite deve ser positivo.")
    unique: dict[int, dict] = {}
    for offset in range(max((len(group) for group in groups), default=0)):
        for group in groups:
            if offset >= len(group):
                continue
            repository = group[offset]
            repository_id = repository.get("id")
            if isinstance(repository_id, int):
                unique.setdefault(repository_id, repository)
                if len(unique) >= limit:
                    return list(unique.values())
    return list(unique.values())


def rank_repositories(repositories: list[dict], topic: str, goal: str, model) -> list[dict]:
    if not repositories:
        return []
    topic = topic_query(topic)
    if not topic:
        raise ValueError("Informe um tema válido.")
    query_text = f"{topic}. {goal.strip()}" if goal.strip() else f"Quero aprender {topic}"
    query = query_text[:280]
    terms = set(re.findall(r"[\w]+(?:\+\+|#)?", normalize(f"{topic} {goal}")))
    terms -= {"quero", "aprender", "estudar", "com", "para", "de", "do", "da", "the", "and", "with", "for", "a", "o", "e", "in", "to"}

    passages: list[str] = []
    spans: list[tuple[int, int, str, bool]] = []
    for repo in repositories[:MAX_REPOSITORIES]:
        name = str(repo.get("name") or "")[:300]
        description = str(repo.get("description") or "")[:1_000]
        topics = repo.get("topics") or []
        topics_text = " ".join(str(item)[:80] for item in topics[:20])
        header = TextProcessor.clean_external_text(f"{name}. {description}. {topics_text}")[:1_500]
        body = TextProcessor.clean_external_text(str(repo.get("readme") or "")[:MAX_README_CHARACTERS])
        body_chunks = TextProcessor.chunk_by_tokens(
            body, model.tokenizer, max_tokens=450, overlap=48
        )
        # Limit work per repository, but sample throughout long READMEs and keep a
        # lexically useful passage when the README contains explicit query terms.
        if len(body_chunks) > MAX_CHUNKS_PER_REPOSITORY - 1:
            stride = max(1, (len(body_chunks) - 1) // (MAX_CHUNKS_PER_REPOSITORY - 2))
            sampled = [body_chunks[index] for index in range(0, len(body_chunks), stride)]
            body_chunks = sampled[: MAX_CHUNKS_PER_REPOSITORY - 1]
            if terms:
                best = max(body_chunks, key=lambda chunk: len(set(re.findall(r"[\w]+", normalize(chunk))) & terms))
                body_chunks[-1] = best
        start = len(passages)
        passages.append(header or name or "GitHub repository")
        passages.extend(body_chunks)
        spans.append((start, len(passages), header, bool(body)))

    if not passages:
        return []
    doc_vectors = model.encode_documents(passages, batch_size=8)
    query_vector = model.encode_query(query)
    scores = np.asarray(doc_vectors @ query_vector).reshape(-1)
    if not np.isfinite(scores).all():
        raise ValueError("O modelo retornou scores inválidos.")

    results = []
    for repo, (start, end, header, has_readme) in zip(repositories[:MAX_REPOSITORIES], spans):
        header_score = float(scores[start])
        chunk_indices = list(range(start + 1, end))
        if chunk_indices:
            best_index = max(chunk_indices, key=lambda index: float(scores[index]))
            body_score = float(np.mean(sorted((float(scores[index]) for index in chunk_indices), reverse=True)[:2]))
            evidence = passages[best_index]
        else:
            body_score = header_score
            evidence = header
        educational = bool(EDUCATIONAL.search(normalize(header + " " + evidence)))
        score = 0.4 * header_score + 0.6 * body_score + (0.02 if educational else 0.0)
        if score < MINIMUM_RESULT_SCORE:
            continue
        results.append({
            **{key: value for key, value in repo.items() if key != "readme"},
            "score": score,
            "evidence": evidence[:1_200],
            "has_readme": has_readme,
            "educational": educational,
        })
    return sorted(results, key=lambda item: (-item["score"], str(item.get("name", "")).casefold()))
