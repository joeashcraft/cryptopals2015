#!/usr/bin/env python3
"""[In this file](https://www.cryptopals.com/static/challenge-data/8.txt) are a
bunch of hex-encoded ciphertexts.

One of them has been encrypted with ECB.

Detect it.

Remember that the problem with ECB is that it is stateless and deterministic;
the same 16 byte plaintext block will always produce the same 16 byte
ciphertext.

"""

__author__ = "Joe Ashcraft"
__license__ = "MIT"

import logging
from analysis import has_repeat_chunks

logger = logging.getLogger(__name__)


def main(puzzle_input: list) -> list:
    """return index of likely AES ECB encrypted line."""
    likely = []
    for ii, line in enumerate(puzzle_input):
        if has_repeat_chunks(line, 16):
            likely.append(ii)
    return likely


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    import sys

    try:
        puzzle_input_filename = sys.argv[1]
    except IndexError:
        puzzle_input_filename = "set1_ch8_input.txt"

    with open(puzzle_input_filename, "r") as file:
        puzzle_input_hex = file.read().splitlines()  # list of hex-encoded str
    puzzle_input_bytes = [
        bytes.fromhex(line) for line in puzzle_input_hex
    ]  # list of bytes

    lines_with_patterns = main(puzzle_input_bytes)
    print("FOUND pattern in lines %s" % lines_with_patterns)
    for ii in lines_with_patterns:
        print("%d: %s" % (ii, puzzle_input_bytes[ii]))
