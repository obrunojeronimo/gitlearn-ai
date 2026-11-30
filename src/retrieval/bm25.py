
import re
import math
import unicodedata

from collections import Counter


class BM25:

    STOPWORDS = set("""
        a o as os de da do das dos
        um uma uns umas em no na nos nas
        e ou com para por que como
        quero gostaria aprender estudar
        the a an and or of to in for
        with on is are i want learn
        would like study
    """.split())

    def __init__(
        self,
        documents: list[str],
        k1: float = 1.5,
        b: float = 0.75
    ):

        if not documents:
            raise ValueError("Corpus vazio.")

        if k1 <= 0 or not 0 <= b <= 1:
            raise ValueError("Parametros invalidos.")

        self.k1 = k1
        self.b = b

        self.documents = [
            self.tokenize(doc)
            for doc in documents
        ]

        self.total_documents = len(documents)

        self.document_lengths = [
            len(doc)
            for doc in self.documents
        ]

        self.avgdl = max(
            sum(self.document_lengths)
            / self.total_documents,
            1.0
        )

        self.term_frequencies = [
            Counter(doc)
            for doc in self.documents
        ]

        self.document_frequencies = Counter()

        for doc in self.documents:

            self.document_frequencies.update(
                set(doc)
            )

    @classmethod
    def tokenize(cls, text: str) -> list[str]:

        text = text.lower()

        text = unicodedata.normalize(
            "NFKD", text
        )

        text = "".join(
            char for char in text
            if not unicodedata.combining(char)
        )

        tokens = re.findall(
            r"[a-z0-9]+",
            text
        )

        return [
            token for token in tokens
            if token not in cls.STOPWORDS
        ]

    def idf(self, term: str) -> float:

        df = self.document_frequencies.get(
            term, 0
        )

        return math.log(
            1 + (
                self.total_documents - df + 0.5
            ) / (df + 0.5)
        )

    def score(self, query: str) -> list[float]:

        terms = set(
            self.tokenize(query)
        )

        scores = []

        for index, frequencies in enumerate(
            self.term_frequencies
        ):

            score = 0.0

            document_length = (
                self.document_lengths[index]
            )

            for term in terms:

                frequency = frequencies.get(
                    term, 0
                )

                if frequency == 0:
                    continue

                numerator = (
                    frequency * (self.k1 + 1)
                )

                denominator = (
                    frequency
                    + self.k1 * (
                        1 - self.b
                        + self.b * (
                            document_length
                            / self.avgdl
                        )
                    )
                )

                score += (
                    self.idf(term)
                    * numerator
                    / denominator
                )

            scores.append(score)

        return scores
