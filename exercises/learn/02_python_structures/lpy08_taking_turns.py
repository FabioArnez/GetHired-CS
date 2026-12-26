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


def finish_order(work: list[int], turn: int) -> list[int]:
    # TODO: your code here
    raise NotImplementedError
