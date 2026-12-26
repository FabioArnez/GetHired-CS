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

# >>> HIDE
HINTS = [
    "tokenize: re.findall(pattern, text.lower()) returns every match of the pattern, in order.",
    "word_counts is one line with collections.Counter.",
    "most_common() keeps equal counts in first-seen order, not alphabetical. Sort the items yourself "
    "with key=lambda kv: (-kv[1], kv[0]) and slice the first k.",
]
# <<< HIDE


def tokenize(text: str) -> list[str]:
    # >>> SOLUTION
    # findall returns all non-overlapping matches, left to right; "+" makes each run maximal.
    return re.findall(r"[a-z0-9]+", text.lower())
    # <<< SOLUTION


def word_counts(text: str) -> dict[str, int]:
    # >>> SOLUTION
    return Counter(tokenize(text))
    # <<< SOLUTION


def top_k_words(text: str, k: int) -> list[tuple[str, int]]:
    # >>> SOLUTION
    counts = word_counts(text)
    # Negate the count to get "descending" while the word stays "ascending" in ONE sort.
    ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
    return ranked[:k]  # slicing past the end is safe: fewer than k words -> all of them
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: tokenize and word_counts are O(n) in the text length. Sorting the m distinct
#   words is O(m log m); heapq.nsmallest(k, counts.items(), key=lambda kv: (-kv[1], kv[0]))
#   is O(m log k), better when k << m.
# The trap: Counter.most_common(k) orders equal counts by first insertion (dicts keep
#   insertion order), so "b a" gives [('b', 1), ('a', 1)]. It is correct only when the problem
#   says "any order among ties". Always ask the interviewer how ties are broken.
# Tuple keys: Python compares tuples element by element, so (-count, word) sorts by count
#   descending, then word ascending. Negation works for numbers only; for "string descending"
#   see py08 (two stable sorts, or reverse=True with the other key negated).
# Counter tricks worth knowing: c.update(iterable), c1 + c2, c1 - c2 (drops non-positive),
#   c[missing] == 0 (no KeyError), c.total() (3.10+).
# Follow-ups:
#   * Text too big for memory? Stream it line by line and update the Counter; memory is
#     O(vocabulary). Still too big: hash words into shards on disk, count each shard.
#   * Approximate top-k over an endless stream? Count-Min sketch + a size-k heap, or the
#     Misra-Gries / Space-Saving algorithms (O(k) memory).
#   * Unicode text? Use re.findall(r"\w+", text.casefold()) and think about normalization.
# Related: alg05 (top k frequent numbers with bucket sort), py05 (heaps), py08 (sort keys).
# <<< HIDE
