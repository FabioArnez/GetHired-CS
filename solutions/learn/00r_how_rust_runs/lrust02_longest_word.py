"""lrust02 · Longest Word  (easy · 10 min)

Lesson: Ownership and borrowing (learn/00r_how_rust_runs)
Kind: write it yourself.

Problem
-------
Return the longest of the `words`. If several have the same greatest length, return the first of them. If there are no
words, return the empty string.

Examples
--------
    longest_word(["to", "learn", "is", "great"])   ->  "learn"
    longest_word([])                               ->  ""

Constraints
-----------
0 <= len(words) <= 10^5. The words consist of lower-case letters.

Aim for
-------
O(n) comparisons. Copy at most one word.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    'Walk through the words and remember the best one so far. Remember it as a reference: `let mut best: &str = "";`',
    "Replace it only when the new word is longer, not when it is equally long.",
    "At the end the caller wants a String of its own: `best.to_string()`.",
]
# <<< HIDE


def longest_word(words: list[str]) -> str:
    # >>> SOLUTION
    best = ""
    for w in words:
        if len(w) > len(best):
            best = w
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time. max(words, key=len, default="") returns the first longest word too.
# <<< HIDE
