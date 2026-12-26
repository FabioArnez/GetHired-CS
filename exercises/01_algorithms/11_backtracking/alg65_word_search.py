"""alg65 · Word Search  (medium · 30 min)

Pattern: DFS on a grid with backtracking (mark, recurse, unmark)   Similar: LeetCode 79
Why it matters: combines grid indexing, recursion and state restoration. "Leave the board as
you found it" is the detail interviewers watch: forgetting to undo a mark, or undoing it on
only some return paths, is the classic backtracking bug.

Problem
-------
`board` is a grid (list of rows) of single lowercase letters and `word` is a non-empty
string. Return True if `word` can be spelled by a path of cells where consecutive cells
share an edge (up, down, left, right; no diagonals) and no cell is used twice in the path.
You may temporarily modify `board` while searching, but when `exist` returns, the board
must be exactly as it was (same letters in the same cells).

Examples
--------
    board = [["c", "a", "t"],
             ["x", "r", "s"],
             ["b", "o", "t"]]
    exist(board, "cat")    ->  True     (row 0, left to right)
    exist(board, "cars")   ->  True     (c, a along row 0; down to r; right to s)
    exist(board, "carts")  ->  False    ("t" is not next to "r")
    exist(board, "tsr")    ->  True     (up from bottom-right t to s, then left to r)
    exist(board, "robot")  ->  False    (no second "o" next to "b")
    exist([["a", "b"]], "aba")  ->  False   (the single "a" cannot be reused)

Constraints
-----------
1 <= rows, cols <= 6, 1 <= len(word) <= 15, lowercase letters only.

Aim for
-------
DFS from every cell; mark the current cell as used on the way down and restore it on the
way up. Worst case O(R * C * 3^L): the first step has 4 directions, every later one at most
3 (you cannot go back).
"""

from __future__ import annotations


def exist(board: list[list[str]], word: str) -> bool:
    # TODO: your code here
    raise NotImplementedError
