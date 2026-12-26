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


def cancel_pairs(s: str) -> str:
    stack: list[str] = []  # 1. who leaves first? the most recent survivor: a stack, top on the right
    for ch in s:
        # 2. Check before you take: set `meets_partner` to True if there is a survivor on top of the stack
        #    and it is equal to ch, and to False otherwise.
        # TODO: your code here
        raise NotImplementedError
        if meets_partner:
            # 3. Take from the cheap end: the survivor on top disappears together with ch.
            # TODO: your code here
            raise NotImplementedError
        else:
            # 4. Put the new item in at the right end: ch survives for now.
            # TODO: your code here
            raise NotImplementedError
    return "".join(stack)
