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

# >>> HIDE
HINTS = [
    "Model it as a graph: words are nodes, and an edge joins two words that differ in one letter. "
    "The shortest ladder is a shortest path in an unweighted graph. Which algorithm?",
    "BFS from begin_word. The expensive part is finding neighbours. Comparing against every word "
    "is O(N) per word; instead, words that differ only at position i share the pattern "
    "w[:i] + '*' + w[i+1:].",
    "Build buckets: pattern -> list of words. BFS: for each popped word and each position, look up "
    "its pattern's bucket; enqueue unvisited words with distance + 1. Pop (delete) each bucket "
    "after using it, so it is never scanned twice.",
]
# <<< HIDE


def ladder_length(begin_word: str, end_word: str, word_list: list[str]) -> int:
    # >>> SOLUTION
    words = set(word_list)  # a set: O(1) membership, and duplicates disappear
    if end_word not in words:
        return 0
    L = len(begin_word)

    # "h*t" -> ["hot", "hit", ...]: all words that match the pattern are one substitution apart.
    buckets: dict[str, list[str]] = defaultdict(list)
    for w in words:
        for i in range(L):
            buckets[w[:i] + "*" + w[i + 1 :]].append(w)

    dist = {begin_word: 1}  # words in the ladder so far (begin_word counts as 1); also the visited set
    queue = deque([begin_word])
    while queue:
        w = queue.popleft()
        if w == end_word:
            return dist[w]
        for i in range(L):
            # pop: once a bucket has been expanded, every word in it has been reached (at this
            # distance or earlier), so scanning it again later could never help.
            for nxt in buckets.pop(w[:i] + "*" + w[i + 1 :], ()):
                if nxt not in dist:
                    dist[nxt] = dist[w] + 1  # mark when enqueuing
                    queue.append(nxt)
    return 0
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: building the buckets is O(N * L) patterns of length L, i.e. O(N * L^2) time with
#   string slicing; the BFS touches each bucket once. O(N * L^2) space for the patterns.
#   The "try all 26 letters" variant is O(N * L * 26 * L) time and needs no buckets.
#
# Pitfalls:
#   * Counting edges instead of words: "hit" -> "cog" in 4 moves is a ladder of 5 words.
#   * Forgetting that end_word must be in the list (return 0), while begin_word need not be.
#   * Marking words visited when POPPED: the same word can be enqueued many times from one level.
#   * Building an explicit N x N adjacency matrix by comparing all pairs: O(N^2 * L), which is
#     25 million pairs for N = 5000.
#   * word_list as a list: `x in word_list` is O(N) per check. Convert to a set.
#
# Bidirectional BFS (the standard speed-up to mention):
#   Search from both ends at once, always expanding the SMALLER frontier by one level, and stop
#   when a newly generated word is in the other frontier. With branching factor b and distance d,
#   one BFS explores ~b^d words, two half-searches ~2 * b^(d/2).
#       front, back, visited, steps = {begin}, {end}, {begin, end}, 1
#       while front and back:
#           if len(front) > len(back): front, back = back, front
#           nxt = set()
#           for w in front:
#               for each neighbour u of w (26 letters x L positions, u in words):
#                   if u in back: return steps + 1
#                   if u not in visited: visited.add(u); nxt.add(u)
#           front, steps = nxt, steps + 1
#       return 0
#
# Follow-ups interviewers like:
#   * Return all shortest ladders (LeetCode 126)? BFS recording, for each word, all parents at
#     the previous level; then DFS back from end_word. Output can be exponential.
#   * Different costs per substituted letter? Dijkstra (alg59) on the same implicit graph.
#   * A good heuristic? The number of differing positions (Hamming distance) never overestimates
#     the remaining moves, so A* can use it.
# Related: alg58 (BFS shortest path), alg57 (BFS by level), alg56 (graphs from pairs).
# <<< HIDE
