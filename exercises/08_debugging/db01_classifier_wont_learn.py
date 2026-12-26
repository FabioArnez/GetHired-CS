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


def make_data(n: int = 512, seed: int = 0) -> tuple[torch.Tensor, torch.Tensor]:
    g = torch.Generator().manual_seed(seed)
    x = torch.randn(n, 2, generator=g)
    y = (x[:, 0] + 0.5 * x[:, 1] > 0).long()
    return x, y


def accuracy(logits: torch.Tensor, y: torch.Tensor) -> float:
    return (logits.argmax(dim=1) == y.view(-1, 1)).float().mean().item()


def train_classifier(steps: int = 300, lr: float = 0.05, seed: int = 0):
    """Returns (model, losses, final_accuracy)."""
    torch.manual_seed(seed)
    x, y = make_data(seed=seed)
    model = nn.Sequential(nn.Linear(2, 32), nn.ReLU(), nn.Linear(32, 2))
    opt = torch.optim.SGD(model.parameters(), lr=lr, momentum=0.9)
    losses = []
    for _ in range(steps):
        logits = model(x)
        loss = F.cross_entropy(logits.softmax(dim=1), y)
        loss.backward()
        losses.append(loss.item())
    with torch.no_grad():
        acc = accuracy(model(x), y)
    return model, losses, acc
