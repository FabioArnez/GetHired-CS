# 05 · Binary search

Binary search is not "search in a sorted array". It is: **find the boundary of a monotone
predicate** in O(log n) evaluations. Sorted arrays are just the most common source of monotone
predicates.

## Recognise it

- The input is sorted (or sorted and rotated), and O(log n) is expected.
- The question is "the first / last position where…", "how many elements are ≤ x", "where would x
  be inserted".
- **Binary search on the answer**: "the minimum speed / capacity / threshold such that a check
  passes", where the check is monotone (if x works, every larger x works). The answer range can be
  huge (1..10⁹) even though the input is small. Same move as "largest batch size that fits in
  memory" or "smallest threshold with FPR ≤ 5 %".
- A predicate you can evaluate that goes `False … False True … True`.

## Template A: exact match, closed interval (alg25, alg27)

```python
lo, hi = 0, len(nums) - 1         # invariant: if target is present, it is in nums[lo..hi]
while lo <= hi:                   # [lo, hi] non-empty
    mid = (lo + hi) // 2
    if nums[mid] == target:
        return mid
    if nums[mid] < target:
        lo = mid + 1              # mid is excluded on both sides...
    else:
        hi = mid - 1              # ...so the range always shrinks
return -1                         # (lo is now the insertion point)
```

## Template B: first True, half-open (alg26, alg28, alg29) — memorise this one

```python
def first_true(lo, hi, pred):
    """Smallest x in [lo, hi) with pred(x) True, or hi if there is none.
    Requires pred to be False...False True...True on [lo, hi)."""
    while lo < hi:
        mid = (lo + hi) // 2
        if pred(mid):
            hi = mid              # mid may be the answer: keep it
        else:
            lo = mid + 1          # mid is False: the answer is to its right
    return lo
```

Invariant: everything left of `lo` is False, everything from `hi` onwards is True (or out of range).
It terminates because `mid < hi`, so both updates shrink `[lo, hi)`.

- lower bound (`bisect_left`): `first_true(0, n, lambda i: nums[i] >= x)`
- upper bound (`bisect_right`): `first_true(0, n, lambda i: nums[i] > x)`
- **last** index where `pred` is True (pred is `True…True False…False`): `first_true(..., not pred) - 1`
- minimum of a rotated array: `first_true(0, n, lambda i: nums[i] <= nums[-1])`

## Binary search on the answer (alg29)

1. Say what the answer ranges over, e.g. speeds `1 .. max(piles)`.
2. Write `feasible(x)` and argue it is monotone.
3. `first_true(lo, hi + 1, feasible)`; the cost is O(log(range) · cost of feasible).
4. Real-valued answers: bisect for a fixed number of iterations (e.g. 60) or until `hi - lo < eps`.

## Python notes

- `bisect.bisect_left(a, x)` / `bisect.bisect_right(a, x)` implement template B on lists. Use them in
  real code (alg30 does); in an interview, be able to write them.
- `(lo + hi) // 2` never overflows in Python. In C/Java write `lo + (hi - lo) / 2`.
- `list.index`, `in` and `min()` are O(n) even though they run in C.

## Common bugs

- **Mixing templates**: `while lo <= hi` with `hi = mid`, or `while lo < hi` with `hi = len - 1` when
  the answer can be "none". Pick one template per problem and keep its invariant.
- **Infinite loop**: `lo = mid` with `mid = (lo + hi) // 2` never moves when `hi = lo + 1`.
- Forgetting the "not found" case: template B returns `hi` (often `len(nums)`), check before indexing.
- Predicate that is not monotone (e.g. comparing with `nums[lo]` in a rotated array).
- "Find one match, then walk left/right": O(n) when every element equals the target.

## Exercises (easiest first)

| id | Problem | Level | Target |
|---|---|---|---|
| alg25 | Binary Search | easy | 10 min |
| alg26 | First and Last Position of a Target | medium | 20 min |
| alg28 | Minimum of a Rotated Sorted Array | medium | 20 min |
| alg27 | Search in a Rotated Sorted Array | medium | 25 min |
| alg29 | Koko Eating Bananas (binary search on the answer) | medium | 25 min |
| alg30 | Random Pick with Weight (prefix sums + bisect = inverse-CDF sampling) | medium | 25 min |

Start with `python gym.py start alg25`. Timing tests stop after about one second and say how many
calls finished: if they fail, your answer is right but not O(log n).
