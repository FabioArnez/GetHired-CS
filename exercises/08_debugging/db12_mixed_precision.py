"""db12 · Mixed Precision Gone Wrong (3 bugs)  (hard · 30 min)

Skills: fp16 range and precision, loss scaling, unscale-then-clip, skipping inf/nan steps     Similar: torch.amp.GradScaler
Why it matters: mixed-precision questions (fp16 vs bf16, why loss scaling, which ops stay in fp32) appear in
LLM-lab ML-quiz and training-debugging rounds (Mistral and DeepMind-style research-engineer loops are the
usual suspects), and loss spikes or nans in half precision are a daily reality of large-scale training.
The evidence for any specific company asking this exact exercise is thin; the concepts are standard.

The situation
-------------
Two building blocks of a half-precision training setup, each with a symptom:

  * `rms_norm(x, weight, eps=1e-6)`: RMSNorm over the last dim,
        y = x / sqrt(mean(x^2, dim=-1) + eps) * weight.
    `x` arrives in float16 (or bfloat16) and the output must have the SAME dtype as `x`; `weight` is a
    float32 parameter. Observed: on activations of size a few hundred the output is all zeros, on tiny
    activations (~1e-4) it is garbage, and an all-zero row produces nan.

  * `train_step(model, opt, x, y, scale, max_norm=1.0)`: one step with STATIC loss scaling (the way
    `GradScaler` works, minus the growth schedule). Scale the loss by `scale` before backward so small
    float16 gradients do not underflow, then recover the true gradients, clip their global L2 norm to
    `max_norm`, and take the optimiser step. If any gradient is inf/nan (scale too large, bad batch) the
    step must be SKIPPED (no parameter change, no polluted gradients left behind) and the scale halved.
    Returns `(loss, new_scale, stepped)`: `loss` is the ordinary (unscaled) cross-entropy as a float,
    `new_scale` is `scale` (or `scale / 2` after a skip), `stepped` says whether the optimiser stepped.
    Observed: training with clipping barely moves the weights, and one bad batch turns every parameter
    into nan for the rest of the run.

There are exactly 3 bugs across `rms_norm` and `train_step`. Fix them without changing signatures.
(`train` at the bottom is a given driver, do not edit it.)

What the tests check
--------------------
  * `rms_norm` matches a float32 reference (cast back to the input dtype) for large, tiny and zero rows,
    and returns the input dtype.
  * `train_step` gives the same parameters as plain fp32 training with clipping, for any `scale`,
    and skips (and halves the scale) on inf/nan gradients while leaving the model untouched.
  * After a skipped step the next normal step is correct; a full `train` run recovers and learns.

Aim for
-------
Say which operations are range-sensitive (squares, sums, exp) and where the order
"scale -> backward -> unscale -> check finite -> clip -> step" matters.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


def rms_norm(x: torch.Tensor, weight: torch.Tensor, eps: float = 1e-6) -> torch.Tensor:
    ms = x.pow(2).mean(dim=-1, keepdim=True)
    return x * torch.rsqrt(ms + eps) * weight.to(x.dtype)


def train_step(model: nn.Module, opt: torch.optim.Optimizer, x: torch.Tensor, y: torch.Tensor,
               scale: float, max_norm: float = 1.0) -> tuple[float, float, bool]:
    params = [p for p in model.parameters() if p.requires_grad]
    opt.zero_grad()
    loss = F.cross_entropy(model(x), y)
    (loss * scale).backward()
    torch.nn.utils.clip_grad_norm_(params, max_norm)
    for p in params:
        p.grad.div_(scale)
    opt.step()
    return loss.item(), scale, True


def train(steps: int = 60, seed: int = 0, bad_step: int = 5) -> tuple[nn.Module, list[float], float, int]:
    """Given driver: tiny classifier, one corrupted batch at `bad_step`.
    Returns (model, losses, final_scale, n_skipped)."""
    torch.manual_seed(seed)
    g = torch.Generator().manual_seed(seed)
    X = torch.randn(256, 4, generator=g)
    Y = (X[:, 0] - X[:, 1] > 0).long()
    model = nn.Sequential(nn.Linear(4, 16), nn.ReLU(), nn.Linear(16, 2))
    opt = torch.optim.SGD(model.parameters(), lr=0.5)
    scale, losses, skipped = 2.0**12, [], 0
    for i in range(steps):
        xb = X.clone()
        if i == bad_step:
            xb[0, 0] = float("inf")
        loss, scale, stepped = train_step(model, opt, xb, Y, scale, max_norm=1.0)
        skipped += not stepped
        if stepped:
            losses.append(loss)
    return model, losses, scale, skipped
