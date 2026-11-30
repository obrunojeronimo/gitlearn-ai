import numpy as np
import pytest

from src.processing.text_processor import TextProcessor
from src.ranking.ranker import (
    deduplicate_repositories,
    expand_github_queries,
    rank_repositories,
    topic_query,
)


class WordTokenizer:
    def encode(self, text, add_special_tokens=False):
        return text.split()

    def decode(self, tokens, skip_special_tokens=True):
        return " ".join(tokens)


class FakeModel:
    tokenizer = WordTokenizer()

    def encode_documents(self, documents, batch_size=8):
        return np.asarray([[1.0, 0.0] if "python" in doc.casefold() else [0.0, 1.0] for doc in documents])

    def encode_query(self, query):
        return np.asarray([1.0, 0.0])


def test_query_validation_and_language_independent_expansion():
    assert topic_query("  C++ and React! ") == "C++ and React"
    assert len(expand_github_queries("Estatística aplicada")) == 3
    with pytest.raises(ValueError):
        expand_github_queries("!!!")


def test_deduplication_preserves_search_family_fairness():
    groups = [
        [{"id": 1, "source": "a"}, {"id": 2}, {"id": 3}],
        [{"id": 1, "source": "b"}, {"id": 4}, {"id": 5}],
    ]
    found = deduplicate_repositories(groups, limit=4)
    assert [item["id"] for item in found] == [1, 2, 4, 3]
    assert len({item["id"] for item in found}) == len(found)
    assert found[0]["source"] == "a"


def test_text_cleanup_and_tokenizer_chunking():
    text = TextProcessor.clean_external_text("# Python <!-- hidden --> [course](https://example.com) <b>learn</b>")
    assert "hidden" not in text
    assert "https://" not in text
    assert "Python" in text and "course" in text and "learn" in text
    chunks = TextProcessor.chunk_by_tokens("one two three four five", WordTokenizer(), max_tokens=3, overlap=1)
    assert chunks == ["one two three", "three four five"]
    with pytest.raises(ValueError):
        TextProcessor.chunk_by_tokens("x", WordTokenizer(), max_tokens=2, overlap=2)


def test_ranking_uses_relevance_evidence_and_filters_low_scores():
    repositories = [
        {"id": 1, "name": "python-course", "url": "https://github.com/a/b", "description": "Python tutorial", "topics": ["python"], "readme": "Learn Python with projects."},
        {"id": 2, "name": "react-app", "url": "https://github.com/c/d", "description": "React application", "topics": [], "readme": "Frontend application."},
    ]
    results = rank_repositories(repositories, "Python", "projects", FakeModel())
    assert [result["id"] for result in results] == [1]
    assert results[0]["educational"] is True
    assert "Python" in results[0]["evidence"]
    assert "readme" not in results[0]


def test_empty_results_and_empty_input():
    assert rank_repositories([], "Python", "", FakeModel()) == []
    with pytest.raises(ValueError):
        rank_repositories([{"id": 1}], "!!!", "", FakeModel())
