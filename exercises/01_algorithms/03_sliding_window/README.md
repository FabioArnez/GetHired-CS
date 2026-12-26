# 03 · Sliding window

Turn an O(n²) scan over all subarrays `(i, j)` into O(n) by moving two indices, `left` and `right`,
only forwards, and keeping a small summary of the current window (a count, a sum, a dict of counts,
a deque).

## Recognise it

- The input is a **sequence** (array or string) and the question is about a **contiguous** piece of it:
  "longest / shortest substring such that…", "maximum of every window of size k", "best time to…".
- There is a validity condition on the window, and it is **monotone**: if a window is valid, every
  smaller window inside it is valid too (or, for "shortest" problems, every larger window is valid).
  That monotonicity is what lets `left` move forwards only.
- The brute force would be "for every start i, for every end j…" and you can already see that most of
  the work is repeated between neighbouring windows.

When it does **not** work: sums with negative numbers ("subarray sum equals k" with negatives) break
monotonicity. Use prefix sums + a hash map there instead (alg08).

## Templates

**Longest valid window** (alg15, alg16): expand, then shrink while invalid, then record.

```python
left = 0
best = 0
state = ...                      # counts / set / sum describing s[left:right+1]
for right, x in enumerate(s):
    add x to state
    while window is invalid:     # shrink until valid again
        remove s[left] from state
        left += 1
    best = max(best, right - left + 1)
```

**Shortest valid window** (alg17): expand, then shrink while valid, recording before each shrink.

```python
for right, x in enumerate(s):
    add x to state
    while window is valid:
        best = min(best, right - left + 1)   # record BEFORE removing s[left]
        remove s[left] from state
        left += 1
```

**Fixed size k**: add `s[right]`, and once `right >= k` remove `s[right - k]`; record when `right >= k - 1`.

**Window maximum / minimum** (alg18): a monotonic deque of indices.

```python
from collections import deque

dq = deque()                     # indices; values decreasing from front to back
for i, x in enumerate(nums):
    while dq and nums[dq[-1]] <= x:
        dq.pop()                 # dominated: can never be a maximum again
    dq.append(i)
    if dq[0] <= i - k:
        dq.popleft()             # the front slid out of the window
    if i >= k - 1:
        out.append(nums[dq[0]])
```

**Degenerate window** (alg14): sometimes the only state you need is "the best left edge so far"
(a running minimum). You jump `left` directly instead of shrinking step by step.

## Why it is O(n) (say this out loud)

`right` advances n times. `left` also only advances, and never past `right`, so the inner `while`
runs at most n times **in total** over the whole loop, not n times per step. Amortised O(1) per step.
The same argument covers the deque: each index is appended once and popped at most once.

## Common bugs

- Window length off by one: it is `right - left + 1`.
- Forgetting to update the state when `left` moves (decrement the count of `s[left]` **before**
  `left += 1`).
- Moving `left` backwards when jumping with a "last seen" index (`"abba"` in alg15): only jump if the
  previous occurrence is inside the window.
- Recording the answer at the wrong moment (after shrinking in a "shortest" problem records an
  invalid window).
- Checking validity by comparing two whole dictionaries at every step: fine for small alphabets, but
  know the O(1) trick (a single `missing` counter in alg17).
- `list.pop(0)` is O(n): use `collections.deque`.

## Exercises (easiest first)

| id | Problem | Level | Target |
|---|---|---|---|
| alg14 | Best Time to Buy and Sell Stock | easy | 15 min |
| alg15 | Longest Substring Without Repeating Characters | medium | 20 min |
| alg16 | Longest Repeating Character Replacement | medium | 25 min |
| alg18 | Sliding Window Maximum (monotonic deque) | hard | 30 min |
| alg17 | Minimum Window Substring | hard | 35 min |

Start with `python gym.py start alg14`. The large-input tests use doubling sizes with a time budget:
if one of them fails with "… s spent by n = …", your answer is correct but not O(n).
