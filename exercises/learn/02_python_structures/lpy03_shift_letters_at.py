"""lpy03 · Shift the Letters at Given Positions  (easy · 8 min)

Lesson: Strings and tuples: values that cannot change (learn/02_python_structures)
Kind: complete the missing lines. The loop is given.

Problem
-------
`text` contains only the lowercase letters a to z. `moves` is a list of tuples `(position, shift)`. Each move
replaces the letter at `position` by the letter `shift` places further on in the alphabet. After z comes a
again. A negative shift goes backwards, and before a comes z.

The moves are applied in order. The same position may appear in several moves; a later move starts from the
letter that the earlier moves left there.

Return the text after all the moves.

Examples
--------
    shift_at("cat", [(0, 1)])               ->  "dat"
    shift_at("cat", [(2, 6), (0, 2)])       ->  "eaz"     (t + 6 is z, c + 2 is e)
    shift_at("xyz", [(1, 3)])               ->  "xbz"     (y + 3 goes past z and round to b)
    shift_at("abc", [(0, -1), (0, -1)])     ->  "ybc"     (a - 1 is z, then z - 1 is y)
    shift_at("abc", [])                     ->  "abc"

Aim for
-------
O(n + m) time for a text of n letters and m moves: each move changes one slot of a list, and the string is
built once at the end. Building a new string for every move would be O(n * m).
"""

from __future__ import annotations


def shift_at(text: str, moves: list[tuple[int, int]]) -> str:
    chars = list(text)  # 1. a list of one-letter strings: unlike the string, its slots can be changed
    for position, shift in moves:  # 2. every move is a tuple, unpacked into two names
        # 3. replace the letter in slot `position`: letter -> number 0..25, add `shift`, wrap round with
        #    % 26, number -> letter.
        # TODO: your code here
        raise NotImplementedError
    # 4. build the string once, from the list.
    # TODO: your code here
    raise NotImplementedError
