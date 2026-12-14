"""Offline tests for the slang dictionary and romanized lookup (no API calls)."""

import unittest

from dictionary import load_dictionary, lookup
from romanize import clean_spelling, korean_guesses, romanize, romanize_pronounced


class RomanizeTests(unittest.TestCase):
    def test_letter_by_letter(self):
        self.assertEqual(romanize("킹받네"), "kingbatne")
        self.assertEqual(romanize("갑분싸"), "gapbunssa")
        self.assertEqual(romanize("별다줄"), "byeoldajul")

    def test_pronounced_official(self):
        self.assertEqual(romanize_pronounced("킹받네"), "kingbanne")
        self.assertEqual(romanize_pronounced("신라"), "silla")
        self.assertEqual(romanize_pronounced("독립"), "dongnip")
        self.assertEqual(romanize_pronounced("ㄹㅇ"), "")  # unsupported, no crash

    def test_normalize(self):
        self.assertEqual(clean_spelling("King-Batne!"), "kingbatne")


class KoreanGuessTests(unittest.TestCase):
    def test_guesses_include_real_word(self):
        self.assertIn("워라밸", korean_guesses("worabel", 6))
        self.assertEqual(korean_guesses("daebak")[0], "대박")
        self.assertEqual(korean_guesses("saranghae")[0], "사랑해")
        self.assertEqual(korean_guesses("annyeong")[0], "안녕")

    def test_not_korean(self):
        self.assertEqual(korean_guesses("xyz"), [])


class LookupTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d = load_dictionary()

    def test_korean_exact(self):
        self.assertEqual(lookup("킹받네", self.d), [("킹받네", 1.0)])

    def test_romanized_exact(self):
        self.assertEqual(lookup("kingbatne", self.d)[0], ("킹받네", 1.0))
        self.assertEqual(lookup("King Banne", self.d)[0], ("킹받네", 1.0))

    def test_romanized_fuzzy(self):
        slang, score = lookup("kingbadneh", self.d)[0]
        self.assertEqual(slang, "킹받네")
        self.assertLess(score, 1.0)
        self.assertEqual(lookup("gabbunsa", self.d)[0][0], "갑분싸")
        self.assertEqual(lookup("byeoldajool", self.d)[0][0], "별다줄")

    def test_no_match(self):
        self.assertEqual(lookup("annyeonghaseyo", self.d), [])


if __name__ == "__main__":
    unittest.main()
