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

# >>> HIDE
HINTS = [
    "Step 3 works on one slot, `chars[position]`. Turn its letter into a number from 0 to 25 with "
    "`ord(letter) - ord('a')`.",
    "Add the shift and wrap round with `% 26`. In Python the result of `% 26` is never negative, so a "
    "negative shift needs nothing extra: `(0 - 1) % 26` is 25.",
    "Back to a letter with `chr(number + ord('a'))`, stored in the same slot: `chars[position] = ...`.",
    "Step 4 is `return ''.join(chars)`: one new string, built once.",
]
# <<< HIDE


def shift_at(text: str, moves: list[tuple[int, int]]) -> str:
    chars = list(text)  # 1. a list of one-letter strings: unlike the string, its slots can be changed
    for position, shift in moves:  # 2. every move is a tuple, unpacked into two names
        # 3. replace the letter in slot `position`: letter -> number 0..25, add `shift`, wrap round with
        #    % 26, number -> letter.
        # >>> SOLUTION
        number = (ord(chars[position]) - ord("a") + shift) % 26
        chars[position] = chr(number + ord("a"))
        # <<< SOLUTION
    # 4. build the string once, from the list.
    # >>> SOLUTION
    return "".join(chars)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n + m) time, O(n) extra space for the list of letters.
# The twist: a string cannot be changed, so the tempting line is
#   `text = text[:position] + new_letter + text[position + 1:]`. It is correct, and it copies the whole text
#   for every move: O(n * m). On 400 000 letters and 400 000 moves that is many seconds against a small
#   fraction of a second.
#   The list is the workbench: split once, change slots in O(1), join once.
# `% 26` handles both directions. Python's `%` takes the sign of the right-hand side, so `-1 % 26` is 25
#   (in C and Java it would be -1, and you would have to add 26 first).
# `ord('a')` is 97, but you never need the number: the code only uses the fact that a to z are consecutive.
# Follow-ups: letters of both cases (keep two bases, `ord('a')` and `ord('A')`, and leave other characters
#   alone); moves that each shift a whole range of positions (applying them one letter at a time is too slow
#   again; the fix is a running total of the shifts, computed in one pass).
# <<< HIDE
