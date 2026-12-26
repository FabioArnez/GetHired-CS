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

# >>> HIDE
HINTS = [
    "All four functions need the same mask: the number in which only switch k is on, `1 << k`.",
    "grant is the recipe 'set': `perms | (1 << k)`. Not `+`: adding the mask a second time carries into the "
    "next switch.",
    "revoke is the recipe 'clear': `perms & ~(1 << k)`. Not `^` and not `-`: both are right only when the "
    "switch was on.",
    "allowed: `perms & (1 << k)` is 0 or the mask itself, so compare it with 0 to get a bool. names_of: test "
    "switch k for every k from 0 to len(names) - 1 and collect `names[k]`.",
]
# <<< HIDE


def grant(perms: int, k: int) -> int:
    # >>> SOLUTION
    return perms | (1 << k)  # set: on, whatever it was
    # <<< SOLUTION


def revoke(perms: int, k: int) -> int:
    # >>> SOLUTION
    return perms & ~(1 << k)  # clear: ~mask is on everywhere except at k
    # <<< SOLUTION


def allowed(perms: int, k: int) -> bool:
    # >>> SOLUTION
    return (perms & (1 << k)) != 0  # test: keep only switch k and see whether anything is left
    # <<< SOLUTION


def names_of(perms: int, names: list[str]) -> list[str]:
    # >>> SOLUTION
    held = []
    for k in range(len(names)):  # only the switches that have a name
        if (perms >> k) & 1:  # the other way to test: bring switch k to position 0
            held.append(names[k])
    return held
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: grant, revoke and allowed are one operation each, O(1) for numbers of ordinary size. names_of
#   is O(len(names)).
# The twist is choosing the recipe that is right in BOTH states of the switch:
#   - grant with `+` gives 0b0111 + 0b0010 = 0b1001 when the permission was held: the carry switches off two
#     permissions and switches on another.
#   - revoke with `^` (flip) grants a permission that was not held; revoke with `-` borrows from the switches
#     above. `& ~mask` leaves an off switch off.
#   - `perms & (1 << k)` is the mask itself (4, 8, ...), not True. Compare with 0, or use `bool(...)`.
# Why one integer and not a set of names? It is one small value: cheap to copy, to compare, to store in a
#   database column or a file header, and able to be a dict key. Unix file modes (rwx), feature flags and
#   the visited-sets of some searches are stored this way. In Python code that does not need this, a set of
#   strings is clearer.
# Python's `enum.Flag` wraps exactly these operators in names: `Perm.READ | Perm.WRITE`.
# <<< HIDE
