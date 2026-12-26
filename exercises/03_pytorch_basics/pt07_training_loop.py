"""pt07 · The Canonical Training Loop  (easy · 25 min)

Skills: model.train()/eval(), torch.no_grad(), zero_grad/backward/step, metric bookkeeping
Similar: the first 10 minutes of every "train a model live" round
Why it matters: you will be asked to write this from a blank file, fast and without bugs,
and then to extend it (scheduler, clipping, AMP, logging). Interviewers notice immediately if
you forget model.eval(), evaluate with gradients on, average the loss wrongly, or reset the
gradients in the wrong place.

Problem
-------
Implement three functions. `loss_fn(outputs, targets)` returns the MEAN loss over a batch
(like F.cross_entropy). `loader` yields (x, y) batches; the last batch may be smaller.
Move every batch to `device` before using it.

  * `train_one_epoch(model, loader, optimizer, loss_fn, device="cpu") -> float`
      Put the model in training mode, then for every batch: reset the gradients, forward,
      loss, backward, optimizer step. Return the sample-weighted mean training loss of the
      epoch: sum over batches of (batch loss * batch size) / number of samples, using the
      loss value of each batch as computed during the forward pass (before its step).
  * `evaluate(model, loader, loss_fn, device="cpu") -> tuple[float, float]`
      Put the model in evaluation mode and, with gradient tracking disabled, return
      (sample-weighted mean loss, accuracy), where accuracy is the fraction of samples whose
      argmax over dim 1 of the model output equals the target. Must not change the
      parameters or any buffer (e.g. BatchNorm running statistics).
  * `fit(model, train_loader, val_loader, optimizer, loss_fn, epochs, device="cpu") -> dict`
      Alternate train_one_epoch / evaluate for `epochs` epochs and return a history
      {"train_loss": [...], "val_loss": [...], "val_acc": [...]} with one entry per epoch.

Examples
--------
    model = nn.Sequential(nn.Linear(2, 32), nn.BatchNorm1d(32), nn.ReLU(), nn.Linear(32, 3))
    opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    hist = fit(model, train_loader, val_loader, opt, F.cross_entropy, epochs=10)
    hist["val_acc"][-1]    -> 0.98   (three well-separated blobs)

Aim for
-------
The loop you would write in an interview, top to bottom without hesitation; .item() only for
logging (never keep the loss tensor around, it holds the whole graph).
"""

from __future__ import annotations

from typing import Callable, Iterable

import torch
import torch.nn as nn

LossFn = Callable[[torch.Tensor, torch.Tensor], torch.Tensor]


def train_one_epoch(
    model: nn.Module,
    loader: Iterable,
    optimizer: torch.optim.Optimizer,
    loss_fn: LossFn,
    device: str | torch.device = "cpu",
) -> float:
    # TODO: your code here
    raise NotImplementedError


def evaluate(
    model: nn.Module, loader: Iterable, loss_fn: LossFn, device: str | torch.device = "cpu"
) -> tuple[float, float]:
    # TODO: your code here
    raise NotImplementedError


def fit(
    model: nn.Module,
    train_loader: Iterable,
    val_loader: Iterable,
    optimizer: torch.optim.Optimizer,
    loss_fn: LossFn,
    epochs: int,
    device: str | torch.device = "cpu",
) -> dict[str, list[float]]:
    # TODO: your code here
    raise NotImplementedError
