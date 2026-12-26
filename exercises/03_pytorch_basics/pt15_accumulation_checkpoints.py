"""pt15 · Gradient Accumulation, Checkpoints and Reproducibility  (medium · 25 min)

Skills: loss scaling for accumulation, state_dict for model + optimizer, RNG state capture
Similar: "your job was pre-empted: resume it", "the batch does not fit in memory"
Why it matters: large-batch training on limited memory uses gradient accumulation, and long
runs on shared clusters get pre-empted and must resume exactly. Interviewers ask how to make
k micro-batches equal one big batch (the scaling is where people slip) and what a checkpoint
must contain for a bit-exact resume (optimizer moments and RNG states are the usual misses).

Problem
-------
  * `seed_everything(seed)`: seed Python's `random`, NumPy's global RNG and torch's CPU RNG.
  * `accumulated_step(model, optimizer, loss_fn, x, y, n_micro) -> float`: perform ONE
    optimizer update equivalent to `loss_fn(model(x), y).backward(); optimizer.step()` on the
    full batch, but computing it on `n_micro` contiguous micro-batches (e.g. torch.chunk along
    dim 0; micro-batches may have different sizes, e.g. 4, 4, 2). `loss_fn` returns the MEAN
    over its batch. Reset gradients at the start, call backward once per micro-batch, step
    once. Return the full-batch mean loss as a Python float. The model has no batch-coupled
    layers (no BatchNorm).
  * `save_checkpoint(path, model, optimizer, step)`: write one file (torch.save) holding the
    model state_dict, the optimizer state_dict, `step`, and the RNG states of torch
    (torch.get_rng_state()), Python `random` (random.getstate()) and NumPy
    (np.random.get_state()).
  * `load_checkpoint(path, model, optimizer) -> int`: restore all of that into the given
    (already constructed) model and optimizer, restore the three RNG states, return `step`.
    The file contains NumPy objects, so load it with torch.load(path, weights_only=False)
    (only ever do this for files you trust).

Resuming must be EXACT: training 5 steps, saving, building a fresh model/optimizer (even with
a different seed), loading and training 5 more steps must give bit-identical parameters to
training 10 steps without interruption (the given `train_steps` uses dropout and random
mini-batches, so RNG state matters).

Examples
--------
    seed_everything(0); a = torch.rand(1); seed_everything(0); b = torch.rand(1)   # a == b
    accumulated_step(model, opt, F.cross_entropy, x, y, n_micro=4)  -> same update as 1 big step
    save_checkpoint("ckpt.pt", model, opt, step=5); ...; load_checkpoint("ckpt.pt", model2, opt2) -> 5

Aim for
-------
Scale each micro-batch loss by its share of the batch (size / total), not by 1 / n_micro.
"""

from __future__ import annotations

import random
from typing import Callable

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F


def train_steps(
    model: nn.Module,
    optimizer: torch.optim.Optimizer,
    x: torch.Tensor,
    y: torch.Tensor,
    n_steps: int,
    batch_size: int = 8,
) -> None:
    """Given: n_steps of mini-batch training with random batches (uses the torch RNG, as does dropout)."""
    model.train()
    for _ in range(n_steps):
        idx = torch.randint(0, x.shape[0], (batch_size,))
        optimizer.zero_grad()
        F.cross_entropy(model(x[idx]), y[idx]).backward()
        optimizer.step()


def seed_everything(seed: int) -> None:
    # TODO: your code here
    raise NotImplementedError


def accumulated_step(
    model: nn.Module,
    optimizer: torch.optim.Optimizer,
    loss_fn: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
    x: torch.Tensor,
    y: torch.Tensor,
    n_micro: int,
) -> float:
    # TODO: your code here
    raise NotImplementedError


def save_checkpoint(path: str, model: nn.Module, optimizer: torch.optim.Optimizer, step: int) -> None:
    # TODO: your code here
    raise NotImplementedError


def load_checkpoint(path: str, model: nn.Module, optimizer: torch.optim.Optimizer) -> int:
    # TODO: your code here
    raise NotImplementedError
