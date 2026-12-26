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

# >>> HIDE
HINTS = [
    "Full-batch mean = sum over micro-batches of (micro-batch mean * n_i / N). So backward on "
    "loss_fn(model(xi), yi) * (len(xi) / len(x)): gradients add up across backward calls.",
    "accumulated_step: optimizer.zero_grad() once at the start; for xi, yi in zip(x.chunk(n_micro), y.chunk(n_micro)): "
    "scaled loss, .backward(), total += scaled.item(); then a single optimizer.step().",
    "Checkpoint dict: {'model': model.state_dict(), 'optimizer': optimizer.state_dict(), 'step': step, "
    "'torch_rng': torch.get_rng_state(), 'python_rng': random.getstate(), 'numpy_rng': np.random.get_state()}.",
    "load: ckpt = torch.load(path, weights_only=False); model.load_state_dict(...); optimizer.load_state_dict(...); "
    "torch.set_rng_state(...); random.setstate(...); np.random.set_state(...).",
]
# <<< HIDE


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
    # >>> SOLUTION
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)  # seeds CPU (and all CUDA devices, if any)
    # <<< SOLUTION


def accumulated_step(
    model: nn.Module,
    optimizer: torch.optim.Optimizer,
    loss_fn: Callable[[torch.Tensor, torch.Tensor], torch.Tensor],
    x: torch.Tensor,
    y: torch.Tensor,
    n_micro: int,
) -> float:
    # >>> SOLUTION
    optimizer.zero_grad(set_to_none=True)
    N, total = x.shape[0], 0.0
    for xi, yi in zip(x.chunk(n_micro), y.chunk(n_micro)):
        # mean over the micro-batch * its share of the batch -> contributions sum to the full mean
        loss = loss_fn(model(xi), yi) * (xi.shape[0] / N)
        loss.backward()  # .grad += d(loss)/d(param): accumulation is autograd's default
        total += loss.item()
    optimizer.step()  # once, after all micro-batches
    return total
    # <<< SOLUTION


def save_checkpoint(path: str, model: nn.Module, optimizer: torch.optim.Optimizer, step: int) -> None:
    # >>> SOLUTION
    torch.save(
        {
            "model": model.state_dict(),
            "optimizer": optimizer.state_dict(),  # Adam moments and step counts live here
            "step": step,
            "torch_rng": torch.get_rng_state(),  # dropout masks, randint batches
            "python_rng": random.getstate(),
            "numpy_rng": np.random.get_state(),
        },
        path,
    )
    # <<< SOLUTION


def load_checkpoint(path: str, model: nn.Module, optimizer: torch.optim.Optimizer) -> int:
    # >>> SOLUTION
    ckpt = torch.load(path, weights_only=False)  # trusted file: contains NumPy objects
    model.load_state_dict(ckpt["model"])
    optimizer.load_state_dict(ckpt["optimizer"])  # after the model: states map to its params
    torch.set_rng_state(ckpt["torch_rng"])
    random.setstate(ckpt["python_rng"])
    np.random.set_state(ckpt["numpy_rng"])
    return ckpt["step"]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Accumulation scaling: dividing each micro-batch loss by n_micro is only right when all
#   micro-batches have the same size. With sizes 4, 4, 2 it over-weights the last two samples.
#   For token-level LLM losses the same issue appears with a different count: divide by the
#   number of non-padding tokens in the WHOLE accumulated batch, not per micro-batch (a
#   well-known bug in several popular trainers, fixed in 2024).
# * What breaks exact equivalence: BatchNorm (statistics per micro-batch), dropout (different
#   masks, fine in expectation), and floating-point summation order (tiny differences, so
#   compare with a tolerance). Gradient clipping must be applied once, after the last micro-
#   batch; in DDP, wrap all but the last backward in model.no_sync() to avoid k all-reduces.
# * Checkpoint contents: model state_dict (parameters AND buffers), optimizer state_dict
#   (Adam's exp_avg / exp_avg_sq / step: resuming without them restarts bias correction and
#   causes a loss spike), LR scheduler state_dict, step / epoch counters, RNG states (torch
#   CPU + torch.cuda.get_rng_state_all(), random, numpy), the data-loader position / sampler
#   seed, and the GradScaler state for AMP. Save to a temporary file and rename atomically, so
#   a pre-emption during saving cannot corrupt the last good checkpoint.
# * weights_only: since PyTorch 2.6, torch.load defaults to weights_only=True, which refuses
#   arbitrary pickled objects (a checkpoint is a pickle; loading an untrusted one can execute
#   code). Store RNG states as tensors / plain Python types, or pass weights_only=False only
#   for your own files.
# * Full determinism on GPU additionally needs torch.use_deterministic_algorithms(True),
#   CUBLAS_WORKSPACE_CONFIG=:4096:8 and cudnn.benchmark = False; some ops (scatter_add_ with
#   floats, index_add_) are nondeterministic on GPU because of atomic adds.
# * Follow-ups: "save only the best model" (track val metric, copy state_dict with
#   {k: v.detach().clone()}: a bare state_dict() is a view that keeps changing), "resume on a
#   different number of GPUs" (sharded / distributed checkpoints, torch.distributed.checkpoint).
# * Related: pt07 (training loop), pt09 (optimizer state), pt10 (clip after accumulation).
# <<< HIDE
