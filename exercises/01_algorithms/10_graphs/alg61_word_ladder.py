"""alg61 · Word Ladder  (hard · 35 min)

Pattern: BFS on an implicit graph, neighbours via wildcard buckets   Similar: LeetCode 127
Why it matters: the graph is never given; you must decide what the nodes and edges are and
how to generate neighbours cheaply. That modelling step (states + transitions, then BFS)
is the core of search and planning questions, from puzzles to discrete planners.

Problem
-------
Implement `ladder_length(begin_word: str, end_word: str, word_list: list[str]) -> int`.
A ladder is a sequence begin_word -> w1 -> w2 -> ... -> end_word in which consecutive
words differ in exactly one position (same length, one letter substituted), and every word
after begin_word belongs to `word_list`. begin_word itself does not need to be in the list.

Return the number of WORDS in the shortest ladder (including begin_word and end_word), or
0 if no ladder exists (in particular when end_word is not in word_list). All words are
lowercase, have the same length, and begin_word != end_word. word_list may contain
duplicates.

Examples
--------
    ladder_length("hit", "cog", ["hot", "dot", "dog", "lot", "log", "cog"])  ->  5
        # hit -> hot -> dot -> dog -> cog
    ladder_length("hit", "cog", ["hot", "dot", "dog", "lot", "log"])         ->  0
    ladder_length("a", "c", ["a", "b", "c"])                                 ->  2

Constraints
-----------
1 <= word length <= 10; 1 <= len(word_list) <= 5000.

Aim for
-------
O(N * L^2) time with wildcard buckets (N words of length L), or O(N * L * 26 * L) by trying
every letter at every position. Comparing every pair of words is O(N^2 * L): too slow.
"""

from __future__ import annotations

from collections import defaultdict, deque


def ladder_length(begin_word: str, end_word: str, word_list: list[str]) -> int:
    # TODO: your code here
    raise NotImplementedError
