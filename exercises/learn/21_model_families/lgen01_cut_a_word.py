"""lgen01 · Cut a Text with a Finished Table  (easy · 10 min)

Lesson: What a model is fed: tokens and patches (learn/21_model_families)
Kind: complete the missing lines.

Problem
-------
The table of pieces is finished, and a new text has to be cut with it. The rule is "longest piece first":

  * start at the left end of the text;
  * among all pieces of the table that stand at this position, take the longest;
  * go on right behind it, until the text is used up.

`pieces` is a list of strings, and the number of a piece is its position in that list. `pieces[0]` is not a real piece: it
is the name of the stand-in for everything unknown and is never compared with the text. If no piece fits at a position,
write down the number 0 and go on one character further.

Return the list of numbers.

Examples
--------
    pieces = ["<unknown>", "a", "b", "c", "ab", "bc", "cab"]

    cut("abc", pieces)      ->  [4, 3]        "ab" is longer than "a", then only "c" is left
    cut("bcab", pieces)     ->  [5, 4]        "bc", then "ab"; "cab" never gets its turn
    cut("axxb", pieces)     ->  [1, 0, 0, 2]
    cut("", pieces)         ->  []

Constraints
-----------
All pieces are different and none is empty. The table may hold nothing but the stand-in.

Aim for
-------
O(length of the text * length of the longest piece): at every position, try the sizes from long to short.
"""

from __future__ import annotations


def cut(text: str, pieces: list[str]) -> list[int]:
    number = {piece: i for i, piece in enumerate(pieces) if i > 0}  # piece -> its number, without the stand-in
    longest = max((len(piece) for piece in number), default=0)
    ids: list[int] = []
    start = 0
    while start < len(text):
        # 1. size = the length of the longest piece that stands at `start`, or 0 if there is none
        # TODO: your code here
        raise NotImplementedError
        # 2. append the right number to `ids` and move `start` behind what has been used up
        # TODO: your code here
        raise NotImplementedError
    return ids
