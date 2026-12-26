# Two pointers

**The idea:** keep two indices into the array and move them according to a rule, so that each step
**discards** positions that cannot be part of the answer. Each pointer moves at most n times, so the scan
is O(n), usually with O(1) extra space.

## How to recognise it

- The input is **sorted**, or you are allowed to sort it (pairs, triplets, "closest to target").
- You compare or combine elements **from both ends**: palindromes, containers, "pair with sum".
- The problem asks for **O(1) extra space** or an **in-place** change (remove, dedup, partition).
- You **merge** two sorted sequences.

If the question is about a **contiguous window** with a condition (longest substring with at most k ...),
that is the sliding-window variant: `03_sliding_window`.

## Two flavours

**Opposite ends (converging).** `lo` starts at 0, `hi` at n - 1, and they move toward each other.

```python
lo, hi = 0, len(a) - 1
while lo < hi:
    s = a[lo] + a[hi]
    if s == target:
        return [lo, hi]
    if s < target:
        lo += 1          # a[lo] is too small even with the largest partner: discard it
    else:
        hi -= 1          # a[hi] is too big even with the smallest partner: discard it
```

**Same direction (reader / writer).** `read` scans everything; `write` marks where the next kept element
goes. In-place filtering in O(n) time and O(1) space.

```python
write = 0
for read in range(len(a)):
    if keep(a[read]):          # dedup a sorted array: write == 0 or a[read] != a[write - 1]
        a[write] = a[read]
        write += 1
del a[write:]                  # or return write, the new length
```

**Fix one, then two pointers** (3Sum and friends): sort, loop over the first element, and run the
converging walk on the rest. O(n^2) total.

**Merging** two sorted lists: one pointer per list, always advance the one with the smaller head.

## Say why it is correct

Interviewers often ask *why moving a pointer cannot skip the answer*. The answer always has the same shape:

> "If `a[lo] + a[hi] < target`, then `a[lo]` plus any remaining partner is also too small, because the
> partners are all `<= a[hi]`. So `lo` is in no solution and I can drop it."

For Container With Most Water (alg12) the argument is about the shorter line; for Trapping Rain Water
(alg13) it is about which side's maximum is known to be the limiting one. Practise saying these.

## Common bugs

- **`while lo <= hi`** when an element must not pair with itself (use `<`). Decide deliberately.
- **Not moving any pointer** in some branch (for example after a match): an infinite loop.
- **Duplicates**: in 3Sum, skip equal values for the fixed element *and* after recording a match, or you
  report the same triplet twice. Skipping too eagerly (before checking) loses valid answers.
- **Moving the wrong pointer** (alg12: moving the taller side can discard the optimum).
- **Sorting destroys indices.** If you must return original indices, sort `(value, index)` pairs.
- **Mutating the caller's list** with an in-place sort when the problem did not allow it; use `sorted(...)`.
- **Greedy at a mismatch** (alg09): when two options exist, try both if each costs O(n).

## Exercises (easiest first)

| id | Title | Difficulty | Target |
|---|---|---|---|
| alg09 | Valid Palindrome with One Deletion | easy | 15 min |
| alg10 | Two Sum on a Sorted Array | medium | 15 min |
| alg12 | Container With Most Water | medium | 20 min |
| alg11 | 3Sum | medium | 30 min |
| alg13 | Trapping Rain Water | hard | 35 min |

Compare alg10 with alg01 (Two Sum on unsorted input, hash map): same question, and the input's
sortedness decides whether you trade memory for time or get O(1) space for free. alg13 also builds on the
prefix/suffix idea of alg06.
