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

# >>> HIDE
HINTS = [
    "What does a letter force? Every other occurrence of it must be in the same piece. So a piece that holds "
    "a letter must extend at least to the LAST position of that letter.",
    "Prepare a dict from each character to the last index where it occurs: one pass, later occurrences "
    "overwrite earlier ones.",
    "Then the pass of the lesson: `reach = max(reach, last[ch])`, and when `i == reach` the piece ends at i.",
    "For the lengths, also carry where the current piece began: append `i - start + 1`, then set "
    "`start = i + 1`.",
]
# <<< HIDE


def piece_lengths(s: str) -> list[int]:
    # >>> SOLUTION
    last: dict[str, int] = {}
    for i, ch in enumerate(s):
        last[ch] = i  # later occurrences overwrite earlier ones: the dict ends with the last position

    lengths: list[int] = []
    start = 0  # where the current piece began
    reach = 0  # the current piece must go at least this far
    for i, ch in enumerate(s):
        reach = max(reach, last[ch])  # push the reach
        if i == reach:  # nothing in the piece occurs further right: cut here
            lengths.append(i - start + 1)
            start = i + 1
    return lengths
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (two passes), O(k) extra space for k different characters, besides the output.
# The twist was that nobody hands you the reach. In the lesson's example every chapter came with the last
#   chapter it points to. Here you have to see that a letter "points to" its own last occurrence, and that
#   one pass in advance collects those positions.
# Why cutting at the first chance gives the most pieces: a cut behind position i is allowed exactly when no
#   character up to i occurs again later, and that does not depend on the earlier cuts. So every allowed cut
#   can be made, and the pass makes them all.
# Common slip: looking up `s.rindex(ch)` inside the loop. It is correct, and each call scans the string from
#   the right, so the whole function can become O(n^2).
# Common slip: resetting `reach` to 0 after a cut. It does no harm (the next character pushes it to at least
#   its own index), but it shows that you are not sure what the number means: it never needs a reset.
# Follow-up: "return the pieces themselves": `s[start:i + 1]` in place of the length.
# <<< HIDE
