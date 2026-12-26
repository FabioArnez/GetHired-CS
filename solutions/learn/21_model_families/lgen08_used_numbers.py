"""lgen08 · Which Numbers of the Code Are Used?  (medium · 15 min)

Lesson: Models that invent: latent variables (learn/21_model_families)
Kind: write it yourself.

Problem
-------
In some models a code does not consist of real numbers but of choices: each number of the code is one of a few options.
For every example and every number of its code, the encoder returns a row of probabilities, one for each option:

    p         (batch, numbers, options)      each row p[i, j] is >= 0 and adds up to 1

When the model invents something new, every number of the code is drawn from the same fixed table instead:

    standard  (options,)                     >= 0, adds up to 1

The extra cost of one row (its Kullback-Leibler divergence from `standard`, with logarithms to base 2) is

    cost(row) = sum over the options k of   row[k] * log2(row[k] / standard[k])

with two rules for zeros: an option with row[k] = 0 adds 0, even if standard[k] is 0 as well. An option with
row[k] > 0 and standard[k] = 0 makes the cost infinite.

Return a pair of tensors:

  * per_example, shape (batch,): the extra cost of the whole code of each example. The costs of its numbers add up.
  * per_number, shape (numbers,): the extra cost of each number of the code, averaged over the examples. A number whose
    average is close to 0 has the standard table for every example, so it tells the decoder nothing.

Examples
--------
    standard = [0.5, 0.25, 0.25]
    p = [[[0.5, 0.25, 0.25], [1., 0., 0.]],
         [[0.5, 0.25, 0.25], [0., 0., 1.]]]

    the four costs are [[0, 1], [0, 2]]        (log2(1 / 0.5) = 1 and log2(1 / 0.25) = 2)
    code_costs(p, standard)  ->  per_example [1., 2.],  per_number [0., 1.5]

    With standard = [0.5, 0.5, 0.] the row [0.5, 0.5, 0.] costs 0, and the row [0., 0., 1.] costs inf.

Shapes
------
    p (batch, numbers, options) float, standard (options,) float  ->  (batch,), (numbers,)

Aim for
-------
No Python loop. Say the shape of the table of costs before you reduce it, and which axis disappears in each result.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "First build one table with the cost of every row, shape (batch, numbers). Both results are read off that table.",
    "`p / standard` stretches (options,) over the last axis, one ratio for each option. What do 0 * log2(0) and "
    "0 / 0 give in floating point?",
    "Replace the ratio by 1 wherever p is 0, with torch.where. The logarithm of 1 is 0, so these options add 0. "
    "Where p > 0 and standard is 0 the ratio is inf by itself, which is what the rule asks for.",
    "per_example adds up the table over the numbers (dim=1). per_number averages it over the batch (dim=0).",
]
# <<< HIDE


def code_costs(p: torch.Tensor, standard: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    ratio = torch.where(p > 0, p / standard, 1.0)  # (batch, numbers, options); 1 where the option never happens
    costs = (p * ratio.log2()).sum(dim=2)  # (batch, numbers): one divergence for each row
    return costs.sum(dim=1), costs.mean(dim=0)  # (batch,), (numbers,)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(batch * numbers * options) time and memory.
# The twist: one table of costs, two questions, two different axes. "How expensive is this example's code?" adds over the
#   numbers, and belongs in a loss. "Is this number of the code used?" averages over the batch, and belongs in a log.
#   Both totals agree: per_example.mean() equals per_number.sum().
# Zeros: 0 * log2(0) is 0 * -inf = nan, and 0 / 0 is nan as well, so the rows with zeros must be handled before the
#   logarithm and not after it. torch.xlogy(p, p) - torch.xlogy(p, standard) is another way: xlogy(0, y) is 0 for
#   every y. Adding a small constant inside the logarithm hides the nan, but it also turns inf into a large number.
# The upper limit: with a uniform standard table over K options a row costs at most log2(K), reached when the encoder is
#   certain. So a code of n such numbers can carry at most n * log2(K) bits about its input.
# Follow-ups:
#   - "The average cost of a number is small but not 0?" It may be used for a few examples only: look at the maximum too.
#   - "And the other direction, KL(standard || p)?" It is infinite as soon as the encoder rules one option out.
#   - "How does a gradient pass through a choice?" Not by the trick for bell curves; see the notes of lgen07.
# Related: np24 (the same quantity for densities, numerically), ar14 (the exact formula for bell curves).
# <<< HIDE
