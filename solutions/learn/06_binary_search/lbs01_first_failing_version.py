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

# >>> HIDE
HINTS = [
    "Part 2: the answer is a version number from 1 to n, or 'none fails'. In the lesson the range was 0 to n, "
    "and n stood for 'no position passes'. Shift that by one.",
    "Part 2 is `lo, hi = 1, n + 1`. The number n + 1 stands for 'no version fails'. It is never handed to "
    "`passes`, because mid is always smaller than hi.",
    "Part 4: the test of the lesson is 'does mid FAIL?', and `passes(mid)` is its opposite. If `passes(mid)` is "
    "True, mid and everything before it pass, so the first failure is to the right: `lo = mid + 1`. "
    "Otherwise mid could be the first failure: `hi = mid`.",
    "Part 5: `return lo if lo <= n else None`.",
]
# <<< HIDE


def first_failing(n: int, passes: Callable[[int], bool]) -> int | None:
    # 1. The test: "version v fails". Along the versions its answers run no, ..., no, yes, ..., yes.
    # 2. Set the range: give `lo` and `hi` their starting values. The answer is one of the numbers from lo to
    #    hi, both included, and the largest of them must stand for "no version fails".
    # >>> SOLUTION
    lo, hi = 1, n + 1
    # <<< SOLUTION
    while lo < hi:
        mid = (lo + hi) // 2  # 3. look at the middle: lo <= mid < hi
        # 4. Throw away a half, using `passes(mid)`. Whichever branch runs, the range must get smaller.
        # >>> SOLUTION
        if passes(mid):
            lo = mid + 1  # mid passes, and so does everything before it: the first failure is to the right
        else:
            hi = mid  # mid fails: it could be the first failure, so keep it
        # <<< SOLUTION
    # 5. lo == hi: the boundary. Return it, or None if it is the number that stands for "no version fails".
    # >>> SOLUTION
    return lo if lo <= n else None
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(log n) calls of `passes`, O(1) space. The range holds n + 1 numbers at the start and each round
#   halves it: 19 or 20 calls for a million versions.
# The two twists:
#   * The range does not have to start at 0. It is "every possible answer, plus one number that means none":
#     1 to n + 1 here.
#   * `passes` runs yes, ..., yes, no, ..., no. The template wants a test that runs no, ..., no, yes, ..., yes,
#     so the test is "not passes(v)", and the two moves swap places compared with `if ok(mid): hi = mid`.
# The invariant, in the words of this problem: every version before lo passes, every version from hi on fails
#   (or hi is n + 1). When lo meets hi, that number is the first failure, or n + 1.
# Classic bugs:
#   * `lo, hi = 1, n`: "no version fails" has no number of its own, so the function returns n when every
#     version passes.
#   * `lo, hi = 0, n`: version 0 does not exist, and mid can become 0.
#   * `hi = mid - 1` in the failing branch: throws away a version that could be the first failure.
# This is how `git bisect` finds the commit that broke a build.
# <<< HIDE
