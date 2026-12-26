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

# >>> HIDE
from collections import deque

HINTS = [
    "Each pair is an arrow from the task that comes first to the task that waits. Build `adj` and the in-degrees "
    "from the pairs, and give every task an entry, also a task that is in no pair.",
    "Run the procedure of the lesson: a queue of the tasks whose count is 0; take one, lower the counts of the "
    "tasks it points to, collect what has become free. A task that is taken can be given its finishing time.",
    "The twist: the task that sets `nxt` free need not be the one that finishes last. Keep, for every task, the "
    "latest finishing time seen so far among the tasks it waits for, and update it on EVERY arrow: "
    "`start[nxt] = max(start[nxt], finish[t])`.",
    "When `t` is taken: `finish[t] = start[t] + duration[t]`. At the end, if fewer tasks have a finishing time "
    "than there are tasks, the arrows run in a circle: return None.",
]
# <<< HIDE


def earliest_finish(duration: dict[str, int], before: list[tuple[str, str]]) -> dict[str, int] | None:
    # >>> SOLUTION
    adj: dict[str, list[str]] = {t: [] for t in duration}
    indeg = {t: 0 for t in duration}
    for first, later in before:  # the arrow first -> later
        adj[first].append(later)
        indeg[later] += 1  # 1. count the in-degrees while the arrows are built

    start = {t: 0 for t in duration}  # the latest finish seen so far among the tasks that t waits for
    finish: dict[str, int] = {}
    queue = deque(t for t in duration if indeg[t] == 0)  # 2. collect what waits for nothing
    while queue:
        t = queue.popleft()  # 3. take one: everything it waits for is finished, so its start is final
        finish[t] = start[t] + duration[t]
        for nxt in adj[t]:
            start[nxt] = max(start[nxt], finish[t])  # on every arrow, not only on the one that frees nxt
            indeg[nxt] -= 1  # 4. lower the count
            if indeg[nxt] == 0:  # 5. collect what has become free
                queue.append(nxt)
    if len(finish) < len(duration):  # fewer taken than exist: a cycle
        return None
    return finish
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(V + E) time and space. Every task is taken once, and every pair lowers one count.
# The twist: in the lesson's `rounds`, the task that set `nxt` free was also the last one to be done, because
#   every task took one round and the queue handed them out in order of round. With durations that is false:
#   in {"a": 10, "b": 1, "c": 1} with a -> c and b -> c, the queue takes a, then b. b sets c free, but c must
#   wait for a, which finishes at 10. So the latest finish is carried along every arrow with `max`.
# Because of that `max`, the order in which free tasks are taken does not matter: a stack would do as well.
# The largest value of the result is the length of the whole project. The chain of tasks that produces it is
#   called the critical path: a delay on it delays everything.
# Follow-ups an interviewer may ask: "which tasks are on that chain?" (remember for each task which arrow gave
#   it its start, and walk back from the last task, like `came_from` in a breadth-first search); "what if only k
#   people are available?" (that is a scheduling problem of another kind, and hard in general).
# Related gym exercises: alg56 asks for the order itself and for the cycle test.
# <<< HIDE
