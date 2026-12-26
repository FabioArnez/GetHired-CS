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
        # TODO: your code here
        raise NotImplementedError
    # 3. the ring: use `total` to decide whether any station works, and return the answer
    # TODO: your code here
    raise NotImplementedError
