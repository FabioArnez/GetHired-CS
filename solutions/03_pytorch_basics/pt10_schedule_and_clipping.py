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

# >>> HIDE
HINTS = [
    "warmup_cosine: three branches (warm-up, cosine, after the end). Clamp progress to at most 1 and the "
    "last branch comes for free.",
    "LambdaLR(optimizer, lr_lambda=lambda s: warmup_cosine(s, warmup_steps, total_steps, min_ratio)). "
    "LambdaLR multiplies each group's initial lr by the returned factor.",
    "clip_grad_norm: materialise first, grads = [p.grad for p in params if p.grad is not None] (a generator "
    "can only be iterated once). The total 2-norm is the 2-norm of the per-tensor 2-norms: "
    "torch.linalg.vector_norm(torch.stack([torch.linalg.vector_norm(g, p) for g in grads]), p).",
    "Scale in place with g.mul_(coef), coef = max_norm / (total + 1e-6), only when coef < 1.",
]
# <<< HIDE


def warmup_cosine(step: int, warmup_steps: int, total_steps: int, min_ratio: float = 0.0) -> float:
    # >>> SOLUTION
    if step < warmup_steps:
        return step / warmup_steps  # 0 at step 0, reaches 1 at step == warmup_steps
    progress = (step - warmup_steps) / max(1, total_steps - warmup_steps)
    progress = min(progress, 1.0)  # after total_steps: stay at the floor
    return min_ratio + (1.0 - min_ratio) * 0.5 * (1.0 + math.cos(math.pi * progress))
    # <<< SOLUTION


def make_warmup_cosine_scheduler(
    optimizer: torch.optim.Optimizer, warmup_steps: int, total_steps: int, min_ratio: float = 0.0
) -> LambdaLR:
    # >>> SOLUTION
    return LambdaLR(optimizer, lambda s: warmup_cosine(s, warmup_steps, total_steps, min_ratio))
    # <<< SOLUTION


def clip_grad_norm(
    parameters: torch.Tensor | Iterable[torch.Tensor], max_norm: float, norm_type: float = 2.0
) -> torch.Tensor:
    # >>> SOLUTION
    if isinstance(parameters, torch.Tensor):
        parameters = [parameters]
    grads = [p.grad for p in parameters if p.grad is not None]  # materialise: generators run once
    if not grads:
        return torch.tensor(0.0)
    norm_type = float(norm_type)
    # ||concat(g_1, ..., g_n)||_p == ||(||g_1||_p, ..., ||g_n||_p)||_p  (also for p = inf)
    per_tensor = torch.stack([torch.linalg.vector_norm(g.detach(), norm_type) for g in grads])
    total = torch.linalg.vector_norm(per_tensor, norm_type)
    coef = max_norm / (total + 1e-6)
    if coef < 1:
        for g in grads:
            g.detach().mul_(coef)  # in place: the optimiser reads p.grad
    return total
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why warm-up: at initialisation Adam's second-moment estimates are noisy and the gradients
#   of a fresh transformer are large and badly conditioned; a full LR from step 0 often
#   diverges (loss spikes, attention logit blow-up). Warm-up lets v_hat settle.
# * Why cosine: anneals smoothly to a floor; most of the loss drop at the end comes from the
#   LR decreasing. Alternatives: linear decay, inverse-sqrt, WSD (warm-up / stable / decay:
#   constant then a short decay; lets you branch checkpoints at any time).
# * Conventions differ by one step (step / warmup vs (step + 1) / warmup): state yours.
#   LambdaLR evaluates the lambda at construction (step 0), so with this one the very first
#   optimizer.step() uses lr = 0. Call scheduler.step() once per optimizer.step(), AFTER it.
# * Clipping is GLOBAL: one norm over all parameters, one common scale factor, so the update
#   direction is preserved. Clipping each tensor separately (or clamp_ per element, which is
#   clip_grad_value_) changes the direction.
# * Order inside the loop: backward -> (unscale if using AMP GradScaler) -> clip -> step.
#   Clipping scaled fp16 gradients without unscaling clips against the wrong norm.
# * Return value: log it. Spikes in the pre-clip norm are the earliest warning of instability.
#   torch's version also has error_if_nonfinite to catch inf/nan norms.
# * Pitfall seen in real code: clip_grad_norm(model.parameters(), ...) implemented with two
#   passes over the argument; the second pass sees an exhausted generator and silently clips
#   nothing.
# * Follow-ups: "why +1e-6?" (avoid division by zero, and coef slightly < max/total);
#   "clip before or after gradient accumulation?" (after the last micro-batch, on the summed
#   gradient, see pt15); "adaptive gradient clipping (AGC)?" (clip per unit relative to the
#   weight norm, NFNets).
# * Related: pt09 (optimisers), pt11 (param groups: different base lrs are all scaled), pt15.
# <<< HIDE
