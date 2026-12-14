"""Change Korean to English letters, and English letters back to Korean.

Korean -> English letters:
    romanize("킹받네")            -> kingbatne  (letter by letter)
    romanize_pronounced("킹받네") -> kingbanne  (as it sounds, official rules)

English letters -> Korean:
    korean_guesses("worabel")    -> 워라벨, 워라밸, ...  (best guesses first)
"""

import re
from difflib import SequenceMatcher

import ko_pron


# Korean letters in the order Unicode uses to build a syllable block.
# Each Korean letter is written next to its English spelling.
FIRST_LETTERS = [
    ("ㄱ", "g"), ("ㄲ", "kk"), ("ㄴ", "n"), ("ㄷ", "d"), ("ㄸ", "tt"),
    ("ㄹ", "r"), ("ㅁ", "m"), ("ㅂ", "b"), ("ㅃ", "pp"), ("ㅅ", "s"),
    ("ㅆ", "ss"), ("ㅇ", ""), ("ㅈ", "j"), ("ㅉ", "jj"), ("ㅊ", "ch"),
    ("ㅋ", "k"), ("ㅌ", "t"), ("ㅍ", "p"), ("ㅎ", "h")
]

VOWELS = [
    ("ㅏ", "a"), ("ㅐ", "ae"), ("ㅑ", "ya"), ("ㅒ", "yae"), ("ㅓ", "eo"),
    ("ㅔ", "e"), ("ㅕ", "yeo"), ("ㅖ", "ye"), ("ㅗ", "o"), ("ㅘ", "wa"),
    ("ㅙ", "wae"), ("ㅚ", "oe"), ("ㅛ", "yo"), ("ㅜ", "u"), ("ㅝ", "wo"),
    ("ㅞ", "we"), ("ㅟ", "wi"), ("ㅠ", "yu"), ("ㅡ", "eu"), ("ㅢ", "ui"),
    ("ㅣ", "i")
]

# "" means the syllable has no final letter.
LAST_LETTERS = [
    ("", ""), ("ㄱ", "k"), ("ㄲ", "k"), ("ㄳ", "k"), ("ㄴ", "n"),
    ("ㄵ", "n"), ("ㄶ", "n"), ("ㄷ", "t"), ("ㄹ", "l"), ("ㄺ", "k"),
    ("ㄻ", "m"), ("ㄼ", "l"), ("ㄽ", "l"), ("ㄾ", "l"), ("ㄿ", "p"),
    ("ㅀ", "l"), ("ㅁ", "m"), ("ㅂ", "p"), ("ㅄ", "p"), ("ㅅ", "t"),
    ("ㅆ", "t"), ("ㅇ", "ng"), ("ㅈ", "t"), ("ㅊ", "t"), ("ㅋ", "k"),
    ("ㅌ", "t"), ("ㅍ", "p"), ("ㅎ", "t")
]


def is_korean(text):
    """Return True if the text contains any Korean letter."""

    for char in text:
        if "가" <= char <= "힣" or "ㄱ" <= char <= "ㅣ":
            return True

    return False


def clean_spelling(text):
    """Make English spellings easy to compare: 'King-Batne!' -> 'kingbatne'."""

    return re.sub("[^a-z]", "", text.lower())


# ---------------------------------------------------------------
# Korean -> English letters
# ---------------------------------------------------------------

def romanize(korean):
    """Spell Korean in English letters, one letter at a time.

    Example: 킹받네 -> kingbatne (follows the written letters)
    """

    result = ""

    for char in korean:

        # Full syllable block such as 킹 or 받
        if "가" <= char <= "힣":
            number = ord(char) - ord("가")
            first = number // 588
            vowel = (number % 588) // 28
            last = number % 28

            result += FIRST_LETTERS[first][1]
            result += VOWELS[vowel][1]
            result += LAST_LETTERS[last][1]

        # Single consonant such as the ㄹ in ㄹㅇ
        else:
            found = False

            for letter, spelling in FIRST_LETTERS:
                if char == letter:
                    result += spelling
                    found = True

            if not found:
                result += char

    return result


def romanize_pronounced(korean):
    """Spell Korean the way it sounds, using the official rules.

    Example: 킹받네 -> kingbanne
    This uses the ko-pron library (based on Wiktionary).
    ko-pron cannot read single consonants such as ㄹㅇ, so we return "".
    """

    try:
        return ko_pron.romanise(korean, "rr")

    except Exception:
        return ""


# ---------------------------------------------------------------
# English letters -> Korean guesses
# ---------------------------------------------------------------

# English spelling -> Korean letters it might stand for.
# The first letter in each list is the official one.
# The others are common informal spellings (for example "e" for ㅐ).
FIRST_GUESSES = {
    "": ["ㅇ"], "g": ["ㄱ"], "kk": ["ㄲ"], "n": ["ㄴ"], "d": ["ㄷ"],
    "tt": ["ㄸ"], "r": ["ㄹ"], "l": ["ㄹ"], "m": ["ㅁ"], "b": ["ㅂ"],
    "pp": ["ㅃ"], "s": ["ㅅ"], "ss": ["ㅆ"], "j": ["ㅈ"], "jj": ["ㅉ"],
    "ch": ["ㅊ"], "k": ["ㅋ", "ㄱ"], "t": ["ㅌ", "ㄷ"], "p": ["ㅍ", "ㅂ"],
    "h": ["ㅎ"]
}

VOWEL_GUESSES = {
    "a": ["ㅏ"], "ae": ["ㅐ"], "ya": ["ㅑ"], "yae": ["ㅒ"], "eo": ["ㅓ"],
    "e": ["ㅔ", "ㅐ"], "yeo": ["ㅕ"], "ye": ["ㅖ", "ㅒ"], "o": ["ㅗ", "ㅓ"],
    "wa": ["ㅘ"], "wae": ["ㅙ"], "oe": ["ㅚ", "ㅙ", "ㅞ"], "yo": ["ㅛ", "ㅕ"],
    "u": ["ㅜ", "ㅡ", "ㅓ"], "oo": ["ㅜ"], "wo": ["ㅝ"],
    "we": ["ㅞ", "ㅙ", "ㅚ"], "wi": ["ㅟ"], "yu": ["ㅠ"], "eu": ["ㅡ"],
    "ui": ["ㅢ"], "i": ["ㅣ"], "ee": ["ㅣ"], "ie": ["ㅣ"]
}

LAST_GUESSES = {
    "": [""], "k": ["ㄱ"], "g": ["ㄱ"], "kk": ["ㄲ"], "n": ["ㄴ"],
    "t": ["ㄷ", "ㅅ", "ㅆ"], "d": ["ㄷ"], "l": ["ㄹ"], "r": ["ㄹ"],
    "m": ["ㅁ"], "p": ["ㅂ"], "b": ["ㅂ"], "ng": ["ㅇ"], "s": ["ㅅ"],
    "ss": ["ㅆ"]
}


def make_syllable(first, vowel, last):
    """Build one Korean syllable block, e.g. ㅋ + ㅣ + ㅇ -> 킹."""

    first_list = [letter for letter, spelling in FIRST_LETTERS]
    vowel_list = [letter for letter, spelling in VOWELS]
    last_list = [letter for letter, spelling in LAST_LETTERS]

    number = (
        first_list.index(first) * 588
        + vowel_list.index(vowel) * 28
        + last_list.index(last)
    )

    return chr(ord("가") + number)


def split_syllables(word):
    """Find every way to cut an English spelling into Korean syllables.

    Example: "worabel" -> wo-ra-bel, wor-a-bel, wo-rab-el, ...
    Each syllable is saved as (first, vowel, last), like ("b", "e", "l").
    """

    if word == "":
        return [[]]

    results = []

    for first in FIRST_GUESSES:
        if not word.startswith(first):
            continue

        after_first = word[len(first):]

        for vowel in VOWEL_GUESSES:
            if not after_first.startswith(vowel):
                continue

            after_vowel = after_first[len(vowel):]

            for last in LAST_GUESSES:
                if not after_vowel.startswith(last):
                    continue

                rest = after_vowel[len(last):]

                # Cut the rest of the word in the same way
                for rest_syllables in split_syllables(rest):
                    results.append([(first, vowel, last)] + rest_syllables)

    return results


def guess_score(word, korean_word):
    """Score a guess. Smaller is better (used for sorting)."""

    # 1. Spell the guess back in English. How close is it to what the user typed?
    written = SequenceMatcher(None, word, romanize(korean_word)).ratio()
    spoken = SequenceMatcher(None, word, clean_spelling(romanize_pronounced(korean_word))).ratio()
    closeness = max(written, spoken)

    # 2. Korean words rarely have a syllable starting with ㅇ in the middle,
    #    so "worabel" is 워라밸, not 워랍엘, and "daebak" is 대박, not 다에박.
    #    Lower the score a little for each one.
    for char in korean_word[1:]:
        first = (ord(char) - ord("가")) // 588
        if FIRST_LETTERS[first][0] == "ㅇ":
            closeness -= 0.1

    # 3. If two guesses tie, prefer fewer final letters: 워라벨, not 월아벨
    final_letters = 0

    for char in korean_word:
        if (ord(char) - ord("가")) % 28 != 0:
            final_letters += 1

    return (-closeness, final_letters)


def korean_guesses(text, limit=8):
    """Guess the Korean spelling of an English-letter word.

    Example: "worabel" -> 워라벨, 워라밸, ...
    The best guesses come first. They are only guesses,
    so the chatbot checks each one in the dictionary.
    """

    word = clean_spelling(text)

    # Very long words would create too many guesses
    if word == "" or len(word) > 15:
        return []

    guesses = []

    for syllables in split_syllables(word):

        # Turn each English syllable into every possible Korean syllable
        korean_words = [""]

        for first, vowel, last in syllables:
            new_words = []

            for korean_word in korean_words:
                for korean_first in FIRST_GUESSES[first]:
                    for korean_vowel in VOWEL_GUESSES[vowel]:
                        for korean_last in LAST_GUESSES[last]:
                            block = make_syllable(korean_first, korean_vowel, korean_last)
                            new_words.append(korean_word + block)

            korean_words = new_words

        for korean_word in korean_words:
            if korean_word not in guesses:
                guesses.append(korean_word)

    guesses.sort(key=lambda korean_word: guess_score(word, korean_word))

    return guesses[:limit]
