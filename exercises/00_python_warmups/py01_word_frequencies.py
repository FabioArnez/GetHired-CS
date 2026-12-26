"""py01 · Word Frequencies  (easy · 10 min)

Skills: collections.Counter, re.findall, sorting with a tie-break key      Similar: LeetCode 692
Why it matters: counting is step one of a huge share of interview problems (anagrams, top-k,
vocabularies, histograms of predictions). Knowing Counter and how to sort (word, count) pairs
with a deterministic tie-break saves minutes and avoids a classic silent bug.

Problem
-------
Write three functions. The input text is ASCII.

  * tokenize(text: str) -> list[str]
      Lower-case the text and return its words, left to right. A word is a maximal run of
      letters and digits ([a-z0-9] after lower-casing); every other character separates words.
  * word_counts(text: str) -> dict[str, int]
      How many times each word of tokenize(text) occurs. A Counter is a dict, so returning
      one is fine.
  * top_k_words(text: str, k: int) -> list[tuple[str, int]]
      The k most frequent words as (word, count) tuples, ordered by count descending and, for
      equal counts, alphabetically ascending. Fewer than k distinct words: return all of them.

Examples
--------
    tokenize("The cat, the HAT!")          ->  ['the', 'cat', 'the', 'hat']
    tokenize("R2-D2 can't")                ->  ['r2', 'd2', 'can', 't']
    word_counts("the cat the hat")         ->  {'the': 2, 'cat': 1, 'hat': 1}
    top_k_words("b a c a b a", 2)          ->  [('a', 3), ('b', 2)]
    top_k_words("pear fig apple fig", 3)   ->  [('fig', 2), ('apple', 1), ('pear', 1)]

Constraints
-----------
0 <= len(text) <= 10^6, k >= 0.

Aim for
-------
O(n) to count, O(m log m) to sort the m distinct words. Before you rely on
Counter.most_common(k), check how it orders words with equal counts.
"""

from __future__ import annotations

import re
from collections import Counter


def tokenize(text: str) -> list[str]:
    # TODO: your code here
    raise NotImplementedError


def word_counts(text: str) -> dict[str, int]:
    # TODO: your code here
    raise NotImplementedError


def top_k_words(text: str, k: int) -> list[tuple[str, int]]:
    # TODO: your code here
    raise NotImplementedError
