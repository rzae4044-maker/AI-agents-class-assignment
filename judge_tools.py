# /// script
# requires-python = ">=3.10"
# dependencies = [
#     "sentence-transformers",
#     "rapidfuzz",
# ]
# ///
"""Text similarity metrics using Levenshtein ratio and multilingual embeddings."""

from __future__ import annotations

import argparse
import functools
import json
import sys
from pathlib import Path
from typing import TYPE_CHECKING

from rapidfuzz.distance import Levenshtein

if TYPE_CHECKING:
    from sentence_transformers import SentenceTransformer


@functools.lru_cache(maxsize=1)
def _get_model() -> SentenceTransformer:
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("paraphrase-multilingual-MiniLM-L12-v2")


def levenshtein_sim(a: str, b: str) -> float:
    """Return 1 - Levenshtein distance / max(len(a), len(b))."""
    max_len = max(len(a), len(b))
    if max_len == 0:
        return 1.0
    return 1.0 - Levenshtein.distance(a, b) / max_len


def cosine_sim(a: str, b: str) -> float:
    """Return dot product of normalized MiniLM embeddings for a and b."""
    embeddings = _get_model().encode([a, b], normalize_embeddings=True)
    return float(embeddings[0] @ embeddings[1])


def cosine_dist(a: str, b: str) -> float:
    """Return 1 - cosine_sim(a, b)."""
    return 1.0 - cosine_sim(a, b)


def compare_texts(a: str, b: str) -> dict[str, float]:
    """Compute levenshtein_sim, cosine_sim, and cosine_dist for two strings."""
    cos_sim = cosine_sim(a, b)
    return {
        "levenshtein_sim": levenshtein_sim(a, b),
        "cosine_sim": cos_sim,
        "cosine_dist": 1.0 - cos_sim,
    }


def main(argv: list[str] | None = None) -> int:
    """CLI entry point comparing two UTF-8 files and printing JSON metrics."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(
        description="Compare two UTF-8 text files with Levenshtein and cosine similarity."
    )
    parser.add_argument("file_a", type=Path, help="Path to first UTF-8 text file")
    parser.add_argument("file_b", type=Path, help="Path to second UTF-8 text file")
    args = parser.parse_args(argv)

    text_a = args.file_a.read_text(encoding="utf-8")
    text_b = args.file_b.read_text(encoding="utf-8")
    print(json.dumps(compare_texts(text_a, text_b), indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
