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

# >>> HIDE
from collections import deque

HINTS = [
    "Each slow function has one line that looks O(1) but is O(n): `x in b` on a list, "
    "queue.pop(0) on a list, and the inner loop over `out`.",
    "common_items: build set(b) once; `x in some_set` is O(1) on average.",
    "round_robin: collections.deque has popleft() in O(1). dedupe: keep a `seen` set next to the "
    "output list (or use list(dict.fromkeys(items)), which keeps first occurrences in order).",
]
# <<< HIDE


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
    # >>> SOLUTION
    lookup = set(b)  # O(len(b)) once, then O(1) average per membership test
    return [x for x in a if x in lookup]
    # <<< SOLUTION


def round_robin(work: list[int], quantum: int) -> list[int]:
    # >>> SOLUTION
    queue = deque([i, w] for i, w in enumerate(work))
    done = []
    while queue:
        task = queue.popleft()  # O(1): a deque does not shift its elements
        task[1] -= quantum
        if task[1] > 0:
            queue.append(task)
        else:
            done.append(task[0])
    return done
    # <<< SOLUTION


def dedupe(items: list) -> list:
    # >>> SOLUTION
    seen = set()
    out = []
    for x in items:
        if x not in seen:  # O(1) average instead of scanning `out`
            seen.add(x)
            out.append(x)
    return out  # equivalently: list(dict.fromkeys(items))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The three culprits:
#   * `x in b` for a list b is a linear scan: common_items_slow is O(len(a) * len(b)).
#     set(b) makes each lookup O(1) on average (hash table): O(len(a) + len(b)) total.
#   * list.pop(0) shifts every remaining element left: O(len(queue)) per pop, so
#     round_robin_slow is O(turns * n). deque.popleft() is O(1): O(turns) total.
#   * The inner loop over `out` makes dedupe_slow O(n * u) for u distinct items, O(n^2) worst.
# Hidden O(n) operations to watch for inside loops: `in` on a list or string, list.index /
#   count / remove, list.insert(0, x) and pop(0), slicing (xs[1:] copies!), `s += t` on
#   strings in a loop (often optimised by CPython, but not guaranteed; prefer ''.join),
#   sorted() or min()/max() over the whole list, len() is fine (O(1)).
# Semantics check: sets and dicts use hash + ==, so they treat 1, 1.0 and True as the same
#   key, exactly like the == in dedupe_slow. dict.fromkeys keeps the FIRST occurrence and
#   the insertion order, so list(dict.fromkeys(items)) is a correct one-liner.
#   Unhashable items (lists) cannot go in a set: convert to tuples, or fall back to sorting.
# Insight for round robin: a task needing ceil(w / quantum) turns finishes in that round,
#   and within a round tasks finish in id order, so the answer is
#   sorted(range(n), key=lambda i: (-(-work[i] // quantum), i)): O(n log n) without simulating.
#   Worth offering when the total number of turns is huge (tiny quantum).
# How to talk about it: "This is correct but O(n^2) because `x in b` scans b. With n = 10^5
#   that is 10^10 steps. Converting b to a set once makes it O(n + m)."
# Related: py12 (deque), py07 (''.join), alg02 (contains duplicate).
# <<< HIDE
