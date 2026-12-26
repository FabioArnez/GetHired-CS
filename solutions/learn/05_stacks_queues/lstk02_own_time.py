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

# >>> HIDE
HINTS = [
    "An 'end' closes the most recent task that is still running, so the running tasks wait on a stack. What "
    "does an 'end' need from the entry it pops? The start time, and one more number.",
    "The extra number is a partial result: the time that nested tasks have used inside this task so far. "
    "Push `[t, 0]` at a start.",
    "At an end: `started, nested = stack.pop()`, `whole = t - started`, and the own time is `whole - nested`.",
    "One more line, and it is the twist: the task that has ended ran inside the task that is on top now. If "
    "the stack is not empty, add `whole` to that entry: `stack[-1][1] += whole`.",
]
# <<< HIDE


def own_times(log: list[tuple[str, str, int]]) -> list[tuple[str, int]]:
    # >>> SOLUTION
    stack: list[list[int]] = []  # one entry per running task: [start time, time used by the tasks inside it]
    result: list[tuple[str, int]] = []
    for kind, name, t in log:
        if kind == "start":
            stack.append([t, 0])  # an opener waits, with an empty partial result
        else:
            started, nested = stack.pop()  # the closer pops what it needs
            whole = t - started
            result.append((name, whole - nested))
            if stack:
                stack[-1][1] += whole  # the task around this one must not count this time as its own
    return result
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space (the stack is as deep as the nesting).
# The twist: a stack entry holds a partial result that is updated while it waits. When a task ends, its
#   whole duration is handed to the entry below it. That is the same move as in the lesson's `expand`: pop,
#   finish the piece, and combine it into the piece that was waiting.
# Why `whole` and not the own time is handed down: the outer task loses all the time during which the inner
#   one was running, including the time the inner one spent in its own nested tasks.
# The entries are lists, not tuples, because `stack[-1][1] += whole` changes an entry in place.
# A second way, also O(n): remember the time of the previous event. At every event, the time since the
#   previous event belongs to the task that is on top of the stack at that moment.
# The slow way: for each "end", walk back through the log to find its "start" and add up the nested
#   durations on the way. That is O(n^2) on a deeply nested log.
# Related in the gym: alg21 and alg24 keep partial results on a stack in the same way.
# <<< HIDE
