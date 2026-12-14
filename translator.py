"""Translate Korean text to English with the DeepL API.

The API key is read from the .env file (DEEPL_API_KEY).
If there is no key, the chatbot still works but shows
"DeepL API key not found." instead of the English text.

Run it alone to test your key:  python translator.py
"""

import os
from pathlib import Path

import deepl
from dotenv import load_dotenv


# Load API key
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DEEPL_API_KEY = os.getenv("DEEPL_API_KEY")


# Create DeepL translator (None if there is no key)
translator = (
    deepl.DeepLClient(DEEPL_API_KEY)
    if DEEPL_API_KEY
    else None
)


def translate_to_english(korean_text):
    """Translate Korean text to American English and return the English text."""

    if not translator:
        return "DeepL API key not found."

    try:
        result = translator.translate_text(
            korean_text,
            source_lang="KO",
            target_lang="EN-US"
        )

        return result.text

    # Wrong key, no internet, used up the free limit, etc.
    except Exception as e:
        print("Translation error:", e)
        return "Translation unavailable."


# Test: only runs with "python translator.py", not when imported
if __name__ == "__main__":
    test_text = "자기가 좋아하는 분야에 집중하여 그 분야의 전문가가 된 사람."

    print("Korean:", test_text)
    print("English:", translate_to_english(test_text))
