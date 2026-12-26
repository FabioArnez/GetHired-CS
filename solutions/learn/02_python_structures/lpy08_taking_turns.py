"""lpy08 · Taking Turns Until Done  (easy · 15 min)

Lesson: Stacks and queues: who leaves first (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
`work[i]` is the number of minutes that job `i` still needs (at least 1). The jobs wait in a line in index
order, job 0 at the front. One machine serves the line in turns of at most `turn` minutes (`turn >= 1`):

  * the job at the front leaves the line and runs for `turn` minutes, or for less if it needs less;
  * if it is now finished, it is done; otherwise it joins the back of the line with the minutes it still needs.

Return the job indices in the order in which the jobs finish.

Examples
--------
    finish_order([3, 1, 2], 2)     ->  [1, 2, 0]
        job 0 runs 2 of its 3 minutes and goes to the back; job 1 finishes; job 2 finishes; job 0 finishes.
    finish_order([4, 1, 6, 2], 2)  ->  [1, 3, 0, 2]
    finish_order([5, 5], 5)        ->  [0, 1]
    finish_order([7], 3)           ->  [0]
    finish_order([], 3)            ->  []

Constraints
-----------
0 <= len(work) <= 2 * 10^5, and all the jobs together need at most 10^6 turns.

Aim for
-------
O(1) per turn, so O(number of turns) in total. Taking the front job must not shift the rest of the line.
"""

from __future__ import annotations

# >>> HIDE
from collections import deque

HINTS = [
    "Who leaves the line first? The job that has waited longest. That is first in, first out: a queue.",
    "A waiting job has to carry two things: its index (for the answer) and the minutes it still needs. "
    "Keep pairs in the queue: `deque(enumerate(work))` starts it in index order.",
    "Each turn: `job, left = queue.popleft()`. If `left <= turn` the job is finished: append `job` to the "
    "answer. Otherwise `queue.append((job, left - turn))`.",
    "Use `collections.deque` and `popleft()`. `pop(0)` on a list gives the same answers but shifts the whole "
    "line on every turn, which is far too slow for 200 000 jobs.",
]
# <<< HIDE


def finish_order(work: list[int], turn: int) -> list[int]:
    # >>> SOLUTION
    queue = deque(enumerate(work))  # (job index, minutes left); the job that has waited longest is on the left
    done: list[int] = []
    while queue:
        job, left = queue.popleft()  # O(1). list.pop(0) would shift the whole line
        if left <= turn:
            done.append(job)
        else:
            queue.append((job, left - turn))  # not finished: back of the line
    return done
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(1) per turn, so O(T) time for T turns in total, and O(n) space for the line.
# The twist compared with the lesson's help desk: an item that is not finished goes back into the queue, and
#   each item carries two things (who it is, and how much is left). A queue of tuples does both.
# The trap is `line.pop(0)` on a list: correct, but every call moves the rest of the line one slot to the left.
#   With 200 000 jobs that is tens of billions of moves. `popleft()` on a deque moves nothing.
# A list with a moving "front" index (read `line[front]`, then `front += 1`) is also O(1) per turn, but the
#   list keeps every finished entry: it grows by one slot per turn and is never trimmed.
# Without simulating: job i finishes in round ceil(work[i] / turn), and within one round jobs finish in index
#   order. So `sorted(range(n), key=lambda i: (-(-work[i] // turn), i))` gives the same list in O(n log n).
#   Worth saying aloud after the simulation, not instead of it.
# This is "round-robin" scheduling: how an operating system shares one processor between programs.
# <<< HIDE
