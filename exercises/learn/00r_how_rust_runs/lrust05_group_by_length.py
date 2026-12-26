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


def words_by_length(words: list[str]) -> dict[int, list[str]]:
    groups: dict[int, list[str]] = {}
    for w in words:
        # TODO: your code here
        raise NotImplementedError
    return groups
