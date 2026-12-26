"""alg74 · Edit Distance  (medium · 30 min)

Pattern: 2-D DP over two prefixes with three operations          Similar: LeetCode 72
Why it matters: Levenshtein distance is how speech and text systems are scored: word error
rate (WER) and character error rate (CER) are edit distances divided by the reference
length. Knowing the recurrence, its base cases and how to recover the alignment is useful
well beyond the interview.

Problem
-------
Return the minimum number of single-element edits that turn sequence `a` into sequence `b`.
The allowed edits are: insert one element, delete one element, substitute one element for
another; each costs 1. `a` and `b` are usually strings, but your function must also work
for lists of words (only index them, take len() and compare elements with ==), which is
exactly how WER is computed.

Examples
--------
    edit_distance("kitten", "sitting")  ->  3      k->s, e->i, insert g
    edit_distance("world", "word")      ->  1      delete l
    edit_distance("", "abc")            ->  3      three inserts
    edit_distance(["the", "cat", "sat"], ["the", "cat", "sat", "down"])  ->  1

Constraints
-----------
0 <= len(a), len(b) <= 500.

Aim for
-------
O(len(a) * len(b)) time. A full table is fine; know the two-row O(min(n, m)) version.
"""

from __future__ import annotations

from collections.abc import Sequence

# >>> HIDE
HINTS = [
    "Look at the last elements of the prefixes a[:i] and b[:j]. If they are equal, no edit is needed "
    "for them. If not, the last edit was a substitution, a deletion from a, or an insertion into a.",
    "D[i][j] = distance between a[:i] and b[:j]. Base cases: D[i][0] = i (delete everything), "
    "D[0][j] = j (insert everything).",
    "If a[i-1] == b[j-1]: D[i][j] = D[i-1][j-1]. Else D[i][j] = 1 + min(D[i-1][j-1] (substitute), "
    "D[i-1][j] (delete a[i-1]), D[i][j-1] (insert b[j-1])).",
]
# <<< HIDE


def edit_distance(a: Sequence, b: Sequence) -> int:
    # >>> SOLUTION
    n, m = len(a), len(b)
    # D[i][j] = minimum edits turning the prefix a[:i] into the prefix b[:j].
    D = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n + 1):
        D[i][0] = i  # delete all i elements
    for j in range(m + 1):
        D[0][j] = j  # insert all j elements
    for i in range(1, n + 1):
        for j in range(1, m + 1):
            if a[i - 1] == b[j - 1]:
                D[i][j] = D[i - 1][j - 1]  # last elements already agree: free
            else:
                D[i][j] = 1 + min(
                    D[i - 1][j - 1],  # substitute a[i-1] -> b[j-1]
                    D[i - 1][j],  # delete a[i-1]
                    D[i][j - 1],  # insert b[j-1]
                )
    return D[n][m]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n * m) time, O(n * m) space for the table. Every cell reads its left, upper
#   and upper-left neighbours, so two rows suffice (O(min(n, m)) space after swapping so that
#   b is the shorter one; the distance is symmetric):
#     prev = list(range(m + 1))
#     for i in range(1, n + 1):
#         cur = [i] + [0] * m
#         for j in range(1, m + 1):
#             cur[j] = prev[j - 1] if a[i-1] == b[j-1] else 1 + min(prev[j - 1], prev[j], cur[j - 1])
#         prev = cur
#     return prev[m]
#
# WER and CER: split reference and hypothesis into words (or characters), compute the
#   distance, and divide by len(reference): WER = (S + D + I) / N. It can exceed 1 when the
#   hypothesis has many insertions. To report S, D and I separately, keep the full table and
#   walk back from (n, m), recording which of the three moves produced each cell. Libraries
#   such as jiwer do exactly this.
#
# Common bugs:
#   * Base cases left at 0: then "" vs "abc" returns 0.
#   * Adding 1 when the elements match.
#   * Mislabelling insert/delete: harmless for the number (both cost 1) but wrong for the
#     S/D/I breakdown of WER.
#
# Follow-ups interviewers ask:
#   * Different costs per operation?  Replace the 1s by the costs; the recurrence is unchanged.
#   * Adjacent transpositions ("teh" -> "the") cost 1?  Damerau-Levenshtein: add the case
#     D[i-2][j-2] + 1 when a[i-1] == b[j-2] and a[i-2] == b[j-1].
#   * Only need to know if the distance is <= k?  Fill only the band |i - j| <= k: O(k * n).
#   * Continuous signals instead of symbols (two trajectories or two audio clips)?  Dynamic
#     time warping uses the same table with a distance cost and the same three moves.
# Related: alg71 (LCS: no substitutions, distance = n + m - 2 * LCS), alg73 (grid DP).
# <<< HIDE
