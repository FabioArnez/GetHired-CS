"""lgraph07 · Tasks That Can Start Now  (easy · 8 min)

Lesson: Directed graphs: an order that respects the arrows (learn/12_graphs)
Kind: complete the missing lines. The loops are given.

Problem
-------
`adj` is a directed graph of tasks. An arrow from `t` to `nxt` (that is, `nxt` is in the list `adj[t]`) says
that `t` must be finished before `nxt` may start. Every task is a key of `adj`. `finished` is the set of the
tasks that are finished already.

Return the tasks that can start now, as a sorted list: the tasks that are not finished themselves and for
which every task that points to them is finished.

Examples
--------
    adj = {"dig": ["pour"], "order": ["pour", "build"], "pour": ["build"], "build": ["paint"], "paint": []}

    can_start(adj, set())                                       ->  ["dig", "order"]
    can_start(adj, {"dig"})                                     ->  ["order"]     (pour still waits for order)
    can_start(adj, {"dig", "order"})                            ->  ["pour"]      (build still waits for pour)
    can_start(adj, {"dig", "order", "pour", "build", "paint"})  ->  []

Aim for
-------
O(V + E) time for V tasks and E arrows: look at every arrow once. Do not search the whole graph for each task.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "This is the count of the lesson, taken in the middle of a job. Which arrows still hold a task back? Only "
    "the arrows that come from a task that is not finished.",
    "First gap: the arrow goes from `t` to `nxt`. Add 1 to `waiting[nxt]`, but only `if t not in finished`.",
    "Second gap: a task with `waiting[t] == 0` waits for nothing. Is that enough? A finished task waits for "
    "nothing as well, and it must not be started again.",
    "Second gap in code: `if waiting[t] == 0 and t not in finished: ready.append(t)`.",
]
# <<< HIDE


def can_start(adj: dict[str, list[str]], finished: set[str]) -> list[str]:
    waiting = {t: 0 for t in adj}  # 1. count, for every task, the unfinished tasks it waits for
    for t in adj:
        for nxt in adj[t]:
            # the arrow t -> nxt holds nxt back only while t is not finished: count it only then.
            # >>> SOLUTION
            if t not in finished:
                waiting[nxt] += 1
            # <<< SOLUTION
    ready = []
    for t in adj:  # 2. collect what waits for nothing
        # a task can start if it waits for nothing and is not finished itself.
        # >>> SOLUTION
        if waiting[t] == 0 and t not in finished:
            ready.append(t)
        # <<< SOLUTION
    return sorted(ready)


# >>> HIDE
# Notes
# -----
# Complexity: O(V + E) for the count, plus O(V log V) for sorting the answer. `t not in finished` is one step
#   because `finished` is a set.
# The twist: the count is not the plain in-degree. An arrow from a finished task no longer holds anything back,
#   which is what "lower the count" does in the lesson's procedure. Here the lowered counts are rebuilt from
#   nothing, for any moment of the job.
# The slow way asks, for every task, "is everything that points to me finished?" by searching all the lists:
#   O(V * E). Walking the arrows from their tails answers the question for all tasks in one pass.
# A common slip in the second gap: forgetting `t not in finished`. A finished task has the count 0 as well.
# <<< HIDE
