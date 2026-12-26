"""alg89 · Alien Dictionary  (hard · 35 min)

Pattern: build the graph from adjacent pairs, then topological sort (Kahn)   Similar: LeetCode 269
(LeetCode Premium; NeetCode hosts a free version.)
Why it matters: here the graph is not given: you must extract the ordering constraints
from data first, then topologically sort them. Recovering an order from pairwise evidence
is what package managers and build systems do with dependencies, and what you do when you
merge partial orders. The edge cases (prefixes, duplicates, letters with no constraints)
are where most attempts fail.

Problem
-------
An alien language writes with lowercase English letters, but in an unknown order. You get a list
`words` that is claimed to be sorted lexicographically under that order: words are compared
letter by letter, the first position where they differ decides, and if one word is a proper
prefix of the other, the shorter word comes first.

Implement `alien_order(words: list[str]) -> str`: return a string that contains every
distinct letter appearing anywhere in `words` exactly once, in an order under which `words`
is sorted. If several orders work, return any of them (the tests accept every valid
answer). If no order works, return "". That happens when the constraints contradict each
other (a cycle, e.g. a before b and b before a), or when a word appears BEFORE its own proper
prefix, e.g. ["abc", "ab"], which no ordering of the letters allows.

Examples
--------
    alien_order(["zx", "zy", "xy", "yz"])   ->  "zxy"            # z < x < y, the only answer
    alien_order(["ca", "cb", "ba"])         ->  "acb" or "cab"   # a < b and c < b
    alien_order(["ab", "ac"])               ->  any order with b before c, e.g. "abc" or "bca"
                                                # nothing is known about a
    alien_order(["x", "y", "x"])            ->  ""               # x < y and y < x
    alien_order(["abc", "ab"])              ->  ""               # a prefix must come first
    alien_order(["q"])                      ->  "q"

Constraints
-----------
1 <= len(words) <= 100; 1 <= len(word) <= 100; words contain lowercase letters only and may
repeat.

Aim for
-------
O(C + U) time, where C is the total number of characters and U <= 26 the number of
distinct letters (each adjacent pair of words adds at most one constraint). Say out loud
which pairs of words give constraints, and why only those.
"""

from __future__ import annotations

from collections import deque


def alien_order(words: list[str]) -> str:
    # TODO: your code here
    raise NotImplementedError
