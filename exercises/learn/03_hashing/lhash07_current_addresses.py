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


def current_addresses(moved_to: dict[str, str]) -> dict[str, str]:
    # 1. collect the successors: build a set `has_previous` of every address that a page was moved to.
    # TODO: your code here
    raise NotImplementedError
    result: dict[str, str] = {}
    for first in moved_to:
        # 2. skip what is not a start: go on to the next address if `first` has another address before it.
        # TODO: your code here
        raise NotImplementedError
        address = first
        # 3. walk from the start to the end: afterwards `address` is where the page is now.
        # TODO: your code here
        raise NotImplementedError
        result[first] = address
    return result
