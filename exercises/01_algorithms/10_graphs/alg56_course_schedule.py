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


def can_finish(num_courses: int, prerequisites: list[list[int]]) -> bool:
    # TODO: your code here
    raise NotImplementedError


def find_order(num_courses: int, prerequisites: list[list[int]]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
