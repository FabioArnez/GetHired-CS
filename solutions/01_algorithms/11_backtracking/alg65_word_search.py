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

# >>> HIDE
HINTS = [
    "Try every cell as a starting point. From a cell whose letter matches word[k], try to match "
    "word[k + 1] in each of the 4 neighbours.",
    "A path may not reuse a cell: temporarily overwrite board[r][c] with a marker such as '#' "
    "while you explore from it, then put the letter back.",
    "dfs(r, c, k): return False if out of bounds or board[r][c] != word[k]; return True if "
    "k == len(word) - 1; otherwise mark, OR over the 4 neighbours with k + 1, restore, return.",
]
# <<< HIDE


def exist(board: list[list[str]], word: str) -> bool:
    # >>> SOLUTION
    rows, cols = len(board), len(board[0])

    def dfs(r: int, c: int, k: int) -> bool:
        """Can word[k:] be spelled starting at (r, c)?"""
        if not (0 <= r < rows and 0 <= c < cols) or board[r][c] != word[k]:
            return False  # a '#' (cell on the current path) never equals a letter
        if k == len(word) - 1:
            return True
        letter = board[r][c]
        board[r][c] = "#"  # choose: mark the cell as used by the current path
        found = (
            dfs(r + 1, c, k + 1) or dfs(r - 1, c, k + 1) or dfs(r, c + 1, k + 1) or dfs(r, c - 1, k + 1)
        )
        board[r][c] = letter  # un-choose: restore on EVERY path out, success included
        return found

    return any(dfs(r, c, 0) for r in range(rows) for c in range(cols))
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(R * C * 3^L) time in the worst case (e.g. a board full of "a" and the word
#   "aaaa...ab"), O(L) recursion depth. The marker trick needs O(1) extra memory; a `visited`
#   set of coordinates also works and leaves the board untouched, at the cost of hashing.
#
# Common bugs:
#   * `if dfs(...): return True` BEFORE restoring the cell: the board is left with '#'s in it.
#     Here the result is stored in `found`, the cell is restored, then we return.
#   * Checking bounds after indexing (IndexError), or allowing negative indices, which Python
#     silently wraps around to the other side of the board.
#   * Marking with a character that could appear in the board or word.
#
# Pruning that helps a lot in practice:
#   * Letter counts: if the word needs more of some letter than the board has, return False
#     before any DFS (Counter(word) - Counter(all letters) is non-empty).
#   * Search from the rarer end: if word[-1] is rarer on the board than word[0], search for the
#     reversed word (same answer, far fewer starting cells).
#
# Follow-ups interviewers ask:
#   * Many words at once (Word Search II, LeetCode 212)?  Put the words in a trie (alg78) and
#     do ONE DFS per cell that walks the trie alongside the grid; prune when the prefix is not
#     in the trie. Much faster than one search per word.
#   * Diagonal moves allowed?  8 directions; the 3^L bound becomes 7^L.
#   * Count the paths instead of a yes/no?  Do not short-circuit; sum over neighbours.
# Related: alg62 (backtracking template), alg78 (trie).
# <<< HIDE
