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


def batched(iterable: Iterable[T], n: int, drop_last: bool = False) -> Iterator[list[T]]:
    # TODO: your code here
    raise NotImplementedError


def num_batches(num_items: int, n: int, drop_last: bool = False) -> int:
    # TODO: your code here
    raise NotImplementedError
