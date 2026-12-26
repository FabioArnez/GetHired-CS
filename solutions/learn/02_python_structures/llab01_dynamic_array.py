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
    a.append(x)        put x after the last value; returns None                           O(1) amortised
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

# >>> HIDE
HINTS = [
    "Steps 1 and 2: two fields are enough. `self.slots = [None] * 4` is the block and `self.size = 0` counts the "
    "slots in use. The next free slot is always `self.slots[self.size]`, so an append writes there and adds 1 to "
    "`self.size`. `capacity()` is `len(self.slots)`.",
    "Step 3: when `self.size == len(self.slots)` there is no free slot. Make `bigger = [None] * (2 * len(self.slots))`, "
    "copy with a loop `bigger[i] = self.slots[i]` for every i below `self.size`, then tie the field to the new "
    "block: `self.slots = bigger`. After that the ordinary append goes ahead.",
    "Step 4: Python cannot do this check for you, because slot `size` exists (it is spare) and `block[-1]` is the "
    "last slot, also spare. Write `if not 0 <= i < self.size: raise IndexError(...)` yourself, once, in a helper "
    "method that `get`, `set` and `delete` call.",
    "Step 6: `insert` moves values to the right, so start at the END: slot `size` takes the value of slot "
    "`size - 1`, then `size - 1` takes `size - 2`, down to slot `i + 1`. Starting at `i` would overwrite values "
    "that have not moved yet. `delete` moves values to the left, so it starts next to the gap: slot `i` takes "
    "the value of slot `i + 1`, and so on upwards. Grow before you shift, and write None into the slot that "
    "`delete` and `pop` free.",
]
# <<< HIDE


class DynamicArray:
    # --- step 1
    def __init__(self) -> None:
        # >>> SOLUTION
        self.slots: list[Any] = [None] * 4  # the block: its length is the capacity
        self.size = 0  # the slots in use: the values are in slots[0] to slots[size - 1]
        # <<< SOLUTION

    def __len__(self) -> int:
        # >>> SOLUTION
        return self.size
        # <<< SOLUTION

    def capacity(self) -> int:
        # >>> SOLUTION
        return len(self.slots)
        # <<< SOLUTION

    # --- step 2 (and step 3: growth)
    def append(self, x: Any) -> None:
        # >>> SOLUTION
        if self.size == len(self.slots):
            self._grow()
        self.slots[self.size] = x  # the first spare slot
        self.size += 1
        # <<< SOLUTION

    # --- step 2 (and step 4: the index check)
    def get(self, i: int) -> Any:
        # >>> SOLUTION
        self._check(i)
        return self.slots[i]
        # <<< SOLUTION

    # --- step 4
    def set(self, i: int, x: Any) -> None:
        # >>> SOLUTION
        self._check(i)
        self.slots[i] = x
        # <<< SOLUTION

    # --- step 5
    def pop(self) -> Any:
        # >>> SOLUTION
        if self.size == 0:
            raise IndexError("pop from an empty array")
        self.size -= 1
        x = self.slots[self.size]
        self.slots[self.size] = None  # the slot is spare again: do not keep the value alive
        return x
        # <<< SOLUTION

    # --- step 6
    def insert(self, i: int, x: Any) -> None:
        # >>> SOLUTION
        if not 0 <= i <= self.size:  # i == size is allowed: that is an append
            raise IndexError(f"insert index {i} out of range for length {self.size}")
        if self.size == len(self.slots):
            self._grow()
        j = self.size
        while j > i:  # from the end backwards, so that every value moves into a slot that is already free
            self.slots[j] = self.slots[j - 1]
            j -= 1
        self.slots[i] = x
        self.size += 1
        # <<< SOLUTION

    def delete(self, i: int) -> Any:
        # >>> SOLUTION
        self._check(i)
        x = self.slots[i]
        for j in range(i, self.size - 1):  # forwards: slot j takes the value on its right
            self.slots[j] = self.slots[j + 1]
        self.size -= 1
        self.slots[self.size] = None  # the last value now exists twice: clear the old slot
        return x
        # <<< SOLUTION

    # >>> HIDE
    def _grow(self) -> None:
        """Move every value to a block with twice as many slots: O(n), but rare."""
        bigger: list[Any] = [None] * (2 * len(self.slots))
        for i in range(self.size):
            bigger[i] = self.slots[i]
        self.slots = bigger

    def _check(self, i: int) -> None:
        """Slot `size` exists and `slots[-1]` is legal Python, so the array has to refuse these itself."""
        if not 0 <= i < self.size:
            raise IndexError(f"index {i} out of range for length {self.size}")
    # <<< HIDE


# >>> HIDE
# Notes
# -----
# Costs: `get`, `set`, `pop`, `len`, `capacity` O(1); `append` O(1) amortised; `insert(i, x)` and `delete(i)`
#   O(n - i), so O(n) at the front and O(1) at the end. Extra memory: at most as many spare slots as values
#   (right after a growth), so O(n).
# Why doubling: the blocks that get copied have 4, 8, 16, ... slots. For n appends those sizes add up to less
#   than 2n, so n appends cost O(n) together: O(1) each, amortised. Growing by a fixed number of slots copies
#   everything every few appends: about n * n / (2 * step) copies, which is O(n) per append.
# The two bugs this lab is built to make you meet once: shifting to the right from the wrong end (every later
#   slot ends up with the same value), and trusting Python with the index check (`block[size]` and `block[-1]`
#   are spare slots, not errors).
# What Python's own list does differently:
#   - It grows by about one eighth of its length, not by doubling (in CPython the new capacity is roughly
#     n + n/8 + 6). That wastes less memory and copies more often; the cost of append is still amortised O(1),
#     because the step is in proportion to the length.
#   - It also shrinks: when a list falls to under half of its block, `pop` moves it to a smaller block.
#   - It accepts negative indices (`nums[-1]`) by adding the length, and it has slices.
#   - Its shifting is done by one fast memory move in C, which is why `insert(0, x)` on a list is O(n) with a
#     very small constant. It is still O(n).
# Follow-up questions: "what is the worst-case cost of one append?" (O(n), when it grows). "How would you make
#   insert at the front cheap?" (leave spare room at both ends, or use a ring buffer: a deque). "Why not shrink
#   as soon as the array is half empty?" (a pop and an append in turn at that border would each copy everything;
#   shrink at one quarter).
# <<< HIDE
