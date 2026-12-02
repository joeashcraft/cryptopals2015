#!/usr/bin/env python3

"""(the puzzle input has) been base64'd after being encrypted with repeating-key XOR.

Decrypt it.

Here's how:

1. Let KEYSIZE be the guessed length of the key; try values from 2 to (say) 40.
2. Write a function to compute the edit distance/Hamming distance between two strings. The Hamming distance is just the number of differing bits. The distance between:
        `this is a test`
    and
        `wokka wokka!!!`
    is 37. Make sure your code agrees before you proceed.
3. For each KEYSIZE, take the first KEYSIZE worth of bytes, and the second KEYSIZE worth of bytes, and find the edit distance between them. Normalize this result by dividing by KEYSIZE.
4. The KEYSIZE with the smallest normalized edit distance is probably the key. You could proceed perhaps with the smallest 2-3 KEYSIZE values. Or take 4 KEYSIZE blocks instead of 2 and average the distances.
5. Now that you probably know the KEYSIZE: break the ciphertext into blocks of KEYSIZE length.
6. Now transpose the blocks: make a block that is the first byte of every block, and a block that is the second byte of every block, and so on.
7. Solve each block as if it was single-character XOR. You already have code to do this.
8. For each block, the single-byte XOR key that produces the best looking histogram is the repeating-key XOR key byte for that block. Put them together and you have the key.
"""

__author__ = "Joe Ashcraft"
__license__ = "MIT"

import logging
import base64
import utils
import analysis
from itertools import combinations

logger = logging.getLogger(__name__)


def guess_keysize(
    puzzle_input: bytes,
    key_size_max: int = 40,
    best_guesses: int = 3,
    normalize_count: int = 4,
) -> list[list[int, float]]:
    # 3. For each KEYSIZE, take the first KEYSIZE worth of bytes, and the second KEYSIZE worth of bytes, and find the edit distance between them.
    #   Normalize this result by dividing by KEYSIZE.
    # 4. The KEYSIZE with the smallest normalized edit distance is probably the key.
    #   You could proceed perhaps with the smallest 2-3 KEYSIZE values.
    #   Or take 4 KEYSIZE blocks instead of 2 and average the distances.
    logging.info(
        "set1_ch6:guess_keysize() called with: key_size_max: %s, best_guesses: %s",
        key_size_max,
        best_guesses,
    )

    guesses = []  # [[key_size, hamming_distance_normalized]]
    for key_size in range(2, key_size_max + 1):  # TODO hard-coded min keysize
        # for all combinations of the first <normalize_count> KEYSIZE chunks... compute hamming distance
        chunks = []
        for i in range(0, len(puzzle_input), key_size):
            chunks.append(puzzle_input[i : i + key_size])

        # average the hamming distances
        distances = []
        for combination in combinations(chunks[:normalize_count], 2):
            distances.append(analysis.hamming_distance(combination[0], combination[1]))
        average_distance = sum(distances) / len(distances)

        hamming_distance_normalized = average_distance / key_size
        logging.debug(
            "  try key_size: %s, hamming_distance_normalized: %s",
            key_size,
            hamming_distance_normalized,
        )

        guesses.append([key_size, hamming_distance_normalized])
        # logging.info("guess_keysize(): best key_size: %s (%.2f)", key_size[0], key_size[1])

    top_guesses = sorted(guesses, key=lambda x: x[1])[:best_guesses]
    logging.info("set1_ch6:guess_keysize() returns: %s", top_guesses)
    return top_guesses


def blocks_by_keysize(ciphertext: bytes, keysize: int) -> list[bytes]:
    # 5. Now that you probably know the KEYSIZE: break the ciphertext into blocks of KEYSIZE length.
    result = []
    for i in range(0, len(ciphertext), keysize):
        result.append(ciphertext[i : i + keysize])
    logging.debug("set1_ch6:blocks_by_keysize() returns: %s", result)
    return result


def transpose_blocks(blocks: list[bytes]) -> list[bytes]:
    # 6. Now transpose the blocks: make a block that is the first byte of every block, and a block that is the second byte of every block, and so on.
    result = []
    for i in range(0, len(blocks[0])):
        column = []
        for j in range(len(blocks)):
            try:
                column.append(blocks[j][i])
            except IndexError:
                column.append(0)
        # logging.debug("transpose_blocks() column: %s", column)
        result.append(bytes(column))
    logging.debug("set1_ch6:transpose_blocks() returns: %s", result)
    return result


# 7. Solve each block as if it was single-character XOR. You already have code to do this.
# 8. For each block, the single-byte XOR key that produces the best looking histogram is the repeating-key XOR key byte for that block. Put them together and you have the key.


def main(puzzle_input: bytes, key_size_max: int = 40):
    result = []

    # 3. For each KEYSIZE, take the first KEYSIZE worth of bytes, and the second KEYSIZE worth of bytes, and find the edit distance between them. Normalize this result by dividing by KEYSIZE.
    # 4. The KEYSIZE with the smallest normalized edit distance is probably the key. You could proceed perhaps with the smallest 2-3 KEYSIZE values. Or take 4 KEYSIZE blocks instead of 2 and average the distances.
    possible_keysizes = guess_keysize(
        puzzle_input, key_size_max=key_size_max, best_guesses=5
    )

    for keysize, hamming_distance_normalized in possible_keysizes:
        logging.debug("set1_ch6:main(): trying keysize: %s", keysize)
        # 5. Now that you probably know the KEYSIZE: break the ciphertext into blocks of KEYSIZE length.
        blocks = blocks_by_keysize(
            puzzle_input, keysize=keysize
        )  # [b'abc', b'def', b'ghi', b'jkl']

        # 6. Now transpose the blocks: make a block that is the first byte of every block, and a block that is the second byte of every block, and so on.
        blocks = transpose_blocks(blocks)  # [b'adgj', b'behk', b'cfil']

        block_key_list = []
        for block in blocks:
            # # ensure all blocks are equal length, fill with 0
            # if not len(block) == len(blocks[0]):
            #     logging.debug("  found uneven block length, padding with 0: %s", block)
            #     block = block.ljust(len(blocks[0]), '0')

            # block=bytes(block)
            # logging.debug("set1_ch6:main():  block: %s (%d)", block, len(block) / 2)

            # 7. Solve each block as if it was single-character XOR. You already have code to do this.
            scored = utils.single_byte_xor_solve(
                block
            )  # [('0', '', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 5), ('1', '', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 5), ('2', '', 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 5), ...]
            logging.debug("set1_ch6:main(): scored: %s", scored)

            # 8. For each block, the single-byte XOR key that produces the best looking histogram is the repeating-key XOR key byte for that block. Put them together and you have the key.
            block_key = max(scored, key=lambda x: x[1][2])[0]
            logging.debug("set1_ch6:main(): block_key: %s", block_key)
            block_key_list.append(block_key)
        result.append("".join(block_key_list))
    return result


if __name__ == "__main__":
    logging.basicConfig(level=logging.WARN)
    import sys

    if len(sys.argv) > 1:
        puzzle_input_filename = sys.argv[1]
    else:
        puzzle_input_filename = "set1_ch6-input.txt"

    with open(puzzle_input_filename, "r") as file:
        puzzle_input_b64 = "".join(file.read().splitlines())  # str

    puzzle_input = base64.b64decode(puzzle_input_b64)  # bytes

    keys = main(puzzle_input, key_size_max=40)
    logging.info("keys: %s", keys)
    for key in keys[0:1]:
        print("trying key %s" % key)

        # decrypt the puzzle_input using the key
        # logging.info("puzzle input: %s", puzzle_input)
        decrypted = utils.repeating_key_xor(puzzle_input, key.encode())
        print("decoded %s" % decrypted.decode())
