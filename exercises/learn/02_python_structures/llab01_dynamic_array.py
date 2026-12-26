"""llab01 · Build a Dynamic Array  (medium · 35 min)

Lesson: Lab: build a dynamic array (learn/02_python_structures)
Kind: build it, step by step. Do the steps in order and run the tests after each one.

Problem
-------
Write the class `DynamicArray`: a row of values that can grow, as a Python list can, built on a block with a
fixed number of slots.

The block is a list made with `[None] * capacity`. On the block you may read a slot (`block[i]`), write a slot
(`block[i] = x`) and ask `len(block)`, and nothing else: no `append`, `insert`, `pop`, `extend` or `remove`, no
`+`, no slice and no `del`. Those are the operations you are building. One of the tests reads your code and
checks this.

Interface. n is the number of values in the array.

    DynamicArray()     an empty array on a block of 4 slots
    len(a)             the number of values (not the number of slots)                     O(1)
    a.capacity()       the number of slots of the current block, spare ones included      O(1)
    a.append(x)        put x after the last value; returns None                           O(1) amortized
                       If the block is full: first make a block with twice as many slots and copy every
                       value into it. So the capacity goes 4, 8, 16, ... It never shrinks.
    a.get(i)           the value at index i                                               O(1)
    a.set(i, x)        replace the value at index i by x; returns None                    O(1)
    a.pop()            remove the last value and return it                                O(1)
    a.insert(i, x)     put x at index i; the values from index i on move one slot to      O(n - i)
                       the right. i may be 0 to len(a), and insert(len(a), x) is an append. A full block
                       grows as in append. Returns None.
    a.delete(i)        remove the value at index i and return it; the values after it     O(n - i)
                       move one slot to the left

Errors. An index is valid when 0 <= i < len(a) (for insert: 0 <= i <= len(a)). `get`, `set`, `insert` and
`delete` raise `IndexError` for every other index. Negative indices are NOT supported: `a.get(-1)` raises
`IndexError`. `pop` raises `IndexError` on an empty array. (The index checks are step 4: before that step the
tests only use valid indices.)

Any value can be stored, `None` included.

Examples
--------
    a = DynamicArray()
    a.append(7); a.append(3); a.append(9)
    len(a)            ->  3
    a.get(1)          ->  3
    a.set(1, 8)                    the array holds 7, 8, 9
    a.insert(0, 5)                 5, 7, 8, 9
    a.capacity()      ->  4
    a.append(6)                    the block was full: 5, 7, 8, 9, 6 on a block of 8 slots
    a.capacity()      ->  8
    a.delete(1)       ->  7        5, 8, 9, 6
    a.pop()           ->  6        5, 8, 9
    a.get(3)          ->  IndexError (slot 3 exists, but it is a spare slot)

Aim for
-------
The costs in the interface. Keep two fields: the block, and the number of slots in use.
"""

from __future__ import annotations

from typing import Any

STEPS = [
    "`__init__`, `__len__` and `capacity`: an empty array on a block of 4 slots",
    "`append` while there is room, and `get`: the values sit in slots 0 to len - 1",
    "growth: `append` to a full block first moves every value to a block twice as large",
    "`set`, and index checks in `get` and `set`: `IndexError` outside 0 to len - 1",
    "`pop`: remove and return the last value (`IndexError` when empty)",
    "`insert` and `delete`: the values after index i shift by one slot",
]


class DynamicArray:
    # --- step 1
    def __init__(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def __len__(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    def capacity(self) -> int:
        # TODO: your code here
        raise NotImplementedError

    # --- step 2 (and step 3: growth)
    def append(self, x: Any) -> None:
        # TODO: your code here
        raise NotImplementedError

    # --- step 2 (and step 4: the index check)
    def get(self, i: int) -> Any:
        # TODO: your code here
        raise NotImplementedError

    # --- step 4
    def set(self, i: int, x: Any) -> None:
        # TODO: your code here
        raise NotImplementedError

    # --- step 5
    def pop(self) -> Any:
        # TODO: your code here
        raise NotImplementedError

    # --- step 6
    def insert(self, i: int, x: Any) -> None:
        # TODO: your code here
        raise NotImplementedError

    def delete(self, i: int) -> Any:
        # TODO: your code here
        raise NotImplementedError
