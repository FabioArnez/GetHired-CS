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

# >>> HIDE
HINTS = [
    "fp16 has max value 65504 and smallest subnormal about 6e-8. What is 300**2 in fp16? What is 1e-4**2? "
    "What happens to eps=1e-6 added to a sum that underflowed?",
    "Do the reduction in float32 and cast only the final result back. Then look at train_step: the gradient "
    "that clip_grad_norm_ sees is the gradient of (loss * scale). Is that the gradient you want to clip?",
    "After unscaling, test torch.isfinite on every p.grad. If anything is non-finite: zero the gradients, "
    "return without opt.step(), and halve the scale.",
]
# <<< HIDE


def rms_norm(x: torch.Tensor, weight: torch.Tensor, eps: float = 1e-6) -> torch.Tensor:
    # >>> SOLUTION
    # Squares and means are range-sensitive: do the maths in float32, return the caller's dtype.
    xf = x.float()
    y = xf * torch.rsqrt(xf.pow(2).mean(dim=-1, keepdim=True) + eps) * weight.float()
    return y.to(x.dtype)
    # === STUB
    # ms = x.pow(2).mean(dim=-1, keepdim=True)
    # return x * torch.rsqrt(ms + eps) * weight.to(x.dtype)
    # <<< SOLUTION


def train_step(model: nn.Module, opt: torch.optim.Optimizer, x: torch.Tensor, y: torch.Tensor,
               scale: float, max_norm: float = 1.0) -> tuple[float, float, bool]:
    params = [p for p in model.parameters() if p.requires_grad]
    # >>> SOLUTION
    opt.zero_grad()
    loss = F.cross_entropy(model(x), y)
    (loss * scale).backward()
    for p in params:                      # unscale FIRST: clipping must see the true gradient norm
        p.grad.div_(scale)
    if not all(bool(torch.isfinite(p.grad).all()) for p in params):
        opt.zero_grad()                   # do not leave nan/inf gradients around
        return loss.item(), scale / 2, False
    torch.nn.utils.clip_grad_norm_(params, max_norm)
    opt.step()
    return loss.item(), scale, True
    # === STUB
    # opt.zero_grad()
    # loss = F.cross_entropy(model(x), y)
    # (loss * scale).backward()
    # torch.nn.utils.clip_grad_norm_(params, max_norm)
    # for p in params:
    #     p.grad.div_(scale)
    # opt.step()
    # return loss.item(), scale, True
    # <<< SOLUTION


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


# >>> HIDE
# The three bugs
# --------------
# 1. rms_norm in half precision: x.pow(2) overflows fp16 above |x| ~ 256 (max 65504) -> inf ->
#    rsqrt(inf) = 0 -> the whole row becomes 0. Tiny activations underflow the other way (1e-4 squared
#    is 1e-8, below the smallest subnormal 6e-8) -> mean 0 -> rsqrt(eps); and eps=1e-6 itself is barely
#    representable, so an all-zero row hits 0 * inf = nan when eps rounds to 0 (eps=1e-8). Fix: upcast to
#    fp32 for the reduction, cast back at the end. bf16 has fp32's range so it does not overflow, but
#    its 8 bits of mantissa make long sums inaccurate: the same rule (norms, softmax, losses in fp32)
#    is what torch.autocast applies automatically.
# 2. clip before unscale: the norm clip_grad_norm_ sees is `scale` times the true one, so it clips
#    almost always, to a norm of max_norm, then the unscale divides it again: the real update is
#    max_norm/scale in size. Order: backward -> unscale -> (check finite) -> clip -> step.
# 3. no finite check: one inf/nan gradient (scale too high, a corrupted batch) writes nan into the
#    weights (and into optimiser state such as Adam moments), permanently. GradScaler skips the
#    step and halves the scale; it also grows the scale x2 after N clean steps (growth_interval).
# Follow-ups: why is bf16 usually run without loss scaling (same exponent range as fp32, ~1e38)?
# Why do master weights and optimiser state stay in fp32 (updates of 1e-4 * w vanish below fp16
# resolution 2^-11 relative)? What does dynamic scaling cost (a host sync to read found_inf)?
# Why is the finite check placed before clipping? clip_grad_norm_ with a nan/inf norm would spread nan
# to every parameter's gradient.
# Related: db03 (unstable losses), db05 (collapsing JEPA run).
# <<< HIDE
