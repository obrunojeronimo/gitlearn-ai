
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

    @staticmethod
    def clean_external_text(text: str) -> str:
        """Remove common Markdown/HTML noise without rendering external markup."""
        from html import unescape

        text = unescape(text or "")
        text = re.sub(r"<!--.*?-->", " ", text, flags=re.DOTALL)
        text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", text)
        text = re.sub(r"<[^>]{0,500}>", " ", text)
        text = re.sub(r"https?://\S+", " ", text)
        text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
        return re.sub(r"\s+", " ", text).strip()

    @staticmethod
    def chunk_by_tokens(
        text: str,
        tokenizer,
        *,
        max_tokens: int = 450,
        overlap: int = 48,
    ) -> list[str]:
        """Split text by the model tokenizer so passage prefixes fit the context."""
        if max_tokens <= 0 or not 0 <= overlap < max_tokens:
            raise ValueError("Limites de tokens inválidos.")
        if not text.strip():
            return []
        token_ids = tokenizer.encode(text, add_special_tokens=False)
        if not token_ids:
            return []
        step = max_tokens - overlap
        chunks = []
        for start in range(0, len(token_ids), step):
            piece = token_ids[start : start + max_tokens]
            chunk = tokenizer.decode(piece, skip_special_tokens=True).strip()
            if chunk:
                chunks.append(chunk)
            if start + max_tokens >= len(token_ids):
                break
        return chunks
