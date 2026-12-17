"""Deterministic character-level and word-level text noise injection."""

from __future__ import annotations

import argparse
import random
import re
import sys
from pathlib import Path

QWERTY_NEIGHBORS: dict[str, str] = {
    "q": "was", "w": "qeasd", "e": "wrsdf", "r": "etdfg", "t": "ryfgh",
    "y": "tughj", "u": "yihjk", "i": "uojkl", "o": "ipkl", "p": "ol",
    "a": "qwszx", "s": "qweadzxc", "d": "wersfxcv", "f": "ertdgcvb",
    "g": "rtyfhvbn", "h": "tyugjbnm", "j": "yuihknm", "k": "uiojlm",
    "l": "iopk", "z": "asx", "x": "asdzc", "c": "sdfxv", "v": "dfgcb",
    "b": "fghvn", "n": "ghjbm", "m": "hjkn",
}

UNRELATED_WORDS: tuple[str, ...] = (
    "banana", "spaceship", "violin", "umbrella", "kangaroo", "telescope",
    "pancake", "volcano", "penguin", "saxophone", "lighthouse", "pineapple",
    "submarine", "hedgehog", "compass", "accordion", "glacier", "flamingo",
    "trampoline", "microscope", "cactus", "boomerang", "lantern", "crocodile",
    "windmill", "avocado", "carousel", "harmonica", "dolphin", "mushroom",
    "parachute", "pretzel", "cathedral", "dragonfly", "keyboard", "octopus",
    "snowflake", "backpack", "waterfall", "chameleon",
)

WORD_RE = re.compile(r"([A-Za-z]+(?:'[A-Za-z]+)?)")


def _validate_level(level: float) -> None:
    if not 0.0 <= level <= 1.0:
        raise ValueError(f"level must be between 0.0 and 1.0, got {level}")


def _neighbor_char(ch: str, rng: random.Random) -> str:
    pool = QWERTY_NEIGHBORS.get(ch.lower(), "abcdefghijklmnopqrstuvwxyz")
    replacement = rng.choice(pool)
    return replacement.upper() if ch.isupper() else replacement


def _match_case(replacement: str, original: str) -> str:
    if original.isupper() and len(original) > 1:
        return replacement.upper()
    if original[0].isupper():
        return replacement.capitalize()
    return replacement


def char_noise(text: str, level: float, seed: int | None = None) -> str:
    """Apply character noise (replace, delete, or swap) to a fraction of letters."""
    _validate_level(level)
    rng = random.Random(seed)
    chars = list(text)
    letter_indices = [i for i, ch in enumerate(chars) if ch.isalpha()]
    count = round(len(letter_indices) * level)
    for idx in sorted(rng.sample(letter_indices, count)):
        if not chars[idx]:
            continue
        op = rng.choice(("replace", "delete", "swap"))
        if op == "swap" and not (idx + 1 < len(chars) and chars[idx + 1].isalpha()):
            op = rng.choice(("replace", "delete"))
        if op == "replace":
            chars[idx] = _neighbor_char(chars[idx], rng)
        elif op == "delete":
            chars[idx] = ""
        else:
            chars[idx], chars[idx + 1] = chars[idx + 1], chars[idx]
    return "".join(chars)


def word_noise(text: str, level: float, seed: int | None = None) -> str:
    """Replace a fraction of words with unrelated English words, keeping punctuation."""
    _validate_level(level)
    rng = random.Random(seed)
    parts = WORD_RE.split(text)
    word_indices = list(range(1, len(parts), 2))
    count = round(len(word_indices) * level)
    chosen = set(rng.sample(word_indices, count))
    for idx in word_indices:
        if idx not in chosen:
            continue
        orig = parts[idx]
        candidate = rng.choice(UNRELATED_WORDS)
        while candidate == orig.lower():
            candidate = rng.choice(UNRELATED_WORDS)
        parts[idx] = _match_case(candidate, orig)
    return "".join(parts)


def main(argv: list[str] | None = None) -> int:
    """CLI entry point for injecting noise into a UTF-8 text file."""
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="Inject char or word noise into text.")
    parser.add_argument("file", type=Path, help="Path to UTF-8 input text file")
    parser.add_argument("--type", dest="noise_type", choices=("char", "word"), required=True)
    parser.add_argument("--level", type=float, default=0.2, help="Noise fraction in [0.0, 1.0]")
    parser.add_argument("--seed", type=int, default=42, help="Random seed")
    args = parser.parse_args(argv)

    text = args.file.read_text(encoding="utf-8")
    fn = char_noise if args.noise_type == "char" else word_noise
    output = fn(text, level=args.level, seed=args.seed)
    sys.stdout.write(output if output.endswith("\n") else f"{output}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
