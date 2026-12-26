"""lcpp05 · Group Words by Length  (easy · 6 min)

Lesson: Containers and what they cost (learn/00c_how_cpp_runs)
Kind: complete the missing lines.

Problem
-------
Return a dictionary that maps each word length to the list of the words of that length, in the order in which they
appear in `words`.

Examples
--------
    group_by_length(["to", "be", "or", "not"])   ->  {2: ["to", "be", "or"], 3: ["not"]}
    group_by_length([])                          ->  {}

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
    "`groups[n]` creates an empty vector when the key n is missing, and returns a reference to it.",
    "So the line is `groups[w.size()].push_back(w);`, without any check.",
]
# <<< HIDE


def group_by_length(words: list[str]) -> dict[int, list[str]]:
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
