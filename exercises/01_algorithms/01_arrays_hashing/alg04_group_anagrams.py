"""alg04 · Group Anagrams  (medium · 20 min)

Pattern: hash map keyed by a canonical form          Similar: LeetCode 49
Why it matters: "map each item to a canonical key, then bucket by key" is one of the most
reusable ideas in coding rounds (and in dedup pipelines for training data). The discussion
point is the choice of key and its cost: sorted string vs letter-count tuple.

Problem
-------
Given a list of lowercase words, partition them into groups of mutual anagrams (same letters
with the same counts). Every word goes into exactly one group; duplicate words are kept and
land in the same group. Return a list of groups (each a list of words). The order of the
groups and the order inside each group do not matter.

Examples
--------
    group_anagrams(["stop", "pots", "tops", "cat", "act", "dog"])
        ->  [["stop", "pots", "tops"], ["cat", "act"], ["dog"]]      (any order)
    group_anagrams([""])          ->  [[""]]
    group_anagrams(["a", "a"])    ->  [["a", "a"]]
    group_anagrams([])            ->  []

Constraints
-----------
0 <= len(words) <= 10^4, 0 <= len(word) <= 100, letters 'a'..'z' only.

Aim for
-------
O(n * L log L) with sorted-word keys, or O(n * L) with 26-count keys (L = max word length).
"""

from __future__ import annotations


def group_anagrams(words: list[str]) -> list[list[str]]:
    # TODO: your code here
    raise NotImplementedError
