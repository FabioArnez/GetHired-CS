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
O(1) per operation (not amortised, not "min() over the list"), O(n) space.
"""

from __future__ import annotations


class MinStack:
    def __init__(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def push(self, x: int) -> None:
        # TODO: your code here
        raise NotImplementedError

    def pop(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    def top(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    def get_min(self) -> int:
        # TODO: your code here
        raise NotImplementedError
