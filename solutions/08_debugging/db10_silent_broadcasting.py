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

# >>> HIDE
HINTS = [
    "Call each function with N = 1 and with a non-square input (N = 5, D = 3). Print the shape of every "
    "intermediate tensor. Broadcasting only aligns trailing dimensions; it never checks your intent.",
    "Which axis does each reduction run over? For 'per row' statistics of an (N, D) tensor you reduce over "
    "dim=1 (or -1) and keep the dimension (keepdim=True) so the result (N, 1) broadcasts back over D.",
    "In the regression, print (pred - y).shape. If pred is (N,) and y is (N, 1), the difference is (N, N): "
    "every prediction is compared with every target, and the best constant is the mean of y.",
]
# <<< HIDE


def class_probabilities(logits: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return torch.softmax(logits, dim=-1)  # over the classes, per example
    # === STUB
    # return torch.softmax(logits, dim=0)
    # <<< SOLUTION


def normalize_features(x: torch.Tensor, eps: float = 1e-5) -> torch.Tensor:
    # >>> SOLUTION
    mu = x.mean(dim=-1, keepdim=True)  # (N, 1): one mean per example
    var = x.var(dim=-1, unbiased=False, keepdim=True)  # (N, 1)
    return (x - mu) / torch.sqrt(var + eps)
    # === STUB
    # mu = x.mean(dim=0)
    # var = x.var(dim=0, unbiased=False)
    # return (x - mu) / torch.sqrt(var + eps)
    # <<< SOLUTION


def fit_linear_regression(
    x: torch.Tensor, y: torch.Tensor, steps: int = 300, lr: float = 0.1, seed: int = 0
) -> tuple[nn.Linear, list[float]]:
    # >>> SOLUTION
    torch.manual_seed(seed)
    model = nn.Linear(x.shape[1], 1)
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    losses = []
    for _ in range(steps):
        pred = model(x)  # (N, 1), the same shape as y
        assert pred.shape == y.shape, (pred.shape, y.shape)
        loss = (pred - y).pow(2).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    return model, losses
    # === STUB
    # torch.manual_seed(seed)
    # model = nn.Linear(x.shape[1], 1)
    # opt = torch.optim.SGD(model.parameters(), lr=lr)
    # losses = []
    # for _ in range(steps):
    #     pred = model(x).squeeze(-1)
    #     loss = (pred - y).pow(2).mean()
    #     opt.zero_grad()
    #     loss.backward()
    #     opt.step()
    #     losses.append(loss.item())
    # return model, losses
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Broadcasting rule: align shapes from the RIGHT; two sizes are compatible if equal or one of them is
# 1 (or missing). The result takes the larger size. Nothing checks that the aligned axes MEAN the same.
#
# The three bugs
# 1. softmax(dim=0) normalizes each COLUMN (each class across the batch). Each output is still in
#    (0, 1), so nothing looks wrong, but rows do not sum to one, the "probability" of an example
#    depends on the other examples in the batch, and for N = 1 every entry is exactly 1.0.
#    Find it: assert torch.allclose(p.sum(-1), torch.ones(N)); test with N = 1. Fix: dim=-1.
# 2. Statistics over dim=0: per-FEATURE normalization across the batch (that is BatchNorm's job), not
#    per example (LayerNorm's). Typical history: someone wrote x - x.mean(dim=1), got a shape error for
#    (N, D) - (N,) (or, worse, no error because N == D), and "fixed" it by switching to dim=0, which
#    broadcasts. With N = 1 the variance is 0 and every feature becomes 0.
#    Find it: test N != D and N = 1; compare with F.layer_norm. Fix: dim=-1 with keepdim=True.
# 3. pred.squeeze(-1) is (N,), y is (N, 1): pred - y is (N, N), and the loss is the mean over ALL pairs
#    (i, j) of (pred_i - y_j)^2. Its minimizer is pred_i = mean(y) for every i: the model learns only
#    the bias, the weights go to ~0, and the loss plateaus at var(y). F.mse_loss would at least warn
#    ("Using a target size that is different to the input size"); a hand-written loss is silent.
#    Find it: print (pred - y).shape once; assert pred.shape == y.shape before every loss.
#    Fix: keep pred as (N, 1) (or squeeze both).
#
# Method
# * Non-square test shapes everywhere (N=5, D=3, C=7): a bug that needs N == D to run gets caught.
# * Degenerate batch sizes (N = 1) expose statistics computed over the batch.
# * Shape assertions at function boundaries; einsum with explicit indices when the intent is subtle.
# * Named reductions: prefer dim=-1 with keepdim=True for per-example statistics.
#
# Follow-ups
# * Where else does (N,) vs (N, 1) bite? BCE targets, reward/done tensors in RL (db09), masks in
#   attention (db02) and per-example weights.
# * torch.compile / jaxtyping / shape-checking libraries can catch these statically; at minimum,
#   annotate shapes in comments.
# Related: db01 (accuracy with (N,) vs (N, 1)), db02 (softmax axis in attention), db03.
# <<< HIDE
