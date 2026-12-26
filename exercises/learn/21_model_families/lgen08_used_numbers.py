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


def code_costs(p: torch.Tensor, standard: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
