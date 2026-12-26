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
      loss, backward, optimiser step. Return the sample-weighted mean training loss of the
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

# >>> HIDE
HINTS = [
    "train_one_epoch: model.train() once at the top. Per batch: x, y = x.to(device), y.to(device); "
    "optimizer.zero_grad(); loss = loss_fn(model(x), y); loss.backward(); optimizer.step().",
    "Sample-weighted mean: accumulate total += loss.item() * x.shape[0] and n += x.shape[0]; return total / n. "
    "Averaging the batch means would over-weight a small last batch.",
    "evaluate: model.eval() (dropout off, BatchNorm uses running stats) AND torch.no_grad() (no graph); "
    "they do different things, you need both. correct += (out.argmax(1) == y).sum().item().",
]
# <<< HIDE


def train_one_epoch(
    model: nn.Module,
    loader: Iterable,
    optimizer: torch.optim.Optimizer,
    loss_fn: LossFn,
    device: str | torch.device = "cpu",
) -> float:
    # >>> SOLUTION
    model.train()  # dropout on, BatchNorm uses and updates batch statistics
    total, n = 0.0, 0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        optimizer.zero_grad(set_to_none=True)  # grads accumulate by default
        loss = loss_fn(model(x), y)
        loss.backward()
        optimizer.step()
        total += loss.item() * x.shape[0]  # .item(): a Python float, holds no graph
        n += x.shape[0]
    return total / max(n, 1)
    # <<< SOLUTION


def evaluate(
    model: nn.Module, loader: Iterable, loss_fn: LossFn, device: str | torch.device = "cpu"
) -> tuple[float, float]:
    # >>> SOLUTION
    model.eval()  # dropout off, BatchNorm uses running statistics (and does not update them)
    total, correct, n = 0.0, 0, 0
    with torch.no_grad():  # no graph: less memory, faster, and nothing can leak into .grad
        for x, y in loader:
            x, y = x.to(device), y.to(device)
            out = model(x)
            total += loss_fn(out, y).item() * x.shape[0]
            correct += (out.argmax(dim=1) == y).sum().item()
            n += x.shape[0]
    return total / max(n, 1), correct / max(n, 1)
    # <<< SOLUTION


def fit(
    model: nn.Module,
    train_loader: Iterable,
    val_loader: Iterable,
    optimizer: torch.optim.Optimizer,
    loss_fn: LossFn,
    epochs: int,
    device: str | torch.device = "cpu",
) -> dict[str, list[float]]:
    # >>> SOLUTION
    model.to(device)
    history: dict[str, list[float]] = {"train_loss": [], "val_loss": [], "val_acc": []}
    for _ in range(epochs):
        history["train_loss"].append(train_one_epoch(model, train_loader, optimizer, loss_fn, device))
        val_loss, val_acc = evaluate(model, val_loader, loss_fn, device)
        history["val_loss"].append(val_loss)
        history["val_acc"].append(val_acc)
    return history
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * The five lines, in this order: zero_grad, forward, loss, backward, step. zero_grad may also
#   go right after step; what matters is exactly one reset per update. Forgetting it makes
#   every step use the sum of all past gradients (training diverges or crawls).
# * eval() vs no_grad(): orthogonal. eval() changes layer BEHAVIOUR (Dropout, BatchNorm);
#   no_grad() changes AUTOGRAD (no graph recorded). Using only no_grad keeps dropout on and lets
#   BatchNorm update its running stats from validation data (data leakage + noisy metrics);
#   using only eval() builds a graph for nothing (memory). torch.inference_mode() is a
#   stricter, slightly faster no_grad for pure evaluation.
# * Why sample-weighted: with 10 samples in batches of 4, 4, 2, the mean of batch means
#   gives the last 2 samples weight 1/6 each instead of 1/10. It matters for small validation
#   sets and for any metric you compare across batch sizes.
# * `loss.item()` synchronises with the GPU; in fast loops log every N steps, or accumulate a
#   detached tensor and call .item() once per epoch. Avoid `total += loss`: it links the graph of
#   every batch to `total`. After backward() the saved activations are already freed, so only
#   the small graph nodes pile up; without backward() (a validation loop that forgot no_grad)
#   every activation stays in memory, and that is the classic leak.
# * set_to_none=True (the default now) frees gradient memory and lets the optimiser skip params
#   that received no gradient; zeros would still be "stepped" by momentum/weight decay.
# * Extensions interviewers ask for next: LR scheduler step (pt10), gradient clipping between
#   backward and step (pt10), gradient accumulation (pt15), mixed precision (torch.autocast +
#   GradScaler for fp16), early stopping on val_loss with a best-checkpoint copy (pt15),
#   seeding and determinism (pt15).
# * Related: db01 (a buggy version of this loop), pt08 (DataLoader), pt15 (checkpoints).
# <<< HIDE
