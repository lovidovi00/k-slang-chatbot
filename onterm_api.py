"""Search the Urimalsaem (우리말샘) dictionary API.

Urimalsaem is the open Korean dictionary of the National Institute of
Korean Language: https://opendict.korean.go.kr
The API key is read from the .env file (OPENDICT_API_KEY).

Note: the file is still called onterm_api.py because an older version
used the OnTerm API. It now uses Urimalsaem only.
"""

import os
import requests
import xml.etree.ElementTree as ET

from pathlib import Path
from dotenv import load_dotenv

# Load API key from .env
BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

API_KEY = os.getenv("OPENDICT_API_KEY")

API_URL = "https://opendict.korean.go.kr/api/search"

def get_text(element, tag):
    """Find text inside an XML element.

    The tag name may have a prefix like {namespace}word,
    so we only compare the last part, without upper/lower case.
    """
    if element is None:
        return ""

    for child in element.iter():
        if child.tag.split("}")[-1].lower() == tag.lower():
            return (child.text or "").strip()

    return ""


def search_term(word):
    """Search one word in Urimalsaem.

    Returns a dictionary:
        {"success": True,  "results": [{"word", "sense_no", "definition", "categories"}, ...]}
        {"success": False, "message": "what went wrong"}
    """

    if not API_KEY:
        return {
            "success": False,
            "message": "Urimalsaem API key is missing. Check your .env file."
        }

    # Search settings: XML answer, results 1 to 100
    params = {
        "key": API_KEY,
        "q": word,
        "req_type": "xml",
        "start": 1,
        "num": 100
    }

    try:
        response = requests.get(
            API_URL,
            params=params,
            timeout=20
        )

        # Stop here if the website returned an error (like 404 or 500)
        response.raise_for_status()

        # Read the XML text into a tree we can search
        root = ET.fromstring(response.content)

        # Check API error
        error = root.find(".//error")

        if error is not None:
            code = get_text(error, "error_code")
            message = get_text(error, "message")

            return {
                "success": False,
                "message": f"API Error {code}: {message}"
            }

        results = []

        # Read dictionary entries
        for item in root.iter():
            if item.tag.split("}")[-1] != "item":
                continue

            # wordInfo has the word, senseInfo has its meaning
            word_info = None
            sense_info = None

            for child in item:
                tag = child.tag.split("}")[-1]

                if tag == "wordInfo":
                    word_info = child

                elif tag == "senseInfo":
                    sense_info = child

            # Some responses may use a different XML structure
            if word_info is None:
                word_info = item

            if sense_info is None:
                sense_info = item

            entry_word = get_text(word_info, "word")

            definition = get_text(sense_info, "definition")
            sense_no = get_text(sense_info, "sense_no")

            # Find specialist category information
            categories = []

            category_tags = {
                "cat",
                "cat_name",
                "cat_nm",
                "category",
                "category_name"
            }

            for element in sense_info.iter():
                tag = element.tag.split("}")[-1].lower()

                if tag in category_tags:
                    value = (element.text or "").strip()

                    if value:
                        categories.append(value)

            # Keep only entries that have both a word and a definition
            if entry_word and definition:
                results.append({
                    "word": entry_word,
                    "sense_no": sense_no,
                    "definition": definition,
                    "categories": categories
                })

        if not results:
            return {
                "success": False,
                "message": "No dictionary definitions found."
            }

        return {
            "success": True,
            "results": results
        }

    # No internet, timeout, wrong address, etc.
    except requests.exceptions.RequestException as error:
        return {
            "success": False,
            "message": f"Connection error: {error}"
        }

    # The answer was not valid XML
    except ET.ParseError:
        return {
            "success": False,
            "message": "Could not read the XML response."
        }

    except Exception as error:
        return {
            "success": False,
            "message": f"Unexpected error: {error}"
        }
