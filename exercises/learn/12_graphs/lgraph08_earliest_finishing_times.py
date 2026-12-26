"""lgraph08 · Earliest Finishing Times  (medium · 15 min)

Lesson: Directed graphs: an order that respects the arrows (learn/12_graphs)
Kind: write it yourself.

Problem
-------
A project is a set of tasks. `duration[t]` is the number of days that task `t` takes. `before` is a list of
pairs `(x, y)`: task `x` must be finished before task `y` may start. Work begins at time 0, and there are
enough people to work on any number of tasks at the same time, so a task starts at the moment the last of the
tasks it waits for is finished (at time 0 if it waits for nothing).

Implement `earliest_finish(duration, before)`: a dict that gives, for every task, the time at which it is
finished. Return `None` if the pairs contradict each other (the arrows run in a circle), because then some
tasks can never start.

Examples
--------
    duration = {"walls": 5, "roof": 3, "wires": 2, "paint": 1, "garden": 4}
    before = [("walls", "roof"), ("walls", "wires"), ("roof", "paint"), ("wires", "paint")]

    earliest_finish(duration, before)
        ->  {"walls": 5, "roof": 8, "wires": 7, "paint": 9, "garden": 4}
        # paint waits for roof (finished at 8) and for wires (finished at 7): it starts at 8

    earliest_finish({"a": 2, "b": 3}, [])                         ->  {"a": 2, "b": 3}
    earliest_finish({"a": 2, "b": 3}, [("a", "b"), ("b", "a")])   ->  None

Constraints
-----------
Every task is a key of `duration`, and every duration is a whole number of at least 1. The two tasks of a pair
are different, and no pair appears twice. Up to 10^5 tasks and 2 * 10^5 pairs. The tasks may form one long
chain, so a recursive solution can run into Python's limit on waiting calls.

Aim for
-------
O(V + E) time and space for V tasks and E pairs.

Similar: LeetCode 2050
"""

from __future__ import annotations


def earliest_finish(duration: dict[str, int], before: list[tuple[str, str]]) -> dict[str, int] | None:
    # TODO: your code here
    raise NotImplementedError
