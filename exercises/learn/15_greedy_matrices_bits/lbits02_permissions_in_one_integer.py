"""lbits02 · Permissions in One Integer  (easy · 12 min)

Lesson: Bits: numbers as rows of switches (learn/15_greedy_matrices_bits)
Kind: write it yourself.

Problem
-------
A program stores what a user may do as one whole number `perms`. Switch `k` of that number, the bit worth
`2**k`, is on when the user holds permission number `k`. Write four functions. None of them changes anything
in place: a whole number cannot be changed, so `grant` and `revoke` return the new number.

  * grant(perms, k) -> int
      The number with switch `k` on and every other switch as it was. Granting a permission that is held
      already changes nothing.

  * revoke(perms, k) -> int
      The number with switch `k` off and every other switch as it was. Revoking a permission that is not
      held changes nothing.

  * allowed(perms, k) -> bool
      `True` if switch `k` is on, otherwise `False`. Return a real `bool`, not a number.

  * names_of(perms, names) -> list[str]
      `names[k]` is the name of permission `k`. Return the names of the permissions that are held, in the
      order of `names`. Switches at positions `len(names)` and above have no name and are ignored.

Examples
--------
    grant(0b0101, 1)   ->  7      0101 -> 0111
    grant(0b0111, 1)   ->  7      it was on already
    revoke(0b0101, 0)  ->  4      0101 -> 0100
    revoke(0b0100, 0)  ->  4      it was off already
    allowed(0b0101, 2) ->  True
    allowed(0b0101, 1) ->  False
    names_of(0b0101, ["read", "write", "run", "share"])  ->  ["read", "run"]
    names_of(0, ["read", "write"])                       ->  []

Constraints
-----------
perms >= 0 and 0 <= k <= 200: there may be more permissions than a 64-bit number has switches.
0 <= len(names) <= 200.

Aim for
-------
One line of bit operators in each of the first three functions, and one test per name in the fourth.
"""

from __future__ import annotations


def grant(perms: int, k: int) -> int:
    # TODO: your code here
    raise NotImplementedError


def revoke(perms: int, k: int) -> int:
    # TODO: your code here
    raise NotImplementedError


def allowed(perms: int, k: int) -> bool:
    # TODO: your code here
    raise NotImplementedError


def names_of(perms: int, names: list[str]) -> list[str]:
    # TODO: your code here
    raise NotImplementedError
