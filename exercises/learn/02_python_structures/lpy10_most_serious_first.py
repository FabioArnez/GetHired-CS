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


def call_order(events: list[tuple[int, str] | None]) -> list[str]:
    # TODO: your code here
    raise NotImplementedError
