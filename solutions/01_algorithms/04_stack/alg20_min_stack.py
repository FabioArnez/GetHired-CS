"""alg20 · Min Stack  (medium · 20 min)

Pattern: augment each stack entry with a summary of everything below it     Similar: LeetCode 155
Why it matters: a small data-structure design question. The idea - store, next to each element,
an aggregate of the prefix it sits on - is the same one behind prefix sums, running maxima in
monotonic structures and "undo" stacks. Interviewers check that every operation is truly O(1).

Problem
-------
Implement a class `MinStack` with:

  * `MinStack()`          - an empty stack.
  * `push(x: int) -> None` - put x on top.
  * `pop() -> int`        - remove the top element and return it.
  * `top() -> int`        - return the top element without removing it.
  * `get_min() -> int`    - return the smallest element currently in the stack.

Every operation must run in O(1) time. `pop`, `top` and `get_min` are never called on an empty
stack. Values may repeat and may be negative.

Examples
--------
    s = MinStack()
    s.push(5); s.push(2); s.push(7)
    s.get_min()  ->  2
    s.pop()      ->  7
    s.push(1)
    s.get_min()  ->  1
    s.pop()      ->  1
    s.top()      ->  2
    s.get_min()  ->  2

Constraints
-----------
Up to 10^5 operations in total.

Aim for
-------
O(1) per operation (not amortized, not "min() over the list"), O(n) space.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Scanning for the minimum is O(n). What would you need to remember so that, after any pop, the new "
    "minimum is known immediately?",
    "The minimum of the stack only depends on which elements are below the top. Store it alongside each "
    "element when you push.",
    "Push (x, min(x, previous minimum)) as a pair. get_min reads the pair on top; pop just removes it, and "
    "the pair underneath already holds the older minimum.",
]
# <<< HIDE


class MinStack:
    def __init__(self) -> None:
        # >>> SOLUTION
        # Each entry is (value, minimum of this value and everything below it).
        self._items: list[tuple[int, int]] = []
        # <<< SOLUTION

    def push(self, x: int) -> None:
        # >>> SOLUTION
        current_min = x if not self._items else min(x, self._items[-1][1])
        self._items.append((x, current_min))
        # <<< SOLUTION

    def pop(self) -> int:
        # >>> SOLUTION
        return self._items.pop()[0]  # the entry below still stores the older minimum
        # <<< SOLUTION

    def top(self) -> int:
        # >>> SOLUTION
        return self._items[-1][0]
        # <<< SOLUTION

    def get_min(self) -> int:
        # >>> SOLUTION
        return self._items[-1][1]
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(1) per operation, O(n) space (two ints per element).
# Variant with two stacks: a normal stack plus a stack of minima that you push to only when
#   x <= current min (note the <=), and pop from when the popped value == current min. It saves
#   space when the minimum rarely changes, but the `<` vs `<=` detail is a classic bug: with `<`,
#   pushing 0, 1, 0 and popping once loses the minimum 0.
# Space-optimal trick (worth mentioning, rarely worth writing): store x - min encoded values so
#   a single stack and one variable suffice; it is error-prone and overflow-prone in other languages.
# Common bugs:
#   * get_min() = min(self.items): O(n), fails the "O(1)" requirement.
#   * Keeping a single `self.min` variable: after popping the minimum you do not know the next one.
#   * pop() forgetting to return the value.
# Follow-ups interviewers ask:
#   * Max stack with pop_max (LeetCode 716)?  Needs more than this: a sorted structure or heap with
#     lazy deletion plus a doubly linked list.
#   * Min of a QUEUE in O(1) amortized?  Two min-stacks (inbox/outbox): the "two stacks make a queue"
#     trick; the same idea gives a sliding-window minimum (compare with the deque in alg18).
# <<< HIDE
