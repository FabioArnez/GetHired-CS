"""alg74 · Edit Distance  (medium · 30 min)

Pattern: 2-D DP over two prefixes with three operations          Similar: LeetCode 72
Why it matters: Levenshtein distance is how speech and text systems are scored: word error
rate (WER) and character error rate (CER) are edit distances divided by the reference
length. Knowing the recurrence, its base cases and how to recover the alignment is useful
well beyond the interview.

Problem
-------
Return the minimum number of single-element edits that turn sequence `a` into sequence `b`.
The allowed edits are: insert one element, delete one element, substitute one element for
another; each costs 1. `a` and `b` are usually strings, but your function must also work
for lists of words (only index them, take len() and compare elements with ==), which is
exactly how WER is computed.

Examples
--------
    edit_distance("kitten", "sitting")  ->  3      k->s, e->i, insert g
    edit_distance("world", "word")      ->  1      delete l
    edit_distance("", "abc")            ->  3      three inserts
    edit_distance(["the", "cat", "sat"], ["the", "cat", "sat", "down"])  ->  1

Constraints
-----------
0 <= len(a), len(b) <= 500.

Aim for
-------
O(len(a) * len(b)) time. A full table is fine; know the two-row O(min(n, m)) version.
"""

from __future__ import annotations

from collections.abc import Sequence


def edit_distance(a: Sequence, b: Sequence) -> int:
    # TODO: your code here
    raise NotImplementedError
