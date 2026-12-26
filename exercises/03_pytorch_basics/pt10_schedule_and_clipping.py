"""pt10 · Warm-up + Cosine Schedule and Gradient Clipping  (medium · 20 min)

Skills: LR schedules with LambdaLR, global gradient-norm clipping          Similar: every LLM / ViT training recipe
Why it matters: "linear warm-up then cosine decay, AdamW, clip at 1.0" is the default recipe
for transformers (and JEPA / world-model pre-training). Interviewers ask you to write the
schedule function, plug it into PyTorch, and to implement or explain global norm clipping,
including the classic bugs (off-by-one in warm-up, clipping each tensor separately, iterating
a generator twice).

Problem
-------
  * `warmup_cosine(step, warmup_steps, total_steps, min_ratio=0.0) -> float`, the LR MULTIPLIER
    at integer `step` (0-based), in [0, 1]:
      - linear warm-up:  step / warmup_steps              for 0 <= step < warmup_steps
      - cosine decay:    min_ratio + (1 - min_ratio) * 0.5 * (1 + cos(pi * progress))
                         with progress = (step - warmup_steps) / (total_steps - warmup_steps),
                         for warmup_steps <= step <= total_steps
      - constant:        min_ratio                        for step > total_steps
    warmup_steps = 0 means no warm-up. Assume total_steps > warmup_steps.
  * `make_warmup_cosine_scheduler(optimizer, warmup_steps, total_steps, min_ratio=0.0)` ->
    a torch.optim.lr_scheduler.LambdaLR that applies warmup_cosine to every param group's
    base lr (after k calls to scheduler.step(), lr = base_lr * warmup_cosine(k, ...)).
  * `clip_grad_norm(parameters, max_norm, norm_type=2.0) -> Tensor`, same behaviour as
    torch.nn.utils.clip_grad_norm_ (do not call it):
      - `parameters` is a single tensor or any iterable of tensors (possibly a generator);
        tensors whose .grad is None are ignored;
      - total_norm = the norm_type-norm of ALL gradients viewed as one long vector
        (norm_type may be float('inf'): the largest absolute entry);
      - if total_norm > max_norm, scale every gradient in place by max_norm / (total_norm + 1e-6);
      - return total_norm (before clipping) as a 0-dim tensor (0.0 if there are no gradients).

Examples
--------
    warmup_cosine(0,   10, 110, 0.1)  -> 0.0
    warmup_cosine(5,   10, 110, 0.1)  -> 0.5
    warmup_cosine(10,  10, 110, 0.1)  -> 1.0
    warmup_cosine(60,  10, 110, 0.1)  -> 0.55     (half way: 0.1 + 0.9 * 0.5)
    warmup_cosine(110, 10, 110, 0.1)  -> 0.1
    warmup_cosine(500, 10, 110, 0.1)  -> 0.1

    two grads [3, 0] and [0, 4]: total 2-norm 5.0; clip_grad_norm(params, 1.0) returns
    tensor(5.) and leaves grads ~[0.6, 0], [0, 0.8]

Aim for
-------
A pure function for the schedule (easy to unit-test and to plot), and clipping with one
pass over the parameters.
"""

from __future__ import annotations

import math
from typing import Iterable

import torch
from torch.optim.lr_scheduler import LambdaLR


def warmup_cosine(step: int, warmup_steps: int, total_steps: int, min_ratio: float = 0.0) -> float:
    # TODO: your code here
    raise NotImplementedError


def make_warmup_cosine_scheduler(
    optimizer: torch.optim.Optimizer, warmup_steps: int, total_steps: int, min_ratio: float = 0.0
) -> LambdaLR:
    # TODO: your code here
    raise NotImplementedError


def clip_grad_norm(
    parameters: torch.Tensor | Iterable[torch.Tensor], max_norm: float, norm_type: float = 2.0
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
