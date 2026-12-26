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

# >>> HIDE
HINTS = [
    "Step 1: `inside[0]` is the lowest score that has a place. A score above it belongs inside, any other score "
    "belongs outside. While nobody is inside there is nothing to compare with: put the score outside, and step 2 "
    "will bring in whoever deserves the place.",
    "Mind the signs: `outside` holds negated scores, so that its highest score is on top. Negate a score whenever "
    "it goes in there, and once more when it comes out.",
    "Step 2a: the highest score outside moves in: `heapq.heappush(inside, -heapq.heappop(outside))`.",
    "Step 2b is the same move the other way: the lowest score inside moves out, with "
    "`heapq.heappush(outside, -heapq.heappop(inside))`.",
]
# <<< HIDE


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
            # >>> SOLUTION
            if inside and score > inside[0]:
                heapq.heappush(inside, score)
            else:
                heapq.heappush(outside, -score)
            # <<< SOLUTION
        want = min(places, len(outside) + len(inside))  # how many scores belong inside now
        if len(inside) < want:
            # 2a. One too few inside: move the item at the border in.
            # >>> SOLUTION
            heapq.heappush(inside, -heapq.heappop(outside))
            # <<< SOLUTION
        elif len(inside) > want:
            # 2b. One too many inside: move the item at the border out.
            # >>> SOLUTION
            heapq.heappush(outside, -heapq.heappop(inside))
            # <<< SOLUTION
        notes.append(inside[0] if inside else None)  # 3. read the border
    return notes


# >>> HIDE
# Notes
# -----
# Complexity: an event costs at most one push and one crossing (a pop and a push), so O(log n). Reading the
#   cut-off is O(1). O(n) memory.
# The twist compared with the lesson: the size rule does not follow from the number of entries. It is changed from
#   outside, by "+" and "-". The two repairs are the same ones, because the repair never asks WHY a size is wrong.
# Why one crossing is always enough: an event changes the number of places by one, or adds one entry. Before the
#   event the sizes were right, so afterwards they are wrong by one at most.
# Why the lower group must be kept: ["+", 50, 70, "+"] gives the second place to the 50 that had been beaten. A
#   heap of the k best forgets that score, which is fine only while k never grows.
# The empty case: with nobody inside there is no border to compare with. Putting the score outside is always safe:
#   nothing is inside that it could be larger than, and step 2a then takes the highest score of all.
# A score equal to the cut-off goes outside. Either side would keep the order rule (equal is allowed) and the
#   cut-off is the same number.
# Common bug: a missing minus sign on one of the crossings. The sizes are then right and the cut-offs are not.
# <<< HIDE
