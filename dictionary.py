"""Load and search the project's local Korean slang dictionary."""

from __future__ import annotations

import csv
import re
from difflib import SequenceMatcher
from pathlib import Path
from typing import Any

from romanize import clean_spelling, is_korean, romanize, romanize_pronounced

DATA_FILE = Path(__file__).parent / "data" / "slang_dictionary.csv"


def load_dictionary(path: str | Path = DATA_FILE) -> dict[str, dict[str, str]]:
    """Load slang entries from CSV. Returns an empty dict if the file is absent."""
    dictionary: dict[str, dict[str, str]] = {}
    csv_path = Path(path)

    if not csv_path.exists():
        return dictionary

    with csv_path.open("r", encoding="utf-8-sig", newline="") as file:
        reader = csv.DictReader(file)
        for row in reader:
            slang = (row.get("slang") or "").strip()
            if slang:
                dictionary[slang] = {
                    key: (value or "").strip()
                    for key, value in row.items()
                    if key is not None
                }
    return dictionary


def find_known_slang(text: str, dictionary: dict[str, dict[str, str]]) -> list[str]:
    """Find all dictionary expressions contained in a sentence.

    Longer expressions are returned first to reduce overlap problems.
    This simple substring matcher is intentionally transparent for a class project;
    it may still match a slang expression inside a larger word.
    """
    found = [term for term in dictionary if term and term in text]
    return sorted(found, key=len, reverse=True)


def dictionary_translate(
    text: str, dictionary: dict[str, dict[str, str]], matches: list[str] | None = None
) -> tuple[str, list[dict[str, Any]]]:
    """Replace known slang strings with their standard-language equivalents."""
    matches = matches if matches is not None else find_known_slang(text, dictionary)
    normalized = text
    entries: list[dict[str, Any]] = []

    for slang in matches:
        entry = dictionary[slang]
        standard = (entry.get("standard") or "").strip()
        if standard:
            normalized = normalized.replace(slang, standard)
        entries.append({
            "slang": slang,
            "standard": standard,
            "meaning": entry.get("meaning", ""),
            "category": entry.get("category", ""),
            "source": entry.get("source", ""),
            "source_url": entry.get("source_url", ""),
        })

    return normalized, entries


def get_spellings(slang, entry):
    """List every English spelling we accept for one slang word.

    Example for 킹받네: kingbatne (written), kingbanne (spoken),
    plus any extra spellings in the CSV `romanization` column.
    """

    spellings = []

    # 1. Letter by letter
    spellings.append(romanize(slang))

    # 2. As it sounds (official rules, from ko-pron)
    spellings.append(romanize_pronounced(slang))

    # 3. Extra spellings from the CSV, separated by "|"
    extra = entry.get("romanization", "")
    for spelling in extra.split("|"):
        spellings.append(spelling)

    # Clean them and drop empty ones
    cleaned = []
    for spelling in spellings:
        spelling = clean_spelling(spelling)
        if spelling and spelling not in cleaned:
            cleaned.append(spelling)

    return cleaned


def lookup(user_word, dictionary):
    """Find a slang word typed in Korean or in English letters.

    Returns a list of (slang, score) pairs, best first.
    Score 1.0 means an exact match. A lower score means a close match
    (for example a typo). Matches below 0.75 are ignored.
    """

    user_word = user_word.strip()

    # Typed in Korean: look it up directly
    if is_korean(user_word):
        if user_word in dictionary:
            return [(user_word, 1.0)]
        return []

    # Typed in English letters: compare with every spelling we know
    typed = clean_spelling(user_word)

    if not typed:
        return []

    matches = []

    for slang, entry in dictionary.items():
        best_score = 0

        for spelling in get_spellings(slang, entry):
            score = SequenceMatcher(None, typed, spelling).ratio()
            if score > best_score:
                best_score = score

        if best_score >= 0.75:
            matches.append((slang, best_score))

    # Best match first, keep the top 3
    matches.sort(key=lambda match: match[1], reverse=True)

    return matches[:3]
