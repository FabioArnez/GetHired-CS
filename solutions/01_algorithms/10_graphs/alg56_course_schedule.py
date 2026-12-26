"""alg56 · Course Schedule: Cycles and Topological Order  (medium · 30 min)

Pattern: topological sort (Kahn's BFS on in-degrees; DFS three-colour)   Similar: LeetCode 207, 210
Why it matters: dependency resolution is everywhere: build systems, package managers,
task schedulers, the order in which autograd visits a computation graph. Interviewers want
a correct cycle check and a valid order, and the two classic algorithms behind them.

Problem
-------
There are `num_courses` courses labelled 0 .. num_courses - 1. Each pair [a, b] in
`prerequisites` means "course b must be taken before course a" (an edge b -> a). Pairs may
repeat; [a, a] (a course that requires itself) makes the schedule impossible.

Implement two functions:
  * `can_finish(num_courses: int, prerequisites: list[list[int]]) -> bool`: True if all courses
    can be taken, i.e. the prerequisite graph has no cycle.
  * `find_order(num_courses: int, prerequisites: list[list[int]]) -> list[int]`: any order in
    which to take all the courses that respects every prerequisite, or [] if none exists.
    Many orders can be valid; the tests accept any of them.

Examples
--------
    can_finish(2, [[1, 0]])                           ->  True
    can_finish(2, [[1, 0], [0, 1]])                   ->  False
    find_order(4, [[1, 0], [2, 0], [3, 1], [3, 2]])   ->  [0, 1, 2, 3]   (or [0, 2, 1, 3])
    find_order(2, [[1, 0], [0, 1]])                   ->  []
    find_order(1, [])                                 ->  [0]

Constraints
-----------
1 <= num_courses <= 10^4; 0 <= len(prerequisites) <= 5 * 10^4; the longest chain of
prerequisites has at most 500 courses (so a recursive DFS is fine).

Aim for
-------
O(V + E) time and space for both functions (V courses, E pairs).
"""

from __future__ import annotations

from collections import deque

# >>> HIDE
HINTS = [
    "Draw the graph with an edge b -> a for each pair [a, b]. Which courses can you take right "
    "away? What happens to the others once you have taken those?",
    "Kahn's algorithm: count incoming edges (in-degree) for each course. Start with every course "
    "of in-degree 0; when you take a course, decrement its successors' in-degrees and start any "
    "that reach 0. If some course is never taken, there is a cycle.",
    "find_order: build graph[b].append(a) and indegree[a] += 1; queue = courses with indegree 0; "
    "pop, append to order, relax successors. Return order if len(order) == num_courses else []. "
    "can_finish: the same, or a DFS with three colours (unvisited / on the current path / done): "
    "reaching an 'on the path' node means a cycle.",
]
# <<< HIDE


def can_finish(num_courses: int, prerequisites: list[list[int]]) -> bool:
    # >>> SOLUTION
    # DFS with three colours. (Kahn's algorithm, as in find_order, works just as well.)
    graph: list[list[int]] = [[] for _ in range(num_courses)]
    for a, b in prerequisites:
        graph[b].append(a)  # b must come before a

    UNSEEN, ON_PATH, DONE = 0, 1, 2
    state = [UNSEEN] * num_courses

    def has_cycle(u: int) -> bool:
        state[u] = ON_PATH  # u is on the current DFS path
        for v in graph[u]:
            if state[v] == ON_PATH:
                return True  # an edge back into the current path closes a cycle
            if state[v] == UNSEEN and has_cycle(v):
                return True
        state[u] = DONE  # fully explored: no cycle goes through u, never explore it again
        return False

    return not any(state[u] == UNSEEN and has_cycle(u) for u in range(num_courses))
    # <<< SOLUTION


def find_order(num_courses: int, prerequisites: list[list[int]]) -> list[int]:
    # >>> SOLUTION
    # Kahn's algorithm: repeatedly take a course whose prerequisites are all taken.
    graph: list[list[int]] = [[] for _ in range(num_courses)]
    indegree = [0] * num_courses  # number of prerequisites not yet taken
    for a, b in prerequisites:
        graph[b].append(a)
        indegree[a] += 1  # a repeated pair is counted twice and later decremented twice: consistent

    queue = deque(c for c in range(num_courses) if indegree[c] == 0)
    order: list[int] = []
    while queue:
        c = queue.popleft()
        order.append(c)
        for nxt in graph[c]:
            indegree[nxt] -= 1
            if indegree[nxt] == 0:  # its last prerequisite was just taken
                queue.append(nxt)
    # Courses on (or behind) a cycle never reach in-degree 0 and are never taken.
    return order if len(order) == num_courses else []
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(V + E) time and space for both algorithms.
#
# Two algorithms, both worth knowing:
#   * Kahn (BFS on in-degrees): iterative, gives the order directly, detects a cycle by counting
#     the courses taken. Using a heap instead of a deque gives the lexicographically smallest order.
#   * DFS three-colour: a node is UNSEEN, ON_PATH (on the recursion stack) or DONE. An edge to an
#     ON_PATH node is a back edge, i.e. a cycle. The reverse of the DFS POST-order (append u when
#     it becomes DONE, reverse at the end) is a topological order.
#
# Pitfalls:
#   * Two colours only (visited / not visited): a diamond 0->1, 0->2, 1->3, 2->3 reaches 3 twice
#     and is wrongly reported as a cycle. You need to distinguish "on the current path" from
#     "finished".
#   * Edge direction: [a, b] means b BEFORE a (edge b -> a). Reversing it gives a reversed order,
#     which the tests reject.
#   * Recursion depth: a chain of 10^4 courses breaks the recursive DFS in Python. Kahn has no
#     such problem; so prefer it when the depth is unbounded (or write the DFS with a stack).
#   * Rebuilding the in-degree list by scanning all edges after each step: O(V * E).
#
# Follow-ups interviewers like:
#   * Minimum number of semesters if any number of courses can be taken per semester (LeetCode 1136)?
#     Kahn level by level (BFS by level, as in alg40); the number of levels is the answer.
#   * Which courses are prerequisites of which (LeetCode 1462)? Transitive closure: propagate
#     ancestor sets in topological order.
#   * Where does this show up in ML? Autograd runs backward in reverse topological order of the
#     computation graph; DAG schedulers (Airflow, build tools) do exactly Kahn's algorithm.
# Related: alg55 (graph traversal), alg59 (weighted shortest paths), alg60 (cycles in an
# undirected graph with union-find), alg89 (alien dictionary: build the graph, then this sort).
# <<< HIDE
