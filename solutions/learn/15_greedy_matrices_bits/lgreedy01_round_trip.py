"""lgreedy01 · Round Trip on a Ring Road  (easy · 10 min)

Lesson: Greedy: one pass, one number carried along (learn/15_greedy_matrices_bits)
Kind: complete the missing lines. The loop and the three running numbers are given.

Problem
-------
A ring road has n petrol stations, numbered 0 to n - 1 in driving direction. At station `i` you can take on
`fuel[i]` litres. The leg from station `i` to the next station burns `cost[i]` litres, and the leg from the
last station leads back to station 0. You start at a station of your choice with an empty tank, which is large
enough to hold any amount, and you fill up at every station you come to, the first one included.

Return the number of a station from which you can drive once round the ring and arrive back where you
started, or `None` if no station works. If several stations work, return the one with the smallest number.

Arriving with exactly 0 litres is fine: the tank must never go below zero.

Examples
--------
    round_trip_start([1, 2, 6, 1], [3, 3, 2, 2])   ->  2      (from 2: tank 4, 3, 1, 0 after the four legs)
    round_trip_start([3, 1, 2], [2, 2, 2])         ->  0      (tank 1, 0, 0)
    round_trip_start([2, 3, 1], [3, 3, 2])         ->  None   (6 litres on offer, 8 needed)
    round_trip_start([0, 5], [2, 3])               ->  1      (station 0 fails on its first leg)
    round_trip_start([4], [4])                     ->  0

Constraints
-----------
1 <= len(fuel) == len(cost) <= 10^5. All amounts are whole numbers, 0 or more.

Aim for
-------
O(n) time and O(1) extra space: one pass, and no drive that is started again from a later station.

Similar: LeetCode 134
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Step 2 is the restart of the lesson: when `tank` is below zero after leg i, the candidate and every "
    "station up to i are out. Which station is the next candidate, and what is in its tank?",
    "`if tank < 0:` then `start = i + 1` and `tank = 0`.",
    "Step 3: on a ring every drive uses all n legs, whatever the start. What does `total` say when it is "
    "negative? Then no station can work.",
    "`if total < 0: return None`, otherwise `return start`. When the total is 0 or more, the last candidate "
    "always gets round: the Notes say why.",
]
# <<< HIDE


def round_trip_start(fuel: list[int], cost: list[int]) -> int | None:
    start = 0  # the candidate: the station the drive would begin at
    tank = 0  # what the candidate has left after the legs driven so far
    total = 0  # fuel taken on minus fuel burnt over all the legs, whatever the start
    for i in range(len(fuel)):
        gain = fuel[i] - cost[i]
        total += gain
        # 1. extend: the candidate drives leg i
        tank += gain
        # 2. test and restart: if the candidate ran dry on leg i, the next station becomes the candidate
        # >>> SOLUTION
        if tank < 0:
            start = i + 1
            tank = 0
        # <<< SOLUTION
    # 3. the ring: use `total` to decide whether any station works, and return the answer
    # >>> SOLUTION
    if total < 0:
        return None
    return start
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(1) extra space. Trying every start with a drive of its own is O(n^2).
# The twist was the ring. On a straight road the last candidate only has to get to the end of the list. On a
#   ring it also has to drive the legs that lie before it, and the pass never checks those. One more number
#   settles it: the total of fuel minus cost over all the legs.
# total < 0: every round trip drives all n legs, so it ends with a negative tank whatever the start. None.
# total >= 0: the last candidate works. Every stretch that the pass threw away ended with a negative tank,
#   so each of them loses fuel overall. The candidate's own stretch, from `start` to the end of the list,
#   therefore gains at least as much as all those stretches lose together. Driving on through them, the
#   candidate has enough spare fuel to pay for each one in turn (inside a stretch the tank of its old
#   candidate never went below zero before its last leg, so the spare fuel is only needed at the ends).
# Why the smallest number: every station before the final `start` was a candidate that ran dry, or lies
#   inside the stretch of one, and the skipping argument of the lesson rules both out.
# `start` can never be n when total >= 0: a restart on the last leg means that every stretch lost fuel,
#   which makes the total negative.
# Classic name: "Gas Station". The usual follow-up is "why is one pass enough on a ring?": answer with the
#   two facts above, the total and the stretches that each lose fuel.
# <<< HIDE
