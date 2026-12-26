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

# >>> HIDE
from collections import defaultdict

HINTS = [
    "Two words are anagrams exactly when they have the same canonical form. What canonical form "
    "can you compute from one word alone?",
    "Candidates: {{''.join(sorted(word)), or a tuple of 26 letter counts. Both are hashable, so they "
    "can be dict keys (a list cannot). :: a copy of the word with its letters sorted, or a string "
    "made of its 26 letter counts. A string can be a key of an unordered_map; a vector cannot, "
    "unless you write a hash for it. :: the word's letters in sorted order, or its 26 letter counts "
    "as an array. Both can be keys of a HashMap.}}",
    "{{groups = defaultdict(list); for w in words: groups[key(w)].append(w); return "
    "list(groups.values()). :: unordered_map<string, vector<string>> groups; for each word w: "
    "groups[key(w)].push_back(w); then collect the values in a vector. :: groups: HashMap<_, "
    "Vec<String>>; for each word w: groups.entry(key(w)).or_default().push(w.clone()); return "
    "groups.into_values().collect().}}",
]
# <<< HIDE


def group_anagrams(words: list[str]) -> list[list[str]]:
    # >>> SOLUTION
    groups: defaultdict[tuple[int, ...], list[str]] = defaultdict(list)
    for w in words:
        counts = [0] * 26
        for ch in w:
            counts[ord(ch) - ord("a")] += 1
        groups[tuple(counts)].append(w)  # tuple: hashable; a list could not be a dict key
    return list(groups.values())
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: count key O(L) per word -> O(n * L) total (plus O(26) per key to hash the tuple).
#   Sorted-string key: O(L log L) per word -> O(n * L log L). For short words the sorted key
#   is often faster in Python (sorted runs in C); say that too: big-O is not the whole story.
# Space: O(n * L) for the output and the keys.
# Pitfalls: using a list as a key (TypeError: unhashable type: 'list'); keying by set(word)
#   (loses counts: "aab" and "abb" would collide); forgetting duplicates or the empty string.
# Key alternatives: a string like "1#0#2#..." of counts (works in any language), or a product
#   of primes (one prime per letter), which overflows in fixed-width languages; mention as a
#   curiosity only.
# Follow-ups:
#   * Streaming words: the same dict, updated online.
#   * Group strings by "shift" (abc ~ bcd ~ xyz, LeetCode 249): key = tuple of differences
#     between consecutive letters mod 26. Same pattern, different canonical form.
#   * Near-duplicate grouping (e.g. training data dedup): exact keys no longer work; MinHash /
#     locality-sensitive hashing gives approximate buckets.
# Related: alg03 (valid anagram), py02 (defaultdict grouping).
# <<< HIDE
