"""lvec02 · Points for Every Team  (medium · 15 min)

Lesson: Name the axes: products and einsum (learn/17_vectorising)
Kind: write it yourself.

Problem
-------
In a tournament, players collect points for events such as a goal, an assist or a save. Three arrays are given:

    counts  (matches, events, players)   how often the player did this in the match
    value   (matches, events)            the points that one such event is worth in this match
                                         (it differs between matches: a final may count double)
    member  (players, teams)             1 if the player belongs to the team, 0 if not
                                         (a player may belong to several teams, or to none)

Return an array of shape (matches, teams): the points that all members of the team collected in the match.

Examples
--------
    counts = [[[2, 0, 1],               1 match, 2 events, 3 players
               [1, 3, 0]]]
    value  = [[1, 10]]
    member = [[1, 0],                   3 players, 2 teams
              [0, 1],
              [1, 0]]

    points per player: 2*1 + 1*10 = 12,  0*1 + 3*10 = 30,  1*1 + 0*10 = 1
    team_points(counts, value, member)  ->  [[13, 30]]

Constraints
-----------
Every axis has length 1 or more. The inputs must not be changed.

Aim for
-------
No Python loop. Say for each of the four axes whether it is kept or summed, and in which arrays it is matched.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Letters: counts is `mep`, value is `me`, member is `pt`. The result has the axes `mt`.",
    "Two letters are missing in the result, e and p. Both are summed. The letter m is in two inputs and in the result.",
    "One step at a time: first the points of every player in every match, shape (matches, players), then the teams.",
    "`np.einsum(\"mep,me->mp\", counts, value)` gives the points per player; `@ member` does the rest.",
]
# <<< HIDE


def team_points(counts: np.ndarray, value: np.ndarray, member: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    per_player = np.einsum("mep,me->mp", counts, value)  # (matches, players): e is summed, m is matched
    return per_player @ member  # (matches, players) @ (players, teams) -> (matches, teams)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: matches * events * players for the first step, matches * players * teams for the second.
# In one call: np.einsum("mep,me,pt->mt", counts, value, member). It is correct, and by default it loops over all four
#   letters at once, so it does matches * events * players * teams multiplications. With optimize=True NumPy splits it
#   into steps by itself.
# The twist: the axis to sum over (events) is in the middle, and the weights differ between matches, so
#   `counts @ value` has the wrong axes. With @ alone: (value[:, None, :] @ counts)[:, 0, :], a row vector per match.
# `member` needs no special treatment: multiplying by 0 or 1 and adding up is how a product selects. A sum per group is
#   the same product, with one 1 in every row.
# <<< HIDE
