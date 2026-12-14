# K-Slang Hybrid Chatbot

A small undergraduate computational-linguistics project that explains Korean slang in **Korean and English**.

You can type a word in Korean (`킹받네`) or its pronunciation in English letters (`kingbatne`, `kingbanne`).

The chatbot uses:

1. A local CSV slang dictionary (`data/slang_dictionary.csv`), checked first.
2. The **Urimalsaem (우리말샘)** Open API of the National Institute of Korean Language, for words that are not in the CSV.
3. The **DeepL** API, to translate the Korean meanings into English.

## Files

| File | What it does |
| --- | --- |
| `main.py` | Chatbot in the terminal |
| `app.py` | Chatbot as a web page (Streamlit). Gives the same answers as `main.py` |
| `chatbot.py` | The main logic: CSV first, then the Urimalsaem API |
| `dictionary.py` | Loads the CSV and finds words typed in Korean or English letters |
| `romanize.py` | Korean to English letters, and English letters back to Korean guesses |
| `onterm_api.py` | Searches the Urimalsaem API (old file name, it no longer uses OnTerm) |
| `translator.py` | Translates Korean to English with DeepL |
| `evaluate.py` | Measures how often the chatbot finds the right word |
| `test_dictionary.py` | Offline tests for the dictionary and romanization code |
| `data/test_set.csv` | 40 test words, each typed 3 ways |

## 1. Set up in PyCharm

1. Open this folder as a PyCharm project.
2. Create a virtual environment when PyCharm asks.
3. Open PyCharm's Terminal and install dependencies:

   ```bash
   pip install -r requirements.txt
   ```

4. Create a file called `.env` in this folder (copy `.env.example`) and put your API keys in it:

   ```text
   OPENDICT_API_KEY=your_urimalsaem_key_here
   DEEPL_API_KEY=your_deepl_key_here
   ```

   - Urimalsaem key: https://opendict.korean.go.kr (Open API menu)
   - DeepL key: https://www.deepl.com/pro-api (the free plan is enough)

5. Save `.env`. Do not upload it or share it.

Without the Urimalsaem key, only words in the CSV can be found. Without the DeepL key, the English line says "DeepL API key not found."

## 2. Run the chatbot

In the terminal:

```bash
python main.py
```

Or as a web page:

```bash
streamlit run app.py
```

Streamlit will open the chatbot in your browser.

## 3. Add your own slang entries

Edit `data/slang_dictionary.csv`. Keep the header columns:

- `slang`: slang expression in Korean
- `romanization`: extra English spellings users might type, separated by `|` (e.g. `kingbadne|kingbanne`). The letter-by-letter spelling and the official pronounced spelling are made automatically, so you only need to add informal ones.
- `standard`: standard-language replacement
- `meaning`: short explanation in Korean (translated to English by DeepL)
- `category`: expression category
- `source`: source name / attribution
- `source_url`: source URL

The five initial entries are starter examples only. Verify their definitions and replace the placeholder source information with traceable sources before using them as research data in the final report.

## 4. Test the code

```bash
python -m unittest test_dictionary.py
```

These tests run offline and do not call either API.

## 5. Evaluate the chatbot

```bash
python evaluate.py
```

This runs offline (no API keys needed). Each of the 40 words in `data/test_set.csv` is typed 3 ways: in Korean, in official romanization, and in an informal spelling. It prints the Top-1 and Top-6 accuracy for each input type and saves every result to `data/evaluation_results.csv`.

It only checks whether the chatbot searches for the right Korean word. It does not check whether the dictionary's answer or the English translation is correct; those need to be checked by hand.

## 6. Project logic

```text
User word (Korean or English letters)
    |
    v
Local CSV slang dictionary (exact match, or close match for typos)
    | found
    +------------------> Show slang meaning + Urimalsaem definition (if any)
    |
    | not found
    v
Typed in English letters? -> guess up to 6 Korean spellings (worabel -> 워라밸)
    |
    v
Urimalsaem dictionary API
    | found
    +------------------> Show the definition in Korean and English
    |
    | not found / API problem
    v
Show "not found" or the error message
```

## Security

An API key pasted into a chat or public repository should be considered exposed. Revoke or regenerate it in the provider's account, then put the replacement only in `.env`. The `.gitignore` file excludes `.env` from Git.
