"""lhash08 · The Best Treasure Trail  (easy · 12 min)

Lesson: Start only where a chain starts (learn/03_hashing)
Kind: write it yourself.

Problem
-------
Clues for a treasure hunt are hidden in a park. `points[c]` is the number of points for finding clue `c`; it may
be negative. `leads_to[c] == d` means that clue `c` tells you where clue `d` is.

A trail begins at a clue that no other clue leads to, and follows the clues until one of them leads nowhere. A
clue that leads nowhere and that no clue leads to is a trail of its own. The score of a trail is the sum of the
points of all its clues, from the first to the last.

Return the highest score of any trail.

Every clue is a key of `points`, also the clues that do not occur in `leads_to`. No two clues lead to the same
clue, and no trail comes back to a clue it has passed.

Examples
--------
    points   = {"well": 2, "gate": 5, "oak": 4, "barn": 8}
    leads_to = {"well": "gate", "oak": "well"}
    best_trail(points, leads_to)              ->  11     (oak, well, gate: 4 + 2 + 5; barn alone gives 8)

    best_trail({"a": -3, "b": 5}, {"a": "b"})   ->  2    (the trail begins at a; b alone is not a trail)
    best_trail({"a": -4, "b": -1}, {})          ->  -1   (two trails of one clue each)

Constraints
-----------
1 <= len(points) <= 10^5. Points are integers.

Aim for
-------
O(n) time and O(n) extra space for n clues. Be ready to say why the loop inside the loop does not make it O(n^2).
"""

from __future__ import annotations

# >>> HIDE
HINTS = [
    "Where may a trail begin? At a clue that is not a value of `leads_to`. Collect the values in a set first.",
    "Loop over `points`, not over `leads_to`: a clue without any link is a trail too, and it is only in `points`.",
    "From each start, begin with the points of the first clue. While the current clue is a key of `leads_to`, go "
    "to the next clue and add its points.",
    "Every score may be negative, so the best score so far cannot begin at 0. Begin with None and replace it when "
    "`best is None or total > best`.",
]
# <<< HIDE


def best_trail(points: dict[str, int], leads_to: dict[str, str]) -> int:
    # >>> SOLUTION
    has_previous = set(leads_to.values())  # 1. collect the successors
    best: int | None = None  # not 0: every trail may have a negative score
    for first in points:  # points, not leads_to: a clue without a link is a trail of one
        if first in has_previous:  # 2. skip what is not a start
            continue
        clue = first
        total = points[clue]
        while clue in leads_to:  # 3. walk from the start to the end
            clue = leads_to[clue]
            total += points[clue]
        if best is None or total > best:
            best = total
    return best
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time, O(n) space for n clues. The `while` loop follows every link once over the whole run,
#   because each link lies in one trail and each trail has one start.
# The twists:
#   * The items and the links come separately. A loop over `leads_to` never meets a clue without a link.
#   * Negative points make the start test a matter of right and wrong, not only of speed. Walking from every clue
#     would accept "b alone" in the second example and return 5.
#   * `best = 0` as a starting value returns 0 when all scores are negative.
# Another O(n) way: walk each chain once and store the total under its first clue, then take `max` of the values.
# Follow-ups: return the trail itself (remember the best first clue and walk it once more at the end); several
#   clues may lead to the same clue (remember the total from each clue to the end, so that a shared part is added
#   up once).
# <<< HIDE
