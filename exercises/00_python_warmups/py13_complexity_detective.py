"""py13 · Complexity Detective  (medium · 15 min)

Skills: spotting hidden O(n) operations, set vs list membership, deque vs list.pop(0)   Similar: code review
Why it matters: the most common reason a correct interview solution "times out" is one innocent
line that is secretly O(n) inside a loop. Reading code and naming its true complexity is also
what you do in code review and when a data pipeline mysteriously crawls.

Problem
-------
Below are three correct but slow functions (they are also defined, unchanged, in this file).
For each one: say out loud its time complexity and which line is responsible, then write the
fast version with the SAME output for every input.

    def common_items_slow(a, b):
        return [x for x in a if x in b]

    def round_robin_slow(work, quantum):
        queue = [[i, w] for i, w in enumerate(work)]     # [task id, remaining work]
        done = []
        while queue:
            task = queue.pop(0)
            task[1] -= quantum
            if task[1] > 0:
                queue.append(task)
            else:
                done.append(task[0])
        return done

    def dedupe_slow(items):
        out = []
        for x in items:
            seen_before = False
            for y in out:
                if x == y:
                    seen_before = True
                    break
            if not seen_before:
                out.append(x)
        return out

Write:
  * common_items(a: list, b: list) -> list        (items of a that occur in b, a's order, duplicates of a kept)
  * round_robin(work: list[int], quantum: int) -> list[int]   (task ids in the order they finish)
  * dedupe(items: list) -> list                   (first occurrence of each item, in order)

All items are hashable. quantum >= 1, work values >= 1.

Examples
--------
    common_items([3, 1, 3, 2], [3, 2, 9])   ->  [3, 3, 2]
    round_robin([3, 1, 2], 1)               ->  [1, 2, 0]
    dedupe(["b", "a", "b", "c", "a"])       ->  ['b', 'a', 'c']

Constraints
-----------
Up to 10^5 items; the slow versions take seconds at that size, yours should take milliseconds.

Aim for
-------
common_items O(len(a) + len(b)); round_robin O(total number of turns); dedupe O(n).
"""

from __future__ import annotations


def common_items_slow(a: list, b: list) -> list:
    return [x for x in a if x in b]


def round_robin_slow(work: list[int], quantum: int) -> list[int]:
    queue = [[i, w] for i, w in enumerate(work)]  # [task id, remaining work]
    done = []
    while queue:
        task = queue.pop(0)
        task[1] -= quantum
        if task[1] > 0:
            queue.append(task)
        else:
            done.append(task[0])
    return done


def dedupe_slow(items: list) -> list:
    out = []
    for x in items:
        seen_before = False
        for y in out:
            if x == y:
                seen_before = True
                break
        if not seen_before:
            out.append(x)
    return out


def common_items(a: list, b: list) -> list:
    # TODO: your code here
    raise NotImplementedError


def round_robin(work: list[int], quantum: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError


def dedupe(items: list) -> list:
    # TODO: your code here
    raise NotImplementedError
