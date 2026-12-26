"""alg23 · Minimum Remove to Make Valid Parentheses  (medium · 25 min)

Pattern: stack of indices of unmatched openers                      Similar: LeetCode 1249
Why it matters: the "repair" version of alg19. Instead of answering yes/no you must find exactly
which characters are at fault - a stack of indices rather than of characters. It is a common
medium in coding loops because the one-pass solution is short but easy to get subtly wrong.

Problem
-------
`s` contains lowercase letters and the characters '(' and ')'. Delete as few parentheses as
possible so that the result is valid: every ')' closes an earlier unmatched '(' and every '(' is
eventually closed. Letters are never deleted and the remaining characters keep their order.
Return the resulting string. Several answers can be correct; return any one of them (the tests
check validity and length, not a specific string).

Examples
--------
    min_remove_to_make_valid("ab(c)d)")       ->  "ab(c)d"     "ab(cd)" is also accepted
    min_remove_to_make_valid("x(y(z)")        ->  "xy(z)"      "x(yz)" is also accepted
    min_remove_to_make_valid("))((")          ->  ""
    min_remove_to_make_valid("a)b(c)d(")      ->  "ab(c)d"
    min_remove_to_make_valid("")              ->  ""

Constraints
-----------
0 <= len(s) <= 10^5.

Aim for
-------
O(n) time and space. Build the answer with a list and "".join, not by repeated string slicing.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Scan left to right with a counter of open '('. A ')' that arrives when nothing is open can never be "
    "matched: it must go. What about '(' that are still open at the end?",
    "They must go too - but you only know which ones at the end. Keep the INDICES of unmatched '(' on a "
    "stack: push on '(', pop on a matching ')'.",
    "Collect the indices to delete: every ')' seen with an empty stack, plus whatever indices remain on "
    "the stack at the end. Then join the characters whose index is not in that set.",
]
# <<< HIDE


def min_remove_to_make_valid(s: str) -> str:
    # >>> SOLUTION
    open_idx: list[int] = []  # indices of '(' not matched yet
    remove: set[int] = set()  # indices of parentheses that must go
    for i, ch in enumerate(s):
        if ch == "(":
            open_idx.append(i)
        elif ch == ")":
            if open_idx:
                open_idx.pop()  # matches the most recent open '('
            else:
                remove.add(i)  # nothing to close: this ')' can never be matched
    remove.update(open_idx)  # openers never closed
    return "".join(ch for i, ch in enumerate(s) if i not in remove)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space.
# Why this is minimal: the left-to-right scan matches as many pairs as possible (greedily matching a
#   ')' with the latest open '(' never hurts), so the removed characters are exactly the unmatched
#   ones - you cannot keep more.
# Two-pass variant without indices: pass 1 left to right drops ')' that have no open '(' (counter);
#   pass 2 right to left drops the extra '(' (counter of ')'). Same O(n), O(1) extra besides the output.
# Common bugs:
#   * Building the result with s = s[:i] + s[i+1:] inside a loop: O(n^2).
#   * Removing indices from the string while iterating over it (indices shift).
#   * Forgetting the leftover '(' at the end.
# Follow-ups interviewers ask:
#   * Return ALL valid strings with the minimum number of removals (LeetCode 301)?  BFS over deletions
#     level by level, or backtracking with the counts of ')' and '(' to remove - exponential output.
#   * Minimum number of insertions instead (LeetCode 921)?  Count unmatched ')' and leftover '('; the
#     answer is their sum.
#   * Several bracket types?  Stack of (char, index) and the same idea.
# Related: alg19 (check), alg24 (another single-pass stack parser).
# <<< HIDE
