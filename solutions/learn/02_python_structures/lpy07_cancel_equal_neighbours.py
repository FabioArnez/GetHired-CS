"""lpy07 · Cancel Equal Neighbours  (easy · 8 min)

Lesson: Stacks and queues: who leaves first (learn/02_python_structures)
Kind: complete the missing lines. The loop is given.

Problem
-------
Whenever two equal letters stand next to each other in `s`, both disappear. The letters on either side of the
gap then become neighbours, and they disappear in the same way if they are equal. Return what is left when no
two neighbours are equal.

Read `s` once from left to right and keep the letters that have survived so far on a stack. Only the most
recent survivor can meet the next letter, so the top of the stack is the only place to look.

Examples
--------
    cancel_pairs("abba")    ->  ""       ("bb" goes, then the two a's meet and go)
    cancel_pairs("abbaca")  ->  "ca"
    cancel_pairs("aaa")     ->  "a"      (two cancel; the third has no partner)
    cancel_pairs("abc")     ->  "abc"
    cancel_pairs("")        ->  ""

Aim for
-------
O(n) time, O(n) extra space, one pass. Every stack operation must be O(1): work at the right end of the list.

Similar: LeetCode 1047
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Part 2: the stack may be empty, so ask `stack and ...` before you read its top. The top is `stack[-1]`.",
    "The question is `bool(stack) and stack[-1] == ch`: is there a most recent survivor, and is it equal to ch?",
    "Part 3 is `stack.pop()`: the survivor on top disappears together with ch. Part 4 is `stack.append(ch)`.",
]
# <<< HIDE


def cancel_pairs(s: str) -> str:
    stack: list[str] = []  # 1. who leaves first? the most recent survivor: a stack, top on the right
    for ch in s:
        # 2. Check before you take: set `meets_partner` to True if there is a survivor on top of the stack
        #    and it is equal to ch, and to False otherwise.
        # >>> SOLUTION
        meets_partner = bool(stack) and stack[-1] == ch
        # <<< SOLUTION
        if meets_partner:
            # 3. Take from the cheap end: the survivor on top disappears together with ch.
            # >>> SOLUTION
            stack.pop()
            # <<< SOLUTION
        else:
            # 4. Put the new item in at the right end: ch survives for now.
            # >>> SOLUTION
            stack.append(ch)
            # <<< SOLUTION
    return "".join(stack)


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and O(n) space. Each letter is pushed at most once and popped at most once.
# Why a stack: a letter can only cancel with the most recent letter that is still there. "Most recent first" is
#   last in, first out.
# The three stack operations all appear: peek (`stack[-1]`), pop and push, each O(1) at the right end of a list.
# `stack and stack[-1] == ch` puts the emptiness check first. `and` stops at the first false part, so
#   `stack[-1]` is never read on an empty list (that would raise IndexError).
# Slow versions that give the same answers: using the left end as the top (`insert(0, ch)` and `pop(0)` shift
#   the whole list, O(n) each), or rebuilding a string with slices on every step. Both are O(n^2).
# The twist compared with the lesson's backspace example: there the input says when to pop ("<"). Here you
#   decide by peeking at the top.
# <<< HIDE
