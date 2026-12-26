"""alg78 · Implement a Trie  (medium · 25 min)

Pattern: prefix tree (nested maps + end-of-word flag)            Similar: LeetCode 208
Why it matters: the data structure behind autocomplete, longest-match tokenisers and
constrained decoding (masking a language model's next-token choices to stay inside a set of
allowed strings). It is also a clean small class to design live: nodes, invariants, methods.

Problem
-------
Implement a class `Trie` for a set of lowercase words:

  * Trie()                       an empty set.
  * insert(word) -> None         add `word` (inserting it again changes nothing).
  * search(word) -> bool         True if `word` was inserted (a prefix of an inserted word
                                 does not count).
  * starts_with(prefix) -> bool  True if some inserted word starts with `prefix`
                                 (a word counts as a prefix of itself).

Design the node representation yourself.

Examples
--------
    t = Trie()
    t.insert("jepa")
    t.search("jepa")        ->  True
    t.search("jep")         ->  False     only a prefix
    t.starts_with("jep")    ->  True
    t.insert("jet")
    t.starts_with("je")     ->  True
    t.search("je")          ->  False

Constraints
-----------
Words and prefixes are non-empty strings of lowercase letters, length <= 30; up to 3 * 10^4
calls in total.

Aim for
-------
Each operation O(L) for a word or prefix of length L, independent of how many words are
stored.
"""

from __future__ import annotations


class Trie:
    def __init__(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def insert(self, word: str) -> None:
        # TODO: your code here
        raise NotImplementedError

    def search(self, word: str) -> bool:
        # TODO: your code here
        raise NotImplementedError

    def starts_with(self, prefix: str) -> bool:
        # TODO: your code here
        raise NotImplementedError
