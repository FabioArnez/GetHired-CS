"""lpy10 · Most Serious First, Then First Come  (easy · 15 min)

Lesson: Heaps: always know the smallest (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
A clinic handles a list of `events` in the order given. Each event is one of:

  * a tuple `(severity, name)`: a patient arrives. A LARGER `severity` number is more serious.
  * `None`: the doctor is free and calls one patient, if anyone is waiting.

The doctor always calls the waiting patient with the largest severity. Among waiting patients with the same
severity, the one who arrived first is called first. A `None` while nobody is waiting calls nobody.

Return the names in the order in which the patients are called. Patients who are still waiting at the end are
not in the result.

Examples
--------
    call_order([(2, "Ann"), (5, "Bob"), None, None])                    ->  ["Bob", "Ann"]
    call_order([(3, "Zoe"), (3, "Al"), None, (7, "Cy"), None, None])    ->  ["Zoe", "Cy", "Al"]
        Zoe and Al are equally serious and Zoe arrived first. Cy arrives later but is more serious than Al.
    call_order([None, (1, "Di"), None, None])                           ->  ["Di"]
    call_order([(4, "Ed"), (9, "Flo")])                                 ->  []
    call_order([])                                                      ->  []

Constraints
-----------
0 <= len(events) <= 2 * 10^5. Severities are integers. Names are strings and need not be different.

Aim for
-------
O(log n) per event, O(n log n) in total. Do not search the whole waiting room on every call.
"""

from __future__ import annotations

# >>> HIDE
import heapq

HINTS = [
    "The doctor needs 'the most serious waiting patient' again and again while new patients keep arriving. "
    "That is a heap. Push a tuple whose first element decides the order.",
    "`heapq` gives the smallest first and you need the largest severity first: push `-severity`.",
    "A tie on severity is settled by the next element of the tuple. Make that element the arrival number "
    "(0, 1, 2, ... in order of arrival), so that the earlier patient is the smaller tuple. Do not negate it.",
    "Push `(-severity, arrival, name)`. On `None`, if the heap is not empty, `heapq.heappop(heap)[2]` is the "
    "name to call.",
]
# <<< HIDE


def call_order(events: list[tuple[int, str] | None]) -> list[str]:
    # >>> SOLUTION
    heap: list[tuple[int, int, str]] = []  # (-severity, arrival number, name): the smallest tuple is called next
    called: list[str] = []
    arrivals = 0
    for event in events:
        if event is None:
            if heap:  # nobody waiting: nothing to do
                called.append(heapq.heappop(heap)[2])
        else:
            severity, name = event
            # -severity: the most serious patient becomes the smallest tuple.
            # arrivals: settles ties in favour of the earlier patient, and is never equal for two patients,
            # so the names are never compared.
            heapq.heappush(heap, (-severity, arrivals, name))
            arrivals += 1
    return called
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: each event is one push or one pop, O(log n). Total O(n log n) time, O(n) space.
# The twist: two of the lesson's idioms at once, and they pull in opposite directions. The severity is negated
#   (largest first), the arrival number is not (smallest first). Negating both, or neither, gets the ties or
#   the main order wrong.
# Why the arrival number is needed: with `(-severity, name)` a tie would be settled by comparing the names, so
#   "Al" would be called before "Zoe" whoever came first. A heap does not remember arrival order by itself.
# Why not sort: patients arrive between calls, so the order has to be kept up to date all the time. Sorting the
#   waiting room on every call looks at every patient, O(n) per call at best; `min` over the waiting room is
#   O(n) per call too.
# Why not a queue: a deque serves in arrival order only. One deque per severity level would work when there
#   are just a few levels; the heap works for any number of them.
# The same `(priority, count, item)` shape is how tasks, events and search states are ordered in schedulers and
#   in shortest-path algorithms later in the course.
# <<< HIDE
