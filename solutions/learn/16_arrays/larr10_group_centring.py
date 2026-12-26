"""larr10 · Measure from the Group's Own Mean  (easy · 12 min)

Lesson: Sums and means per group (learn/16_arrays)
Kind: write it yourself.

Problem
-------
`values[i]` is a measurement and `labels[i]` the group it belongs to. Return a float array of the same length: every
value minus the mean of the values of its own group.

The groups are numbered with whole numbers from 0, but some numbers may not occur at all, and the number of groups is
not given. The inputs must not change, and no NumPy warning may appear.

Examples
--------
    centre_by_group([1, 5, 3, 10], [0, 0, 0, 2])   ->  [-2., 2., 0., 0.]     (means 3 and 10; group 1 is empty)
    centre_by_group([4, 7], [1, 0])                ->  [0., 0.]
    centre_by_group([1, 2], [3, 3])                ->  [-0.5, 0.5]

Shapes
------
    values (n,) int or float;  labels (n,) int, at least 0;  n is at least 1

Aim for
-------
No Python loop, neither over the values nor over the groups: O(n + largest label) time.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Two directions: first from the n values to one sum and one count per group, then back from the groups to the values.",
    "`np.bincount(labels, weights=values)` and `np.bincount(labels)` give the sums and the counts.",
    "`sums[labels]` has one entry per value: the sum of that value's own group. The same works for the counts.",
    "Send both back to the values first and divide afterwards. Can the count of a group that has a member be 0?",
]
# <<< HIDE


def centre_by_group(values: np.ndarray, labels: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    sums = np.bincount(labels, weights=values)  # (largest label + 1,), float
    counts = np.bincount(labels)  # (largest label + 1,), 0 for a number that does not occur
    own_mean = sums[labels] / counts[labels]  # (n,): every group that is read here has a member
    return values - own_mean
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n + largest label) time and memory.
# The twist: empty groups need no rule here, because nobody asks for their mean. Reading back first and dividing afterwards
#   never meets a count of 0. Dividing first, (sums / counts)[labels], gives the same numbers and a warning for the gaps.
# minlength is not needed either: the largest label that occurs is the largest position that is read.
# Integer values: the means are fractions, so the result must be float. Writing into a copy of an integer array with
#   `out -= own_mean` raises an error; an expression that makes a new array does not have the problem.
# If the labels are huge (customer numbers), bincount would build a huge array. Number them first:
#   names, labels = np.unique(labels, return_inverse=True).
# With one group this is x - x.mean(). With equal groups that stand side by side, reshape to (groups, size) and use
#   mean(axis=1, keepdims=True).
# The same step removes the effect of a person, a machine or a day from measurements before they are compared.
# <<< HIDE
