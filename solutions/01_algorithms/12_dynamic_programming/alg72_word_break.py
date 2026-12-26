"""alg72 · Word Break  (medium · 25 min)

Pattern: 1-D DP over prefixes (feasibility)                      Similar: LeetCode 139
Why it matters: a feasibility DP ("can the prefix be built?") where the naive recursion is
exponential on innocent-looking inputs. The same prefix lattice is what subword tokenizers
search when they segment text into vocabulary pieces.

Problem
-------
Given a string `s` and a list `words` of distinct non-empty strings, return True if `s` can
be split into a sequence of one or more pieces, each of which is in `words`. A word may be
used any number of times. (For the empty string return True: zero pieces.)

Examples
--------
    word_break("worldmodel", ["world", "model"])                  ->  True
    word_break("robotarm", ["robo", "robot", "tar", "arm"])       ->  True    "robot" + "arm"
    word_break("planner", ["plan", "planne", "er"])               ->  False
    word_break("aaaaaaab", ["a", "aa", "aaa"])                    ->  False

Constraints
-----------
0 <= len(s) <= 300, 1 <= len(words) <= 1000, 1 <= len(words[i]) <= 20, lowercase letters.

Aim for
-------
O(n * L) substring checks, where n = len(s) and L = the longest word length (or O(n^2) if
you try every split point). The tests include inputs where recursion without memoization
never finishes.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Greedy fails: in 'robotarm', taking 'robo' first leaves 'tarm'. You need to consider every "
    "word that could end the prefix.",
    "ok[i] = True if the prefix s[:i] can be split. ok[0] = True (empty prefix). ok[i] is True if "
    "for some word w, s[:i] ends with w and ok[i - len(w)] is True.",
    "Put the words in a set; for each i from 1 to n, try each word length L <= i and check ok[i - L] "
    "and {{s[i - L:i] :: s.substr(i - L, L) :: &s[i - L..i]}} in the set. Return ok[n].",
]
# <<< HIDE


def word_break(s: str, words: list[str]) -> bool:
    # >>> SOLUTION
    vocab = set(words)  # O(1) membership instead of scanning the list
    lengths = sorted({len(w) for w in vocab})  # only these piece lengths can ever match
    n = len(s)
    ok = [False] * (n + 1)  # ok[i]: the prefix s[:i] can be split into words
    ok[0] = True  # the empty prefix needs zero pieces
    for i in range(1, n + 1):
        for L in lengths:
            if L > i:
                break
            if ok[i - L] and s[i - L : i] in vocab:  # last piece is s[i-L:i]
                ok[i] = True
                break
    return ok[n]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The DP recipe:
#   state       ok[i] = s[:i] can be segmented
#   transition  ok[i] = any(ok[i - L] and s[i-L:i] in vocab for L in word lengths)
#   base case   ok[0] = True
#   order       i increasing; answer ok[n]
#
# Why the naive recursion explodes: on s = "aaaa...ab" with words {"a", "aa", "aaa"} it
#   tries every composition of the a's (Fibonacci-many, like alg67) before failing on "b".
#   Memoizing `can(i)` (the suffix s[i:] can be split) fixes it: n states, O(L) work each.
#
# Complexity: O(n * L) iterations, each doing a slice + hash of length <= L, so O(n * L^2)
#   character work in the worst case; O(n + total word length) memory.
#
# Common bugs:
#   * Greedy (commit to one matching word, never reconsider). Shortest-first fails on
#     "robotarm" ("robo" leaves "tarm"); longest-first fails on "abcd" with
#     ["ab", "abc", "cd"] ("abc" leaves "d", but "ab" + "cd" works).
#   * ok[0] = False (then nothing is reachable), or returning ok[n - 1].
#   * Checking membership in the list `words` (O(len(words)) per check).
#
# Follow-ups interviewers ask:
#   * Return all segmentations (LeetCode 140)?  Backtracking with memo of suffix -> list of
#     sentences; the output can be exponential, so say so.
#   * Many long words?  Walk a trie (alg78) forward from each reachable position i: every trie
#     node that marks a word end at position j sets ok[j]. No slicing, no hashing.
#   * Best segmentation instead of any?  Replace `or` by max/min over scores: this is the
#     Viterbi-style search a unigram subword tokenizer runs over the same lattice.
# Related: alg67 (counting over prefixes), alg78 (trie).
# <<< HIDE
