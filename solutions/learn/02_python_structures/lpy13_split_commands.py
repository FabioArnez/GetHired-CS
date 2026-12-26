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

# >>> HIDE
HINTS = [
    "At the start of every round `i` stands on a kind. The stream does not say how long the command is. What does?",
    "The command takes one cell for its kind and `sizes[kind]` cells for its numbers. So it ends just before "
    "position `i + 1 + sizes[kind]`.",
    "The slice `stream[i:end]` holds the kind and all its numbers. Append it to `commands`.",
    "The next command begins where this one ended: `i = end`.",
]
# <<< HIDE


def split_commands(stream: list[int], sizes: dict[int, int]) -> list[list[int]]:
    commands: list[list[int]] = []
    i = 0  # the first kind stands at position 0
    while i < len(stream):
        kind = stream[i]  # 1. read the kind
        # 2. take the whole command, the kind and its numbers, and append it to `commands`.
        # >>> SOLUTION
        end = i + 1 + sizes[kind]
        commands.append(stream[i:end])
        # <<< SOLUTION
        # 3. jump to the next kind.
        # >>> SOLUTION
        i = end
        # <<< SOLUTION
    return commands


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and O(n) space for n integers: every integer is copied once, and `i` only moves forwards.
# The twist: the size is not written in the stream. The kind stands for it, and writer and reader share the table
#   `sizes`. The reader still never searches: it knows where a command ends before it looks at its numbers. That is
#   why a 3 among the coordinates is not taken for the command "clear".
# A size of 0 needs no special case: the slice holds the kind alone and `i` moves by one.
# The price: a reader with an old table cannot even skip a kind it does not know. Formats that must grow write the
#   size as well as the kind, so that an old reader can jump over what it does not understand.
# A damaged stream shows up as an unknown kind (`KeyError`) or as a last slice that is shorter than expected. The
#   slice does not raise: a careful reader checks `end <= len(stream)`.
# <<< HIDE
