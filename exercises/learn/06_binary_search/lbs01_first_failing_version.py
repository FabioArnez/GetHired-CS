"""lbs01 · First Failing Version  (easy · 8 min)

Lesson: Find the boundary: the first position where a test turns true (learn/06_binary_search)
Kind: complete the missing lines. The loop is given.

Problem
-------
A program has versions numbered 1 to `n`. At some version a bug went in and it was never taken out: every
version before that one passes the check, and that version and every later one fail it. `passes(v)` runs the
check on version `v` (1 <= v <= n) and returns True or False. One call is slow, so make as few calls as you can.

Return the number of the first version that fails, or `None` if all `n` versions pass.

Two things differ from the loop of the lesson. The versions are numbered from 1, not from 0. And the function
you are given answers "does it pass?", which runs yes, ..., yes, no, ..., no along the versions: decide what
that means for the half you throw away.

Examples
--------
    first_failing(6, passes)  ->  4      when versions 4, 5 and 6 fail
    first_failing(6, passes)  ->  1      when every version fails
    first_failing(6, passes)  ->  None   when every version passes
    first_failing(0, passes)  ->  None   (there is no version to check)

Aim for
-------
O(log n) calls of `passes`: at most 20 for a million versions. Never call it with a number outside 1..n.
"""

from __future__ import annotations

from collections.abc import Callable


def first_failing(n: int, passes: Callable[[int], bool]) -> int | None:
    # 1. The test: "version v fails". Along the versions its answers run no, ..., no, yes, ..., yes.
    # 2. Set the range: give `lo` and `hi` their starting values. The answer is one of the numbers from lo to
    #    hi, both included, and the largest of them must stand for "no version fails".
    # TODO: your code here
    raise NotImplementedError
    while lo < hi:
        mid = (lo + hi) // 2  # 3. look at the middle: lo <= mid < hi
        # 4. Throw away a half, using `passes(mid)`. Whichever branch runs, the range must get smaller.
        # TODO: your code here
        raise NotImplementedError
    # 5. lo == hi: the boundary. Return it, or None if it is the number that stands for "no version fails".
    # TODO: your code here
    raise NotImplementedError
