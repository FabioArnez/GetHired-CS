"""larr08 · Options Preferred to the Correct One  (easy · 12 min)

Lesson: Pick, mask and rank (learn/16_arrays)
Kind: write it yourself.

Problem
-------
A model gave a score to every answer option of every question. `scores` has shape (questions, options), and
`correct[q]` is the position of the correct option of question q.

Return, for every question, how many options have a score strictly higher than the score of its correct option: an
array of whole numbers of shape (questions,). A 0 means that no option beat the correct one. Options with the same
score as the correct one do not count.

Examples
--------
    scores = [[0.1, 0.7, 0.2],
              [0.5, 0.3, 0.2]]

    beaten_by(scores, [1, 0])   ->  [0, 0]
    beaten_by(scores, [0, 2])   ->  [2, 2]
    beaten_by([[4., 4., 9.]], [0])   ->  [1]     (the other 4 does not count)

Shapes
------
    scores (questions, options) float;  correct (questions,) int, values in 0 .. options - 1

Aim for
-------
No Python loop and no sorting: O(questions * options) time.
"""

from __future__ import annotations

import numpy as np


def beaten_by(scores: np.ndarray, correct: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
