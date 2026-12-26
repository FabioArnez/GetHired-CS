"""py09 · Batching Iterator  (easy · 10 min)

Skills: generators, iter() + itertools.islice, walrus operator, ceiling division    Similar: torch DataLoader
Why it matters: every training loop batches a stream of examples. Writing a lazy batcher shows
you understand iterators vs lists, and the drop_last flag and batch-count arithmetic are the
same decisions you make when configuring a DataLoader.

Problem
-------
  * batched(iterable: Iterable[T], n: int, drop_last: bool = False) -> Iterator[list[T]]
      A generator yielding consecutive batches (each a new list) of n items. The last batch may
      be shorter; skip it when drop_last is True. It must be lazy: read only the items needed
      for the batch being produced, so it works on generators and huge files.
      n < 1 raises ValueError (at the latest when the first batch is requested).
      Do not use itertools.batched (Python 3.12+); write it yourself.
  * num_batches(num_items: int, n: int, drop_last: bool = False) -> int
      How many batches batched(range(num_items), n, drop_last) yields, computed with integer
      arithmetic only (no loops, no floats, no math.ceil).

Examples
--------
    list(batched(range(7), 3))                   ->  [[0, 1, 2], [3, 4, 5], [6]]
    list(batched(range(7), 3, drop_last=True))   ->  [[0, 1, 2], [3, 4, 5]]
    list(batched("abcd", 2))                     ->  [['a', 'b'], ['c', 'd']]
    list(batched([], 4))                         ->  []
    num_batches(7, 3)                            ->  3
    num_batches(7, 3, drop_last=True)            ->  2

Constraints
-----------
num_items >= 0 (may be huge, e.g. 10^18), n >= 1 for num_batches.

Aim for
-------
O(n) memory for batched (one batch at a time), O(1) for num_batches.
"""

from __future__ import annotations

from collections.abc import Iterable, Iterator
from itertools import islice
from typing import TypeVar

T = TypeVar("T")

# >>> HIDE
HINTS = [
    "Call it = iter(iterable) ONCE. Slicing a list with islice restarts from the beginning every time; "
    "slicing the same iterator continues where it stopped.",
    "while batch := list(islice(it, n)): ...  An empty batch means the input is exhausted.",
    "Ceiling division with integers: (a + b - 1) // b, or -(-a // b). Floor division a // b is "
    "already the drop_last answer.",
]
# <<< HIDE


def batched(iterable: Iterable[T], n: int, drop_last: bool = False) -> Iterator[list[T]]:
    # >>> SOLUTION
    if n < 1:
        raise ValueError(f"batch size must be >= 1, got {n}")
    it = iter(iterable)  # one shared iterator: each islice continues where the last one stopped
    while batch := list(islice(it, n)):  # [] (falsy) once the input is exhausted
        if drop_last and len(batch) < n:
            return  # the partial last batch is dropped
        yield batch
    # <<< SOLUTION


def num_batches(num_items: int, n: int, drop_last: bool = False) -> int:
    # >>> SOLUTION
    if drop_last:
        return num_items // n
    return (num_items + n - 1) // n  # ceil(num_items / n), exact for any size of int
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(N) total time, O(n) memory for batched (one batch alive at a time).
# The iter() bug: islice(some_list, n) always starts at index 0, so without it = iter(...)
#   a list input yields its first batch forever (infinite loop). Generators hide the bug,
#   because they are their own iterators. Test with BOTH a list and a generator.
# Generator subtlety: because batched is a generator function, `batched([1], 0)` runs no
#   code; the ValueError appears at the first next(). If you need the error at call time,
#   validate in a plain function that then returns an inner generator.
# Why floats are wrong for counting: (10**18 + 1) / 3 is a float with ~16 significant
#   digits, so math.ceil of it can be off by one or more. Integer // is exact for any size.
#   -(-a // b) works because // floors toward minus infinity.
# The walrus := assigns inside an expression (3.8+); here it removes the usual
#   "batch = ...; while batch: ...; batch = ..." duplication.
# DataLoader link: len(loader) == num_batches(len(dataset), batch_size, drop_last). drop_last
#   avoids a small final batch (noisy gradient, BatchNorm with batch size 1 errors).
# Follow-ups: shuffle each epoch without loading everything (a shuffle buffer, as in
#   tf.data / webdataset); sliding windows (py12, deque(maxlen=k)); itertools.batched in 3.12
#   yields tuples and has no drop_last (3.13 added strict=True, which raises instead).
# <<< HIDE
