#!/usr/bin/env python3
# AES in ECB mode
#
# The Base64-encoded content in this file has been encrypted via AES-128 in
# ECB mode under the key
#
# "YELLOW SUBMARINE".

# (case-sensitive, without the quotes; exactly 16 characters;
# I like "YELLOW SUBMARINE" because it's exactly 16 bytes long, and now you do
# too).
#
# Decrypt it. You know the key, after all.
#
# Easiest way: use OpenSSL::Cipher and give it AES-128-ECB as the cipher.

__author__ = "Joe Ashcraft"
__license__ = "MIT"

import base64
import logging
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

logger = logging.getLogger(__name__)


def main(puzzle_input: bytes, key: bytes) -> bytes:
    """return plaintext from given puzzle input."""

    dc = Cipher(algorithms.AES128(key), modes.ECB()).decryptor()
    return dc.update(puzzle_input) + dc.finalize()


if __name__ == "__main__":
    logging.basicConfig(level=logging.DEBUG)
    import sys

    if len(sys.argv) > 1:
        puzzle_input_filename = sys.argv[1]
    else:
        puzzle_input_filename = "set1_ch7_input.txt"

    with open(puzzle_input_filename, "r") as file:
        puzzle_input_b64 = "".join(file.read().splitlines())  # str
    puzzle_input_bytes = base64.b64decode(puzzle_input_b64)  # bytes
    example_key = "YELLOW SUBMARINE".encode()  # bytes

    print(main(puzzle_input_bytes, example_key).decode())
