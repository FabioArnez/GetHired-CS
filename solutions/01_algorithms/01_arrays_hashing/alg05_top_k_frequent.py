"""alg05 · Top K Frequent Elements  (medium · 20 min)

Pattern: counting + bucket sort by frequency (or a size-k heap)        Similar: LeetCode 347
Why it matters: "top k by some score" is everywhere (most common tokens, most confident
predictions, heavy hitters in logs). The interview hinge is beating O(n log n): a heap gives
O(n log k), and the observation "a frequency is at most n" gives O(n) with buckets.

Problem
-------
Given a list of integers `nums` and an integer k, return the k values that occur most often.

Ties: the input guarantees the answer is unique, i.e. the k-th most frequent value occurs
strictly more often than every value outside the answer. Values inside the answer may share a
count. Return the k values in any order.

Examples
--------
    top_k_frequent([4, 4, 4, 6, 6, 9], 2)       ->  [4, 6]
    top_k_frequent([7], 1)                      ->  [7]
    top_k_frequent([5, -1, 5, -1, 2, 5], 1)     ->  [5]
    top_k_frequent([1, 1, 2, 2, 3], 2)          ->  [1, 2]      (a tie inside the answer is fine)

Constraints
-----------
1 <= len(nums) <= 10^5, 1 <= k <= number of distinct values, answer unique as described.

Aim for
-------
O(n) time with bucket sort. Explain the O(n log k) heap alternative and when you would prefer it.
"""

from __future__ import annotations

# >>> HIDE
from collections import Counter

HINTS = [
    "Step 1 is always the same: count occurrences ({{Counter :: ++counts[x] in an unordered_map :: "
    "*counts.entry(x).or_insert(0) += 1 in a HashMap}}). Now you have m (value, count) pairs.",
    "Sorting the pairs by count is O(m log m). But a count is an integer between 1 and n: you can "
    "index by it.",
    "Make buckets[c] = list of values with count c (c from 0 to n). Walk c from n down to 1, collecting "
    "values until you have k.",
]
# <<< HIDE


def top_k_frequent(nums: list[int], k: int) -> list[int]:
    # >>> SOLUTION
    counts = Counter(nums)  # O(n)
    # A count is between 1 and len(nums), so it can be used as a list index: bucket sort.
    buckets: list[list[int]] = [[] for _ in range(len(nums) + 1)]
    for value, c in counts.items():
        buckets[c].append(value)
    out: list[int] = []
    for c in range(len(buckets) - 1, 0, -1):  # most frequent first
        for value in buckets[c]:
            out.append(value)
            if len(out) == k:
                return out
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time (count, fill buckets, one sweep), O(n) space for the buckets.
# Heap alternative: heapq.nlargest(k, counts, key=counts.get) is O(m log k) for m distinct
#   values and only O(k) extra beyond the Counter; better when the data is streamed or
#   n is huge but k is tiny. Counter.most_common(k) does exactly this internally.
# Sorting alternative: sorted(counts, key=counts.get, reverse=True)[:k], O(m log m). Always
#   an acceptable first answer; then offer the improvements.
# Ties: here the answer is unique by assumption, so any order is fine. If the problem asked
#   for a deterministic tie-break (say, smaller value first), the bucket sweep must sort
#   each bucket, or use a heap keyed by (-count, value). Ask the interviewer.
# Quickselect: O(m) average to find the k-th largest count and partition around it; the
#   "optimal" answer some interviewers fish for, but easy to get wrong live.
# Pitfalls: buckets sized len(set(nums)) instead of len(nums) + 1 (a count can be n);
#   returning (value, count) pairs instead of values; forgetting to stop at exactly k.
# Follow-ups: top k frequent words with alphabetical tie-break (py01); top k over a stream
#   that does not fit in memory (Count-Min sketch + heap, or Misra-Gries).
# Related: py05 (heaps), 08_heaps group.
# <<< HIDE
