"""The chatbot's brain: turn a user's word into an answer.

Steps for each word:
    1. Look in our slang CSV (Korean or English letters).
    2. Not in the CSV and typed in Korean: search the Urimalsaem dictionary API.
    3. Not in the CSV and typed in English letters: guess the Korean spelling
       and search the Urimalsaem dictionary API with each guess.
Korean meanings are translated to English with DeepL (translator.py).

main.py and app.py both call chatbot_response().
"""

from html import unescape

from dictionary import load_dictionary, lookup
from onterm_api import search_term
from romanize import is_korean, korean_guesses
from translator import translate_to_english

# Load the slang CSV once, when the program starts
SLANG_DICTIONARY = load_dictionary()


def slang_answer(slang, score, user_word):
    """Make the answer text for a word found in our slang CSV."""

    entry = SLANG_DICTIONARY[slang]

    if score < 1.0:
        title = f"Closest slang match for '{user_word}': {slang} ({round(score * 100)}% similar)"
    else:
        title = f"Slang dictionary: {slang}"

    meaning = entry.get("meaning", "")

    return (
        f"{title}\n"
        f"Standard Korean: {entry.get('standard', '')}\n"
        f"Korean: {meaning}\n"
        f"English: {translate_to_english(meaning)}\n"
        f"Source: {entry.get('source', '')} {entry.get('source_url', '')}"
    )


def chatbot_response(user_input):
    """Return the chatbot's answer (Korean and English) for one word."""

    user_word = user_input.strip()

    if not user_word:
        return "Please enter a Korean word."

    # 1. Look in our slang CSV (Korean or English letters)
    matches = lookup(user_word, SLANG_DICTIONARY)

    if matches:
        slang, score = matches[0]
        answer = slang_answer(slang, score, user_word)

        # Also show other close matches
        if len(matches) > 1:
            other_words = [other for other, other_score in matches[1:]]
            answer += "\n\nOther possible matches: " + ", ".join(other_words)

        # Search the dictionary API with the Korean spelling
        api_answer = official_dictionary_response(slang)

        if api_answer.startswith("No "):
            return answer

        return answer + "\n\n" + api_answer

    # 2. Not in the CSV, typed in Korean: ask the dictionary API
    if is_korean(user_word):
        return official_dictionary_response(user_word)

    # 3. Not in the CSV, typed in English letters: guess the Korean spelling
    return romanized_dictionary_response(user_word)


# How many Hangul guesses to try in the dictionary API for romanized input.
MAX_GUESSES = 6


def romanized_dictionary_response(user_word):
    """Guess the Korean spelling of an English-letter word
    (worabel -> 워라벨, 워라밸, ...) and try each guess in the dictionary API."""

    guesses = korean_guesses(user_word, MAX_GUESSES)

    if not guesses:
        return (
            f"'{user_word}' doesn't look like Korean in English letters. "
            "Try another spelling or type the word in Korean."
        )

    for guess in guesses:

        definitions, error = get_definitions(guess)

        # Found it
        if definitions:
            return (
                f"Interpreted '{user_word}' as {guess} "
                "(a guess from the pronunciation).\n\n"
                + format_definitions(definitions)
            )

        # API key missing, connection problem, etc.: stop and show the error
        if not error.startswith("No "):
            return error

    return (
        f"No dictionary entry found for '{user_word}'. "
        f"Tried: {', '.join(guesses)}. "
        "Try another spelling or type the word in Korean."
    )


def official_dictionary_response(word):
    """Search the Urimalsaem dictionary API and return the answer text."""

    definitions, error = get_definitions(word)

    if error:
        return error

    return format_definitions(definitions)


def get_definitions(word):
    """Return (definitions, error_message) from the dictionary API.

    Only keeps entries that are exactly the searched word
    and are everyday words (no specialist category such as law or medicine).
    """

    result = search_term(word)

    if not result["success"]:
        return [], result["message"]

    definitions = []

    for item in result["results"]:

        # Remove hyphens for word comparison
        result_word = item["word"].replace("-", "").strip()

        if result_word != word.replace("-", ""):
            continue

        # Only keep entries without a specialist category
        if item["categories"]:
            continue

        # Turn HTML codes like &amp; back into normal characters
        definition = unescape(item["definition"])

        definitions.append({
            "sense_no": item["sense_no"],
            "definition": definition
        })

    if not definitions:
        return [], (
            "No definitions without a specialist category "
            "were found."
        )

    return definitions, None


def format_definitions(definitions):
    """Show each definition in Korean and in English."""

    output = []

    for index, item in enumerate(definitions, start=1):

        korean_definition = item["definition"]

        # Translate Korean definition into English
        english_translation = translate_to_english(
            korean_definition
        )

        output.append(
            f"Definition {index}:\n"
            f"Korean: {korean_definition}\n"
            f"English: {english_translation}"
        )

    return "\n\n".join(output)
