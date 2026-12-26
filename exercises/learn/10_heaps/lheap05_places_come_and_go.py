"""lheap05 · The Cut-off When Places Come and Go  (easy · 10 min)

Lesson: Two heaps facing each other (learn/10_heaps)
Kind: complete the missing lines. The loop is given.

Problem
-------
A competition has a number of places, 0 at the start, and the entries with the highest scores get them. Both the
scores and the number of places change as time goes by. `events` is a list of what happens, in order:

  * a whole number: a new entry with this score comes in;
  * the string "+": the organisers add one place;
  * the string "-": the organisers take one place away (there is always at least one when this happens).

After every event, note the cut-off: the lowest score that has a place, or `None` if no entry has a place.
Return the list of these notes. While there are fewer entries than places, every entry has a place.

Entries never leave. An entry that loses its place can get one again later.

Examples
--------
    cutoffs(["+", 50, 70, "+", 60])   ->  [None, 50, 70, 50, 60]
        one place: 50 has it, then 70 takes it; a second place brings 50 back; 60 beats 50
    cutoffs([40, 90, "+", "+", "-"])  ->  [None, None, 90, 40, 90]
    cutoffs(["+", "+", 30, "-"])      ->  [None, None, 30, 30]
    cutoffs([])                       ->  []

Constraints
-----------
0 <= len(events) <= 10^5. Scores are integers and may repeat.

Aim for
-------
O(log n) time per event, and O(1) to read the cut-off. O(n) memory: every entry is kept.
"""

from __future__ import annotations

import heapq


def cutoffs(events: list[int | str]) -> list[int | None]:
    outside: list[int] = []  # the lower group, without a place: scores NEGATED, so outside[0] is minus the highest
    inside: list[int] = []  # the upper group, with a place: inside[0] is the lowest of them
    places = 0
    notes: list[int | None] = []
    for event in events:
        if event == "+":
            places += 1
        elif event == "-":
            places -= 1
        else:
            score = int(event)
            # 1. Enter on the right side: compare the score with the border and push it into its group.
            # TODO: your code here
            raise NotImplementedError
        want = min(places, len(outside) + len(inside))  # how many scores belong inside now
        if len(inside) < want:
            # 2a. One too few inside: move the item at the border in.
            # TODO: your code here
            raise NotImplementedError
        elif len(inside) > want:
            # 2b. One too many inside: move the item at the border out.
            # TODO: your code here
            raise NotImplementedError
        notes.append(inside[0] if inside else None)  # 3. read the border
    return notes
