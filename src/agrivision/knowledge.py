"""Local TF-IDF retrieval over user-supplied agricultural reference files."""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MAX_SOURCE_BYTES = 5 * 1024 * 1024
MAX_TOTAL_CHARS = 2_000_000
MAX_PASSAGES = 3_000


@dataclass(frozen=True)
class Passage:
    source: str
    text: str
    page: int | None = None


def extract_passages(files: list[tuple[str, bytes]], chunk_size: int = 900, overlap: int = 120) -> list[Passage]:
    passages: list[Passage] = []
    total_chars = 0
    for name, data in files:
        if len(data) > MAX_SOURCE_BYTES:
            raise ValueError(f"{name} is larger than the 5 MB per-file limit.")
        suffix = name.lower().rsplit(".", 1)[-1] if "." in name else ""
        if suffix in {"txt", "md"}:
            pages = [(None, data.decode("utf-8-sig", errors="replace"))]
        elif suffix == "pdf":
            try:
                from pypdf import PdfReader
            except ImportError as exc:
                raise ValueError("PDF support is optional; install with `python -m pip install -e \".[pdf]\"`.") from exc
            pages = [(index + 1, page.extract_text() or "") for index, page in enumerate(PdfReader(BytesIO(data)).pages)]
        else:
            raise ValueError(f"Unsupported source file: {name}. Upload TXT, Markdown, or PDF.")
        for page_number, text in pages:
            text = " ".join(text.split())
            total_chars += len(text)
            if total_chars > MAX_TOTAL_CHARS:
                raise ValueError("The combined extracted documents exceed the 2-million-character limit.")
            start = 0
            while start < len(text):
                piece = text[start : start + chunk_size].strip()
                if piece:
                    passages.append(Passage(name, piece, page_number))
                    if len(passages) > MAX_PASSAGES:
                        raise ValueError("The documents create too many passages (maximum 3,000). Upload fewer or shorter files.")
                start += chunk_size - overlap
    return passages


def retrieve(question: str, passages: list[Passage], top_k: int = 4) -> list[tuple[Passage, float]]:
    if not question.strip() or not passages:
        return []
    vectorizer = TfidfVectorizer(stop_words="english", ngram_range=(1, 2))
    try:
        matrix = vectorizer.fit_transform([passage.text for passage in passages] + [question])
    except ValueError:  # Empty vocabulary when text contains only stop words/punctuation.
        return []
    scores = cosine_similarity(matrix[-1], matrix[:-1]).ravel()
    indices = scores.argsort()[::-1]
    return [(passages[int(index)], float(scores[index])) for index in indices[:top_k] if scores[index] >= 0.03]
