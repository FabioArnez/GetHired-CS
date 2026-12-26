"""lgreedy02 · Pieces Without Shared Letters  (easy · 15 min)

Lesson: Greedy: one pass, one number carried along (learn/15_greedy_matrices_bits)
Kind: write it yourself.

Problem
-------
Cut the string `s` into as many pieces as possible so that no character appears in two different pieces. A
piece is a run of neighbouring characters, the pieces follow each other without gaps, and together they make
up the whole string. Return the lengths of the pieces, from left to right.

An empty string has no pieces: return `[]`.

Examples
--------
    piece_lengths("abacdd")       ->  [3, 1, 2]      "aba" | "c" | "dd"
    piece_lengths("abbacddce")    ->  [4, 4, 1]      "abba" | "cddc" | "e"
    piece_lengths("abcab")        ->  [5]            a and b tie everything together
    piece_lengths("xyz")          ->  [1, 1, 1]
    piece_lengths("Aa")           ->  [1, 1]         upper and lower case are different characters
    piece_lengths("")             ->  []

Constraints
-----------
0 <= len(s) <= 10^5. `s` may hold any characters; upper and lower case are different characters.

Aim for
-------
O(n) time: one pass to prepare, one pass to cut. O(k) extra space for a string with k different characters,
besides the output.

Similar: LeetCode 763
"""

from __future__ import annotations


def piece_lengths(s: str) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
