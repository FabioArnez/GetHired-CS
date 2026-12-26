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

# >>> HIDE
HINTS = [
    "First get one number per question: the score of its correct option. What shape should that have?",
    "One pick per row: pair every row with its own column, `scores[np.arange(questions), correct]`.",
    "Now compare every option with the number of its own row. Shapes (questions, options) and (questions,) do not line "
    "up: give the picked scores a second axis of length 1.",
    "`higher = scores > picked[:, None]` is a mask; count its True cells per row.",
]
# <<< HIDE


def beaten_by(scores: np.ndarray, correct: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    picked = scores[np.arange(len(scores)), correct]  # (questions,): the score of the correct option
    higher = scores > picked[:, None]  # (questions, options): each row against its own number
    return higher.sum(axis=1)  # (questions,)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(questions * options) time and memory. Sorting every row would cost a factor log(options) more, and would
#   need a second step to find the correct option in the order.
# The twist: this is a rank, but of one value per row, so counting replaces sorting.
# Two shape mistakes to know: scores[:, correct] is (questions, questions); scores > picked without the new axis raises an
#   error, or, when there are as many options as questions, compares each row with the wrong numbers and says nothing.
# What it is for: a question is answered correctly if the result is 0 (with a rule for ties), and the correct option is
#   among the best k if the result is below k. "Top-5 accuracy" is (beaten_by(scores, correct) < 5).mean().
# With ties this gives the best rank the correct option could have. A model that gives every option the same score would
#   look perfect, so say how you treat ties when you report such a number.
# <<< HIDE
