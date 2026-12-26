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


def can_start(adj: dict[str, list[str]], finished: set[str]) -> list[str]:
    waiting = {t: 0 for t in adj}  # 1. count, for every task, the unfinished tasks it waits for
    for t in adj:
        for nxt in adj[t]:
            # the arrow t -> nxt holds nxt back only while t is not finished: count it only then.
            # TODO: your code here
            raise NotImplementedError
    ready = []
    for t in adj:  # 2. collect what waits for nothing
        # a task can start if it waits for nothing and is not finished itself.
        # TODO: your code here
        raise NotImplementedError
    return sorted(ready)
