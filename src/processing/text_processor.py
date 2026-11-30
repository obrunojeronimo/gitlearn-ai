
import re


class TextProcessor:

    @staticmethod
    def clean_text(text: str) -> str:

        if not text:
            return ""

        # Remove comentarios HTML
        text = re.sub(
            r"<!--.*?-->",
            "",
            text,
            flags=re.DOTALL
        )

        # Remove imagens Markdown
        text = re.sub(
            r"!\[[^\]]*\]\([^)]*\)",
            "",
            text
        )

        # Preserva o texto dos links
        text = re.sub(
            r"\[([^\]]+)\]\([^)]*\)",
            r"\1",
            text
        )

        # Remove marcadores de titulos
        text = re.sub(
            r"^#{1,6}\s+",
            "",
            text,
            flags=re.MULTILINE
        )

        # Normaliza espacos
        text = re.sub(r"\s+", " ", text)

        return text.strip()

    @staticmethod
    def chunk_text(
        text: str,
        chunk_size: int = 90,
        overlap: int = 20
    ) -> list[str]:

        if chunk_size <= 0:
            raise ValueError(
                "chunk_size deve ser positivo."
            )

        if not 0 <= overlap < chunk_size:
            raise ValueError(
                "Overlap invalido."
            )

        words = text.split()

        if not words:
            return []

        chunks = []

        step = chunk_size - overlap

        for start in range(0, len(words), step):

            end = start + chunk_size

            chunk = words[start:end]

            chunks.append(" ".join(chunk))

            if end >= len(words):
                break

        return chunks
