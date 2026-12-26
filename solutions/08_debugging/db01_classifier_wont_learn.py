"""db01 · The Classifier That Won't Learn (3 bugs)  (medium · 20 min)

Skills: the canonical training loop, reading loss curves       Similar: "ML debugging" rounds
Why it matters: debugging rounds hand you a plausible-looking script and a symptom.
Interviewers want a method, not luck: check shapes, check the loss at step 0, overfit a
single batch, and read every line of the loop against what it should do.

The situation
-------------
`train_classifier` should fit a small MLP on a linearly separable 2-D dataset and reach
> 95% training accuracy in 300 steps. Instead the loss barely moves and the reported
accuracy is nonsense. There are exactly 3 bugs in `train_classifier` and `accuracy`.
Fix them without changing the function signatures or the hyper-parameters.

What the tests check
--------------------
  * `accuracy(logits, y)` returns the fraction of correct argmax predictions.
  * The loss at step 0 is about log(n_classes) (a sanity check worth knowing by heart).
  * The model reaches > 95% accuracy and the loss falls by more than 80%.

Aim for
-------
Say how you would find each bug from the symptom, before you look for it.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "Print the loss at step 0 and compare it with log(n_classes). Too close to a constant? "
    "Look at what goes into F.cross_entropy.",
    "Look at the order of the calls in the loop. Is the gradient ever reset? Do parameters ever change?",
    "accuracy: print the shape of the boolean tensor before .mean(). Is it (N,)?",
]
# <<< HIDE


def make_data(n: int = 512, seed: int = 0) -> tuple[torch.Tensor, torch.Tensor]:
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, 2, generator=g)
    y = (x[:, 0] + 0.5 * x[:, 1] > 0).long()
    return x, y


def accuracy(logits: torch.Tensor, y: torch.Tensor) -> float:
    # >>> SOLUTION
    return (logits.argmax(dim=1) == y).float().mean().item()
    # === STUB
    # return (logits.argmax(dim=1) == y.view(-1, 1)).float().mean().item()
    # <<< SOLUTION


def train_classifier(steps: int = 300, lr: float = 0.05, seed: int = 0):
    """Returns (model, losses, final_accuracy)."""
    torch.manual_seed(seed)
    x, y = make_data(seed=seed)
    model = nn.Sequential(nn.Linear(2, 32), nn.ReLU(), nn.Linear(32, 2))
    opt = torch.optim.SGD(model.parameters(), lr=lr, momentum=0.9)
    losses = []
    for _ in range(steps):
        # >>> SOLUTION
        logits = model(x)
        loss = F.cross_entropy(logits, y)
        opt.zero_grad()
        loss.backward()
        opt.step()
        # === STUB
        # logits = model(x)
        # loss = F.cross_entropy(logits.softmax(dim=1), y)
        # loss.backward()
        # <<< SOLUTION
        losses.append(loss.item())
    with torch.no_grad():
        acc = accuracy(model(x), y)
    return model, losses, acc


# >>> HIDE
# The three bugs
# --------------
# 1. `F.cross_entropy(logits.softmax(dim=1), y)`: cross_entropy applies log_softmax itself, so
#    this is a double softmax. Inputs squashed into [0, 1] make the loss nearly flat (~0.5-0.7
#    for 2 classes) and gradients tiny. Symptom: loss stuck near log(2) = 0.693.
# 2. No `opt.zero_grad()` and no `opt.step()`: without step the parameters never change; with
#    step but no zero_grad the gradients accumulate across iterations (with momentum on top), so the
#    effective learning rate explodes. Always: zero_grad -> forward -> loss -> backward -> step.
# 3. `preds == y.view(-1, 1)` compares (N,) with (N, 1): broadcasting silently builds an (N, N)
#    matrix, and its mean is a plausible-looking number around 0.5 whatever the model does.
#    Assert shapes before comparing: assert preds.shape == y.shape.
# Debugging method worth saying out loud: loss at init ~ log(C); overfit one small batch; check
# that parameters change after a step (compare a clone); assert shapes at every boundary.
# <<< HIDE
