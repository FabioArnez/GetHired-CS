"""alg72 · Word Break  (medium · 25 min)

Pattern: 1-D DP over prefixes (feasibility)                      Similar: LeetCode 139
Why it matters: a feasibility DP ("can the prefix be built?") where the naive recursion is
exponential on innocent-looking inputs. The same prefix lattice is what subword tokenisers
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
you try every split point). The tests include inputs where recursion without memoisation
never finishes.
"""

from __future__ import annotations


def word_break(s: str, words: list[str]) -> bool:
    # TODO: your code here
    raise NotImplementedError
