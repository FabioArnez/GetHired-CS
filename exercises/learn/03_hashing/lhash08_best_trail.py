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


def best_trail(points: dict[str, int], leads_to: dict[str, str]) -> int:
    # TODO: your code here
    raise NotImplementedError
