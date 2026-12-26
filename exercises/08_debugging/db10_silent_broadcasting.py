"""db10 · Silent Broadcasting Bugs (3 bugs)  (medium · 25 min)

Skills: broadcasting rules, reduction axes, keepdim, shape assertions      Similar: "why is my loss a matrix?"
Why it matters: broadcasting turns shape mistakes into wrong numbers instead of errors. These are the
most common silent bugs in research code, and a debugging round will often contain one: the skill is
to write the expected shape next to every line and to test with non-square shapes.

The situation
-------------
Three small utilities from a tabular-regression and classification codebase:

  * `class_probabilities(logits)`: logits (N, C) -> probabilities (N, C); every ROW is a softmax over
    the C classes.
  * `normalize_features(x, eps=1e-5)`: x (N, D) -> (N, D); every ROW (one example) is centered and scaled
    to unit variance across its D features: (x - row mean) / sqrt(row variance + eps), population
    variance. This is F.layer_norm(x, (D,)) without the affine parameters.
  * `fit_linear_regression(x, y, steps=300, lr=0.1, seed=0)`: x (N, D), y (N, 1); fits nn.Linear(D, 1)
    by full-batch gradient descent on the mean squared error and returns (model, losses).

Observed: nothing ever crashes, whatever the shapes, and every output has the expected shape. But the
predicted probabilities for a batch of one example are all exactly 1.0, the normalized features of a
single example are all 0, and the regression, trained on noiseless linear data, converges to
predicting the mean of y for every input: weights ~0, final loss equal to var(y) instead of ~0.
There are exactly 3 bugs, one per function.

What the tests check
--------------------
  * class_probabilities against torch.softmax, with N != C and N = 1.
  * normalize_features against F.layer_norm, with N != D and N = 1.
  * fit_linear_regression recovers the true weights and bias of noiseless linear data.
"""

from __future__ import annotations

import torch
import torch.nn as nn


def class_probabilities(logits: torch.Tensor) -> torch.Tensor:
    return torch.softmax(logits, dim=0)


def normalize_features(x: torch.Tensor, eps: float = 1e-5) -> torch.Tensor:
    mu = x.mean(dim=0)
    var = x.var(dim=0, unbiased=False)
    return (x - mu) / torch.sqrt(var + eps)


def fit_linear_regression(
    x: torch.Tensor, y: torch.Tensor, steps: int = 300, lr: float = 0.1, seed: int = 0
) -> tuple[nn.Linear, list[float]]:
    torch.manual_seed(seed)
    model = nn.Linear(x.shape[1], 1)
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    losses = []
    for _ in range(steps):
        pred = model(x).squeeze(-1)
        loss = (pred - y).pow(2).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    return model, losses
