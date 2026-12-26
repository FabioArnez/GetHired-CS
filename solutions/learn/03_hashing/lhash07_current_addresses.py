"""lhash07 · Where Did the Page Go?  (easy · 7 min)

Lesson: Start only where a chain starts (learn/03_hashing)
Kind: complete the missing lines. The loop over the addresses is given.

Problem
-------
The pages of a website have moved, some of them several times. `moved_to[a] == b` means that the page at address
`a` was moved to address `b`. If `b` is a key of the dict as well, the page was moved again.

Return a dict with one entry for every page: from its original address, the one it had before its first move, to
its current address, the one it has after its last move. The addresses in between do not appear in the result.

No two addresses were moved to the same address, and no page was ever moved back to an address it had before.

Examples
--------
    current_addresses({"/blog": "/news", "/about": "/team", "/home": "/blog"})
        ->  {"/home": "/news", "/about": "/team"}     (/home -> /blog -> /news, and /about -> /team)
    current_addresses({"/a": "/b"})   ->  {"/a": "/b"}
    current_addresses({})             ->  {}

The order of the entries in the result does not matter.

Aim for
-------
O(n) time and O(n) extra space for n moves: every move is followed once.
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Step 1: an address that some page was moved TO has another address before it. Those addresses are the "
    "values of the dict. Put them into a set called `has_previous`.",
    "Step 2: an address that is in `has_previous` is not an original address. `continue` goes on to the next one.",
    "Step 3: as long as `address` is a key of `moved_to`, the page moved again. Replace `address` by the place "
    "it was moved to.",
    "`has_previous = set(moved_to.values())`, then `if first in has_previous: continue`, then "
    "`while address in moved_to: address = moved_to[address]`.",
]
# <<< HIDE


def current_addresses(moved_to: dict[str, str]) -> dict[str, str]:
    # 1. collect the successors: build a set `has_previous` of every address that a page was moved to.
    # >>> SOLUTION
    has_previous = set(moved_to.values())
    # <<< SOLUTION
    result: dict[str, str] = {}
    for first in moved_to:
        # 2. skip what is not a start: go on to the next address if `first` has another address before it.
        # >>> SOLUTION
        if first in has_previous:
            continue
        # <<< SOLUTION
        address = first
        # 3. walk from the start to the end: afterwards `address` is where the page is now.
        # >>> SOLUTION
        while address in moved_to:
            address = moved_to[address]
        # <<< SOLUTION
        result[first] = address
    return result


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space for n moves.
# The twist: only the two ends of each chain are wanted, so the walk keeps one variable and no list. The walk
#   itself, and the argument for its cost, do not change: every move lies in one chain and is followed by the
#   walk from that chain's start, once. The total is n steps, however long a single walk is.
# `first in moved_to.values()` in place of the set gives the same answers and scans the values for every address:
#   O(n^2).
# Without step 2 the result has entries for addresses in between as well, and one long chain costs n^2/2 steps.
# If several addresses may be moved to the same one (common for real websites), all of them are starts and their
#   walks share an end. Then remember the answer of every address that a walk passes, and stop a walk when it
#   meets an address whose answer is known.
# <<< HIDE
