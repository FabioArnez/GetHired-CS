"""lpy13 · Cut a Stream into Commands  (easy · 7 min)

Lesson: Packing lists into one line, and getting them back (learn/02_python_structures)
Kind: complete the missing lines. The loop over the stream is given.

Problem
-------
A drawing program stores its commands in one flat list of integers, the stream. Every command begins with its
kind, a small integer, and its numbers follow directly. How many numbers follow depends on the kind only:
`sizes[kind]` says how many, and it may be 0.

Nothing else is written in the stream, neither a count nor a separator. A number of a command may look like a
kind.

Return the list of commands in order. Each command is a list that holds its kind and then its numbers.

The stream is not damaged: every kind is a key of `sizes`, and the last command is complete.

Examples
--------
    sizes = {1: 2, 2: 4, 3: 0}      (1: a point x, y;  2: a line x1, y1, x2, y2;  3: clear the screen)

    split_commands([1, 5, 5, 3, 2, 0, 0, 3, 1], sizes)  ->  [[1, 5, 5], [3], [2, 0, 0, 3, 1]]
    split_commands([3, 3, 1, 1, 1], sizes)              ->  [[3], [3], [1, 1, 1]]
    split_commands([], sizes)                           ->  []

Aim for
-------
O(n) time for a stream of n integers: move a position forwards, never cut off the front of the list.
"""

from __future__ import annotations


def split_commands(stream: list[int], sizes: dict[int, int]) -> list[list[int]]:
    commands: list[list[int]] = []
    i = 0  # the first kind stands at position 0
    while i < len(stream):
        kind = stream[i]  # 1. read the kind
        # 2. take the whole command, the kind and its numbers, and append it to `commands`.
        # TODO: your code here
        raise NotImplementedError
        # 3. jump to the next kind.
        # TODO: your code here
        raise NotImplementedError
    return commands
