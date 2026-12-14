"""Evaluate how well the chatbot finds the right Korean slang word.

Run it with:  python evaluate.py
It works offline (no API keys needed).

The test set (data/test_set.csv) has 40 slang words. Each word is typed 3 ways:
    korean    - in Korean letters          (갑분싸)
    official  - official romanization      (gapbunssa)
    informal  - how people often type it   (gabboonssa)

For each input we check which Korean word(s) the chatbot would search for:
    1. a match in our slang CSV, or
    2. the word itself if it was typed in Korean, or
    3. the Hangul guesses made from the English letters.

We report two numbers for each input type:
    Top-1 accuracy - the FIRST word the chatbot tries is the right one
    Top-6 accuracy - the right word is ANY of the words the chatbot tries
                     (the chatbot tries up to 6 guesses in the dictionary API)
"""

import csv
from pathlib import Path

from dictionary import load_dictionary, lookup
from romanize import is_korean, korean_guesses

TEST_FILE = Path(__file__).parent / "data" / "test_set.csv"
RESULTS_FILE = Path(__file__).parent / "data" / "evaluation_results.csv"

# Same number as MAX_GUESSES in chatbot.py
MAX_GUESSES = 6

INPUT_TYPES = ["korean", "official", "informal"]

SLANG_DICTIONARY = load_dictionary()


def load_test_set():
    """Read the test words from data/test_set.csv."""

    with TEST_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def words_to_try(typed):
    """Return (list of Korean words the chatbot would try, where they came from).

    This follows the same steps as chatbot_response in chatbot.py,
    but stops before calling the dictionary API.
    """

    # 1. Our slang CSV (Korean or English letters)
    matches = lookup(typed, SLANG_DICTIONARY)

    if matches:
        return [slang for slang, score in matches], "csv"

    # 2. Typed in Korean: the chatbot searches the word as it is
    if is_korean(typed):
        return [typed], "as typed"

    # 3. Typed in English letters: Hangul guesses
    return korean_guesses(typed, MAX_GUESSES), "guess"


def evaluate():

    test_set = load_test_set()

    results = []

    for row in test_set:
        answer = row["slang"]

        for input_type in INPUT_TYPES:

            # The Korean column is the slang word itself
            if input_type == "korean":
                typed = row["slang"]
            else:
                typed = row[input_type]

            tried, step = words_to_try(typed)

            if tried:
                first_try = tried[0]
            else:
                first_try = ""

            results.append({
                "slang": answer,
                "input_type": input_type,
                "typed": typed,
                "step": step,
                "first_try": first_try,
                "all_tries": " ".join(tried),
                "top1_correct": first_try == answer,
                "top6_correct": answer in tried,
            })

    return results


def print_summary(results):
    """Print a table of accuracy for each input type."""

    print("=" * 52)
    print(f"{'Input type':<12}{'Cases':>7}{'Top-1':>15}{'Top-6':>15}")
    print("-" * 52)

    for input_type in INPUT_TYPES + ["all"]:

        if input_type == "all":
            rows = results
        else:
            rows = [r for r in results if r["input_type"] == input_type]

        total = len(rows)
        top1 = sum(1 for r in rows if r["top1_correct"])
        top6 = sum(1 for r in rows if r["top6_correct"])

        top1_text = f"{top1} ({top1 / total:.0%})"
        top6_text = f"{top6} ({top6 / total:.0%})"

        print(f"{input_type:<12}{total:>7}{top1_text:>15}{top6_text:>15}")

    print("=" * 52)


def print_failures(results):
    """List every input where the right word was not found at all."""

    failures = [r for r in results if not r["top6_correct"]]

    print(f"\nNot found ({len(failures)} inputs):")

    for r in failures:
        tried = r["all_tries"] or "(no guesses)"
        print(f"  {r['input_type']:<10}{r['typed']:<16}expected {r['slang']:<6}tried: {tried}")


def save_results(results):
    """Save every result to a CSV file so it can be used in the report."""

    with RESULTS_FILE.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=results[0].keys())
        writer.writeheader()
        writer.writerows(results)

    print(f"\nAll results saved to {RESULTS_FILE}")


if __name__ == "__main__":
    results = evaluate()
    print_summary(results)
    print_failures(results)
    save_results(results)
