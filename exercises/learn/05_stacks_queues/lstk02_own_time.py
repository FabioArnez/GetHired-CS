"""lstk02 · The Time a Task Spends on Itself  (easy · 15 min)

Lesson: A stack for what is still open (learn/05_stacks_queues)
Kind: write it yourself.

Problem
-------
A program logs its tasks. `log` is a list of events in time order:

  * `("start", name, t)`: the task `name` starts at time `t`;
  * `("end", name, t)`: it ends at time `t`.

Tasks nest: a task that starts while another one is running ends before that one ends. The log is correct:
every "end" belongs to the most recent task that is still running, and every task ends. A name may occur
several times, and a task may even run inside a task of the same name.

The own time of a task is the time during which it was the innermost running task: the time from its start
to its end, minus the whole duration of every task that ran directly inside it.

Return a list of `(name, own_time)` pairs, one for each task, in the order in which the tasks end.

Examples
--------
    own_times([("start", "a", 0), ("start", "b", 2), ("end", "b", 5), ("end", "a", 9)])
        ->  [("b", 3), ("a", 6)]
            a ran from 0 to 9. For 3 of those 9 units b was running inside it.

    own_times([("start", "a", 0), ("start", "b", 1), ("start", "c", 2),
               ("end", "c", 4), ("end", "b", 7), ("end", "a", 8)])
        ->  [("c", 2), ("b", 4), ("a", 2)]
            b lasted 6 and c took 2 of them. a lasted 8 and b took 6 of them: c is inside b, so it is
            already part of b's 6 and is not taken off a second time.

    own_times([("start", "a", 0), ("start", "b", 1), ("end", "b", 2), ("start", "b", 4), ("end", "b", 7),
               ("end", "a", 10)])
        ->  [("b", 1), ("b", 3), ("a", 6)]

    own_times([])  ->  []

Constraints
-----------
0 <= len(log) <= 2 * 10^5. Times are integers and never decrease along the log.

Aim for
-------
O(n) time, one pass. O(n) extra space for the tasks that are still running.
"""

from __future__ import annotations


def own_times(log: list[tuple[str, str, int]]) -> list[tuple[str, int]]:
    # TODO: your code here
    raise NotImplementedError
