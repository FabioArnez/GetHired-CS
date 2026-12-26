"""alg17 · Minimum Window Substring  (hard · 35 min)

Pattern: variable-size window, shrink while valid, "missing" counter        Similar: LeetCode 76
Why it matters: the hardest classic window problem and a favourite "hard" in coding loops. It
tests whether you can keep a window's validity in O(1) per step (one integer, `missing`)
instead of re-comparing two histograms every time.

Problem
-------
Given strings `s` and `t`, return the shortest substring (contiguous) of `s` that contains every
character of `t`, counting multiplicity: if `t` has two 'a', the window needs at least two 'a'.
Characters are case-sensitive. If no such window exists, return "". If several shortest windows
exist, return any one of them.

Examples
--------
    min_window("ADOBECODEBANC", "ABC")  ->  "BANC"
    min_window("a", "a")                ->  "a"
    min_window("a", "aa")               ->  ""        t needs two 'a', s has only one
    min_window("xAbyaB", "ab")          ->  "bya"     case-sensitive: 'A' and 'B' do not count
    min_window("baab", "aab")           ->  "baa"     "aab" is also accepted (same length)

Constraints
-----------
0 <= len(s) <= 10^5, 1 <= len(t) <= 10^5, any characters.

Aim for
-------
O(len(s) + len(t)) time: each index enters and leaves the window once, and checking validity
is O(1).
"""

from __future__ import annotations


def min_window(s: str, t: str) -> str:
    # TODO: your code here
    raise NotImplementedError
