#!env python3
import unittest
import logging
from string import ascii_uppercase

from analysis import (
    ETAOIN,
    letter_counter,
    frequency_order,
    freq_scoring,
    hamming_distance,
)

class TestLetterCounter(unittest.TestCase):
    def setUp(self):
        self.perfect_message = (
            "EEEEEEEEEEEEEEEEEEEEEEEEEETTTTTTTTTTTTTTTTTTTTTTTTT"
            "AAAAAAAAAAAAAAAAAAAAAAAAOOOOOOOOOOOOOOOOOOOOOOO"
            "IIIIIIIIIIIIIIIIIIIIIINNNNNNNNNNNNNNNNNNNNNSSSSSSSSSSSSSSSSSSSS"
            "HHHHHHHHHHHHHHHHHHHRRRRRRRRRRRRRRRRRRDDDDDDDDDDDDDDDDD"
            "LLLLLLLLLLLLLLLLCCCCCCCCCCCCCCCUUUUUUUUUUUUUUMMMMMMMMMMMMM"
            "WWWWWWWWWWWWFFFFFFFFFFFGGGGGGGGGGYYYYYYYYYPPPPPPPPBBBBBBBVVVVVV"
            "KKKKKJJJJXXXQQZ"
        )
        self.letter_count_ETAOIN = {
            "E": 26,
            "T": 25,
            "A": 24,
            "O": 23,
            "I": 22,
            "N": 21,
            "S": 20,
            "H": 19,
            "R": 18,
            "D": 17,
            "L": 16,
            "C": 15,
            "U": 14,
            "M": 13,
            "W": 12,
            "F": 11,
            "G": 10,
            "Y": 9,
            "P": 8,
            "B": 7,
            "V": 6,
            "K": 5,
            "J": 4,
            "X": 3,
            "Q": 2,
            "Z": 1,
        }

    def test_perfect_message(self):
        self.assertEqual(
            letter_counter(self.perfect_message),
            self.letter_count_ETAOIN,
        )

    def test_case_insensitive(self):
        self.assertEqual(
            letter_counter("AaBb"),
            letter_counter("AABB"),
        )

    def test_ignores_non_letters(self):
        counts = letter_counter("A! B? C.")
        self.assertEqual(counts["A"], 1)
        self.assertEqual(counts["B"], 1)
        self.assertEqual(counts["C"], 1)
        self.assertEqual(counts["D"], 0)

    def test_no_letters_returns_false(self):
        self.assertEqual(letter_counter("123!@#"), False)

    def test_message_bytes(self):
        self.assertEqual(
            letter_counter(b"Hello, World!"), letter_counter("Hello, World!")
        )


class TestFrequencyOrder(unittest.TestCase):
    def setUp(self):
        # fmt: off
        self.letter_count_ETAOIN = {
            "E": 26, "T": 25, "A": 24, "O": 23, "I": 22, "N": 21,
            "S": 20, "H": 19, "R": 18, "D": 17, "L": 16, "C": 15,
            "U": 14, "M": 13, "W": 12, "F": 11, "G": 10, "Y": 9,
            "P": 8, "B": 7, "V": 6, "K": 5, "J": 4, "X": 3,
            "Q": 2, "Z": 1,
        }
        # fmt: off
        self.letter_count_random_in = {
            "O": 26, "D": 25, "E": 24, "B": 23, "U": 22, "I": 21,
            "R": 20, "J": 19, "A": 18, "G": 17, "X": 16, "F": 15,
            "Y": 14, "T": 13, "K": 12, "M": 11, "Q": 10, "L": 9,
            "H": 8, "V": 7, "P": 6, "Z": 5, "N": 4, "W": 3,
            "S": 2, "C": 1,
        }
        # fmt: off
        self.letter_count_zero = {
            "A": 0, "B": 0, "C": 0, "D": 0, "E": 0, "F": 0,
            "G": 0, "H": 0, "I": 0, "J": 0, "K": 0, "L": 0,
            "M": 0, "N": 0, "O": 0, "P": 0, "Q": 0, "R": 0,
            "S": 0, "T": 0, "U": 0, "V": 0, "W": 0, "X": 0,
            "Y": 0, "Z": 0,
        }

        self.letter_count_random_expected = "ODEBUIRJAGXFYTKMQLHVPZNWSC"

    def test_etaoin_order(self):
        self.assertEqual(frequency_order(self.letter_count_ETAOIN), ETAOIN)

    def test_random_order(self):
        self.assertEqual(
            frequency_order(self.letter_count_random_in),
            self.letter_count_random_expected,
        )


class TestFreqScoring(unittest.TestCase):
    def setUp(self):
        self.letter_count_random_expected = "ODEBUIRJAGXFYTKMQLHVPZNWSC"

    def test_perfect_etaoin(self):
        self.assertEqual(freq_scoring(ETAOIN), 100)

    def test_random_order(self):
        self.assertEqual(freq_scoring(self.letter_count_random_expected), 3)

    def test_garbage(self):
        self.assertEqual(freq_scoring("\x101)~*6?*~*6;~.?,*'~7-~4+3.709T"), -1)

    def test_ascii_uppercase(self):
        # ABCDEF ∩ ETAOIN = A,E (2); UVWXYZ ∩ VKJXQZ = V,X,Z (3)
        self.assertEqual(freq_scoring(ascii_uppercase), 5)


class TestHamm(unittest.TestCase):
    """Bit-level Hamming distance — must not confuse unequal bytes with unequal bits."""

    def test_cryptopals_example(self):
        self.assertEqual(hamming_distance(b"this is a test", b"wokka wokka!!!"), 37)

    def test_identical_is_zero(self):
        self.assertEqual(hamming_distance(b"identical", b"identical"), 0)
        self.assertEqual(hamming_distance(b"\x00\xff", b"\x00\xff"), 0)

    def test_all_bits_differ_in_one_byte(self):
        # Byte inequality would wrongly report 1; bit distance is 8.
        self.assertEqual(hamming_distance(b"\x00", b"\xff"), 8)

    def test_all_bits_differ_across_multiple_bytes(self):
        # Byte inequality would wrongly report 2; bit distance is 16.
        self.assertEqual(hamming_distance(b"\x00\x00", b"\xff\xff"), 16)

    def test_single_bit_difference(self):
        # 0x41 = 01000001, 0x43 = 01000011 — necessary but not sufficient alone.
        self.assertEqual(hamming_distance(b"A", b"C"), 1)

    def test_known_popcount_pattern(self):
        # 0x0f ^ 0xf0 = 0xff → 8 bits; 0xaa ^ 0x00 = 0xaa → 4 bits
        self.assertEqual(hamming_distance(b"\x0f\xaa", b"\xf0\x00"), 8 + 4)


if __name__ == "__main__":  # pragma: no cover
    logging.basicConfig(level=logging.DEBUG)
    unittest.main(argv=["first-arg-is-ignored"], exit=False)
