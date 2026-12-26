"""alg77 · Jump Game  (medium · 20 min)

Pattern: greedy, track the furthest reachable index               Similar: LeetCode 55
Why it matters: the textbook case where the obvious DP is O(n^2) but one invariant makes it
O(n). Interviewers want you to state the invariant ("the reachable indices always form a
prefix") because that sentence IS the correctness proof.

Problem
-------
You stand on index 0 of a list `nums` of non-negative integers. From index i you may jump
forward to any index i + 1, ..., i + nums[i] (a jump of length 0 is useless). Return True if
the last index can be reached, and False otherwise.

Examples
--------
    can_jump([1, 3, 0, 0, 2])  ->  True      0 -> 1 -> 4 (jumping over the zeros)
    can_jump([2, 1, 0, 3])     ->  False     every route gets stuck on index 2, whose value is 0
    can_jump([0])              ->  True      already at the last index
    can_jump([1, 0, 1])        ->  False

Constraints
-----------
1 <= len(nums) <= 10^5, 0 <= nums[i] <= 10^5.

Aim for
-------
O(n) time and O(1) extra space. (The DP "reachable[j] for every j up to i + nums[i]" is
O(n * max(nums)) and too slow for the large tests.)
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "If index i is reachable, is every index before i reachable too? What does that say about the "
    "shape of the set of reachable indices?",
    "It is always a prefix [0, reach]. So one number describes it: the furthest index reachable so far.",
    "Scan i = 0, 1, ...: if i > reach you are stuck (return False); otherwise reach = max(reach, "
    "i + nums[i]). Return True once reach >= len(nums) - 1.",
]
# <<< HIDE


def can_jump(nums: list[int]) -> bool:
    # >>> SOLUTION
    last = len(nums) - 1
    reach = 0  # invariant: every index in [0, reach] is reachable, and nothing beyond it (yet)
    for i, x in enumerate(nums):
        if i > reach:
            return False  # a gap: index i (and so everything after) cannot be reached
        reach = max(reach, i + x)
        if reach >= last:
            return True
    return True  # only reached for len(nums) == 0, which the constraints exclude
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Why the reachable set is a prefix: if you can land on j, you jumped there from some i < j
#   with i + nums[i] >= j, and that same jump could have stopped at any index between i and j.
#   So "reachable" is fully described by its right end, `reach`.
#
# Complexity: O(n) time, O(1) space.
#
# Equivalent backward greedy: goal = last; for i from last - 1 down to 0: if i + nums[i] >= goal:
#   goal = i. Answer: goal == 0. ("Can I reach the goal from i?" moves the goal leftwards.)
#
# Common bugs:
#   * Checking `nums[i] == 0` and returning False: a zero is only fatal if you cannot jump OVER it.
#   * Forgetting the i > reach check, so the scan continues past an unreachable gap.
#   * The O(n * max) marking DP on inputs like [10^5] * 10^5.
#
# Follow-ups interviewers ask:
#   * Minimum number of jumps (Jump Game II, LeetCode 45)?  BFS by layers without a queue: keep
#     the end of the current layer and the furthest reach from it; when i passes the layer end,
#     jumps += 1 and the layer end becomes the furthest reach. O(n).
#   * Jumps in both directions, i + nums[i] or i - nums[i] (LeetCode 1306)?  Plain BFS/DFS on the
#     graph: the prefix argument no longer holds.
#   * Why greedy is safe here, when it fails for coin change (alg69)?  Here a larger reach
#     dominates a smaller one (it contains it), so keeping only the max loses nothing.
# Related: alg76 (Kadane, another one-pass invariant), alg83 (scan with a running max).
# <<< HIDE
