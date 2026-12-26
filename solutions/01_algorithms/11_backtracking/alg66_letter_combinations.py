"""alg66 · Letter Combinations of a Phone Number  (medium · 20 min)

Pattern: backtracking over a Cartesian product                   Similar: LeetCode 17
Why it matters: the gentlest backtracking problem: the choices at each level are fixed and
there is nothing to prune, so you can focus on the template itself. It is also the shape
of exhaustive decoding: every position has a menu of options and you enumerate all paths.

Problem
-------
On an old phone keypad each digit 2-9 stands for a few letters (the `KEYPAD` dict below,
given). For a string `digits` made of the characters '2'..'9', return every string you can
get by replacing each digit with one of its letters, as a list of strings in any order.
If `digits` is empty, return an empty list (not [""]).

Examples
--------
    letter_combinations("46")  ->  ["gm", "gn", "go", "hm", "hn", "ho", "im", "in", "io"]  (any order)
    letter_combinations("7")   ->  ["p", "q", "r", "s"]
    letter_combinations("")    ->  []

Constraints
-----------
0 <= len(digits) <= 8, each character is one of '2'..'9'.

Aim for
-------
Recursive backtracking{{ without itertools :: }} (the tests use itertools.product as the
reference). O(4^n * n) time: at most 4 letters per digit, n characters per string.
"""

from __future__ import annotations

KEYPAD = {
    "2": "abc",
    "3": "def",
    "4": "ghi",
    "5": "jkl",
    "6": "mno",
    "7": "pqrs",
    "8": "tuv",
    "9": "wxyz",
}

# >>> HIDE
HINTS = [
    "The recursion tree has one level per digit; at level k you choose one letter of KEYPAD[digits[k]].",
    "Keep the letters chosen so far in {{a list `path`; when len(path) == len(digits), record "
    "''.join(path) :: a string `path`; when it is as long as digits, record a copy of it}}.",
    "Handle the empty input first (return []), otherwise the recursion records one empty string.",
]
# <<< HIDE


def letter_combinations(digits: str) -> list[str]:
    # >>> SOLUTION
    if not digits:
        return []  # by convention: no digits, no combinations (not [""])
    out: list[str] = []
    path: list[str] = []

    def backtrack(k: int) -> None:
        if k == len(digits):
            out.append("".join(path))  # join once per leaf, not a new string per level
            return
        for letter in KEYPAD[digits[k]]:
            path.append(letter)  # choose
            backtrack(k + 1)  # explore
            path.pop()  # un-choose

    backtrack(0)
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: at most 4^n strings of length n -> O(n * 4^n) time and output. O(n) extra.
#   For "23456789" that is 3^6 * 4^2 = 11664 strings: fine. Output size is the bottleneck.
#
# Iterative version (breadth-first, one level at a time), worth knowing:
#     combos = [""]
#     for d in digits:
#         combos = [prefix + ch for prefix in combos for ch in KEYPAD[d]]
#   (Still needs the empty-input special case.) Or: ["".join(p) for p in
#   itertools.product(*(KEYPAD[d] for d in digits))] -- say you know it, then write it by hand.
#
# Common bugs:
#   * Returning [""] for "" (the recursion records the empty path once).
#   * Building strings with `path + letter` in every call: fine here, but it allocates a new
#     string per node; the list-and-join version copies only at the leaves.
#
# Follow-ups interviewers ask:
#   * Only return real words (T9 predictive text)?  Walk a trie of dictionary words (alg78)
#     in step with the recursion and prune any prefix that is not in the trie.
#   * Too many combinations to enumerate?  Rank them and keep the best k per level: that is
#     beam search, the same idea used to decode sequences from language models.
# Related: alg62 (subsets), alg63 (permutations), alg78 (trie).
# <<< HIDE
