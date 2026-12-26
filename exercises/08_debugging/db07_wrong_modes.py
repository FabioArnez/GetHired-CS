"""db07 · Wrong Modes: BatchNorm, Dropout and MC Dropout (3 bugs)  (medium · 20 min)

Skills: model.train() / model.eval(), BatchNorm statistics, MC dropout      Similar: Gal & Ghahramani (2016)
Why it matters: train/eval mode bugs never crash (almost), they just make numbers wrong: evaluation
that changes the model, uncertainty estimates that corrupt it, training that silently turns dropout
off. Uncertainty and reliability teams use MC dropout routinely, so they expect you to get it right.

The situation
-------------
`Net` is an MLP with BatchNorm1d and Dropout (given, correct). Three helpers use it:

  * `evaluate(model, x, y) -> float`: accuracy of the deterministic model (dropout off, BatchNorm with
    its running statistics). It must not change the model's parameters or buffers, and its result must
    not depend on how many examples are evaluated together.
  * `train(model, x, y, x_val, y_val, steps, eval_every, ...) -> list[float]`: minibatch training;
    every `eval_every` steps it appends evaluate(model, x_val, y_val) to the history. Every training
    step must run in training mode (dropout on, BatchNorm with batch statistics, running statistics
    updated once per step).
  * `mc_dropout_predict(model, x, n_samples) -> (n_samples, N, C)`: softmax probabilities from
    `n_samples` stochastic forward passes with dropout ON but BatchNorm in eval mode (running
    statistics, not updated). The model is left in eval mode.

Observed: validation accuracy fluctuates between two evaluations of the same checkpoint and depends
on the validation batch size; evaluating a single example raises "Expected more than 1 value per
channel when training". Computing MC-dropout uncertainties on a test set changes the model's later
deterministic predictions. And a colleague who fixed the evaluation reports a new symptom: from the
first evaluation on, the training loss curve changes character (the dropout noise disappears) and the
BatchNorm running statistics stop moving. There are exactly 3 bugs.

What the tests check
--------------------
  * evaluate: leaves every buffer unchanged, works on one example, matches a manual eval-mode accuracy.
  * train: BatchNorm's num_batches_tracked equals the number of training steps, and it learns.
  * mc_dropout_predict: leaves BatchNorm statistics unchanged; with p = 0 it equals the eval-mode
    prediction; with p > 0 the samples differ; works on one example; leaves the model in eval mode.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class Net(nn.Module):
    def __init__(self, in_dim: int = 4, hidden: int = 32, n_classes: int = 3, p: float = 0.2):
        super().__init__()
        self.fc1 = nn.Linear(in_dim, hidden)
        self.bn = nn.BatchNorm1d(hidden)
        self.drop = nn.Dropout(p)
        self.fc2 = nn.Linear(hidden, n_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.fc2(self.drop(F.relu(self.bn(self.fc1(x)))))


def make_blobs(n: int = 300, seed: int = 0) -> tuple[torch.Tensor, torch.Tensor]:
    g = torch.Generator().manual_seed(seed)
    centres = torch.tensor([[2.0, 0.0, 0.0, 0.0], [0.0, 2.0, 0.0, 0.0], [0.0, 0.0, 2.0, 0.0]])
    y = torch.randint(0, 3, (n,), generator=g)
    x = centres[y] + 0.7 * torch.randn(n, 4, generator=g) + 5.0  # offset: BatchNorm statistics matter
    return x, y


def evaluate(model: nn.Module, x: torch.Tensor, y: torch.Tensor) -> float:
    with torch.no_grad():
        logits = model(x)
    return (logits.argmax(dim=1) == y).float().mean().item()


def train(
    model: nn.Module,
    x: torch.Tensor,
    y: torch.Tensor,
    x_val: torch.Tensor,
    y_val: torch.Tensor,
    steps: int = 150,
    eval_every: int = 25,
    batch_size: int = 32,
    lr: float = 1e-2,
    seed: int = 0,
) -> list[float]:
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    history = []
    model.train()
    for step in range(steps):
        idx = torch.randint(0, len(x), (batch_size,), generator=g)
        loss = F.cross_entropy(model(x[idx]), y[idx])
        opt.zero_grad()
        loss.backward()
        opt.step()
        if (step + 1) % eval_every == 0:
            history.append(evaluate(model, x_val, y_val))
    return history


def mc_dropout_predict(model: nn.Module, x: torch.Tensor, n_samples: int = 20) -> torch.Tensor:
    model.train()
    with torch.no_grad():
        probs = torch.stack([model(x).softmax(dim=-1) for _ in range(n_samples)])
    model.eval()
    return probs
