"""alg89 · Alien Dictionary  (hard · 35 min)

Pattern: build the graph from adjacent pairs, then topological sort (Kahn)   Similar: LeetCode 269
(LeetCode Premium; NeetCode hosts a free version.)
Why it matters: here the graph is not given: you must extract the ordering constraints
from data first, then topologically sort them. Recovering an order from pairwise evidence
is what package managers and build systems do with dependencies, and what you do when you
merge partial orders. The edge cases (prefixes, duplicates, letters with no constraints)
are where most attempts fail.

Problem
-------
An alien language writes with lowercase English letters, but in an unknown order. You get a list
`words` that is claimed to be sorted lexicographically under that order: words are compared
letter by letter, the first position where they differ decides, and if one word is a proper
prefix of the other, the shorter word comes first.

Implement `alien_order(words: list[str]) -> str`: return a string that contains every
distinct letter appearing anywhere in `words` exactly once, in an order under which `words`
is sorted. If several orders work, return any of them (the tests accept every valid
answer). If no order works, return "". That happens when the constraints contradict each
other (a cycle, e.g. a before b and b before a), or when a word appears BEFORE its own proper
prefix, e.g. ["abc", "ab"], which no ordering of the letters allows.

Examples
--------
    alien_order(["zx", "zy", "xy", "yz"])   ->  "zxy"            # z < x < y, the only answer
    alien_order(["ca", "cb", "ba"])         ->  "acb" or "cab"   # a < b and c < b
    alien_order(["ab", "ac"])               ->  any order with b before c, e.g. "abc" or "bca"
                                                # nothing is known about a
    alien_order(["x", "y", "x"])            ->  ""               # x < y and y < x
    alien_order(["abc", "ab"])              ->  ""               # a prefix must come first
    alien_order(["q"])                      ->  "q"

Constraints
-----------
1 <= len(words) <= 100; 1 <= len(word) <= 100; words contain lowercase letters only and may
repeat.

Aim for
-------
O(C + U) time, where C is the total number of characters and U <= 26 the number of
distinct letters (each adjacent pair of words adds at most one constraint). Say out loud
which pairs of words give constraints, and why only those.
"""

from __future__ import annotations

from collections import deque

# >>> HIDE
HINTS = [
    "Compare two ADJACENT words. Where do they first differ, and what does that tell you about "
    "the alphabet? What does everything after that position tell you?",
    "Only the first differing letter matters: words[i][k] comes before words[i+1][k]. Make it an "
    "edge between letters. If there is no differing position and the first word is LONGER, the "
    "input is impossible. Then you need an order of the letters that respects every edge.",
    "Nodes = every letter that appears (even with no edges). For each adjacent pair add the edge "
    "of their first difference (skip duplicates so in-degrees stay right). Kahn: queue the letters "
    "with in-degree 0, pop, append, decrement successors. If not all letters come out, there is a "
    "cycle: return ''.",
]
# <<< HIDE


def alien_order(words: list[str]) -> str:
    # >>> SOLUTION
    # Every letter that appears is a node, constrained or not (dict: insertion-ordered set).
    succ: dict[str, set[str]] = {ch: set() for w in words for ch in w}
    indegree = dict.fromkeys(succ, 0)

    # Only ADJACENT pairs are needed: sortedness is transitive, so the constraints from
    # non-adjacent pairs follow from the adjacent ones.
    for a, b in zip(words, words[1:]):
        for x, y in zip(a, b):
            if x != y:
                # The FIRST difference decides the comparison; later letters say nothing.
                if y not in succ[x]:  # a repeated edge must not be counted twice in indegree
                    succ[x].add(y)
                    indegree[y] += 1
                break
        else:
            # No difference within the shorter length: one word is a prefix of the other.
            # The prefix must come first, so "abc" before "ab" is impossible under any order.
            if len(a) > len(b):
                return ""

    # Kahn's algorithm: repeatedly output a letter that no remaining letter must precede.
    queue = deque(ch for ch, d in indegree.items() if d == 0)
    order: list[str] = []
    while queue:
        x = queue.popleft()
        order.append(x)
        for y in succ[x]:
            indegree[y] -= 1
            if indegree[y] == 0:
                queue.append(y)
    # Letters on (or behind) a cycle never reach in-degree 0.
    return "".join(order) if len(order) == len(succ) else ""
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: building the graph scans each adjacent pair up to its first difference, O(C)
#   over all pairs (C = total characters). The graph has U <= 26 nodes and at most
#   min(len(words) - 1, U^2) distinct edges (one per adjacent pair at most), so Kahn costs
#   O(U + edges) and the total is O(C + U). Space O(U + edges).
#
# The two traps:
#   * The prefix trap: ["abc", "ab"]. There is no differing letter, so no edge is added and a
#     naive solution happily returns an order. But a word can never come after its own proper
#     prefix, so the answer is "". The opposite case, ["ab", "abc"], is fine and adds nothing.
#   * Only the FIRST difference counts: ["ab", "ba"] says a < b and nothing about b vs a in the
#     second position. Adding an edge for every differing position invents a cycle.
#
# Why only adjacent pairs matter: if w1 <= w2 and w2 <= w3 under some order, then w1 <= w3 under
# that order too (lexicographic order is transitive). So an order that sorts every adjacent
# pair sorts the whole list, and comparing all O(n^2) pairs adds no information.
#
# Cycle detection: Kahn outputs a letter only when all its predecessors are out. On a cycle,
# every letter waits for another one, so none of them ever reaches in-degree 0 and the output
# is shorter than the number of letters. (The DFS alternative: three colours, a back edge to an
# ON_PATH letter means a cycle; the reverse post-order is the answer. See alg56.)
#
# Pitfalls:
#   * Forgetting letters that appear in no constraint (["ab", "ac"]: 'a' must still be output).
#   * Counting a repeated edge twice in the in-degree but storing it once in a set: that letter
#     never reaches 0 and a valid input is reported as a cycle. Keep the two consistent.
#   * Duplicate adjacent words (["ab", "ab"]) are valid: no difference, equal lengths.
#   * Comparing only the first letters of the words: misses every constraint further in.
#
# Follow-ups interviewers like:
#   * Is the order unique? Yes iff the queue never holds two letters at once during Kahn (each
#     step has exactly one choice), i.e. the topological order is a Hamiltonian path.
#   * Smallest answer in normal alphabetical order? Use a min-heap instead of the deque.
#   * Verify that words are sorted under a GIVEN alien order (LeetCode 953)? Map each letter to
#     its rank and compare adjacent words as lists of ranks.
# Related: alg56 (topological sort, Kahn and DFS), alg61 (the graph is implicit and must be
# built from the input first).
# <<< HIDE
