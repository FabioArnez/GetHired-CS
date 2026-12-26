"""lrust05 · Group Words by Length  (easy · 6 min)

Lesson: Containers and what they cost (learn/00r_how_rust_runs)
Kind: complete the missing lines.

Problem
-------
Return a dictionary that maps each word length to the list of the words of that length, in the order in which they
appear in `words`.

Examples
--------
    words_by_length(["to", "be", "or", "not"])   ->  {2: ["to", "be", "or"], 3: ["not"]}
    words_by_length([])                          ->  {}

Constraints
-----------
0 <= len(words) <= 10^5. The words consist of lower-case letters and may be empty.

Aim for
-------
O(total length of the words) time.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "`groups.entry(key)` finds the entry of a key, whether or not it exists.",
    "`.or_default()` creates an empty vector when the key is new, and lends you the vector. Then push a clone of the word.",
]
# <<< HIDE


def words_by_length(words: list[str]) -> dict[int, list[str]]:
    groups: dict[int, list[str]] = {}
    for w in words:
        # >>> SOLUTION
        groups.setdefault(len(w), []).append(w)
        # <<< SOLUTION
    return groups


# >>> HIDE
# Notes
# -----
# Complexity: O(n) dictionary operations. collections.defaultdict(list) does the same without setdefault.
# <<< HIDE
