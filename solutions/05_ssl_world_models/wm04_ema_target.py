"""wm04 · EMA Target Network and Momentum Schedule  (easy · 20 min)

Skills: deepcopy, requires_grad, torch.no_grad, torch._foreach_* ops       Similar: BYOL, DINO, I-JEPA, V-JEPA
Why it matters: the exponential-moving-average (EMA) "teacher" is the anti-collapse device of
the BYOL / DINO / I-JEPA / V-JEPA lineage. Interviewers check the details: the target gets no
gradients, the update runs under no_grad AFTER optimizer.step(), buffers are handled, and
the momentum follows a schedule.

Problem
-------
1. `make_target(online) -> nn.Module`: an independent deep copy of `online` whose parameters
   all have requires_grad = False.
2. `ema_update(target, online, m) -> None`: in place, under torch.no_grad(),
       target_param <- m * target_param + (1 - m) * online_param
   for every pair of parameters (same order as .parameters()), using the fused list ops
   torch._foreach_mul_ and torch._foreach_add_. Then COPY every buffer of `online` into the
   matching buffer of `target` (running statistics are copied, not averaged).
   m = 1 leaves the parameters unchanged; m = 0 copies the online parameters.
3. `momentum_schedule(step, total_steps, m0=0.996, m1=1.0) -> float`: cosine ramp from m0 at
   step 0 to m1 at step total_steps:
       m = m1 - (m1 - m0) * (cos(pi * step / total_steps) + 1) / 2

Examples
--------
    momentum_schedule(0, 100)    -> 0.996
    momentum_schedule(50, 100)   -> 0.998
    momentum_schedule(100, 100)  -> 1.0
    target = make_target(online); ema_update(target, online, 0.9)
        -> every target param = 0.9 * old target param + 0.1 * online param

Aim for
-------
One _foreach_mul_ and one _foreach_add_ over the whole parameter list (no per-tensor loop for
the parameters). Know why this runs after optimizer.step().
"""

from __future__ import annotations

import copy
import math

import torch
import torch.nn as nn

# >>> HIDE
HINTS = [
    "make_target: t = copy.deepcopy(online); then t.requires_grad_(False) (or loop over t.parameters()).",
    "ema_update: collect tp = list(target.parameters()), op = list(online.parameters()) inside "
    "`with torch.no_grad():`.",
    "torch._foreach_mul_(tp, m) scales every target tensor in place; torch._foreach_add_(tp, op, alpha=1 - m) "
    "adds (1 - m) * online. Then for tb, ob in zip(target.buffers(), online.buffers()): tb.copy_(ob).",
]
# <<< HIDE


def make_target(online: nn.Module) -> nn.Module:
    # >>> SOLUTION
    target = copy.deepcopy(online)  # independent storage: later online updates do not leak in
    target.requires_grad_(False)  # the target is never trained by backprop
    return target
    # <<< SOLUTION


def ema_update(target: nn.Module, online: nn.Module, m: float) -> None:
    # >>> SOLUTION
    with torch.no_grad():  # the update itself must not be recorded by autograd
        tp = list(target.parameters())
        op = list(online.parameters())
        torch._foreach_mul_(tp, m)  # one fused op over the whole list
        torch._foreach_add_(tp, op, alpha=1.0 - m)
        for tb, ob in zip(target.buffers(), online.buffers()):
            tb.copy_(ob)  # e.g. BatchNorm running stats / num_batches_tracked
    # <<< SOLUTION


def momentum_schedule(step: int, total_steps: int, m0: float = 0.996, m1: float = 1.0) -> float:
    # >>> SOLUTION
    progress = min(max(step / total_steps, 0.0), 1.0)
    return m1 - (m1 - m0) * (math.cos(math.pi * progress) + 1.0) / 2.0
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why an EMA target works (BYOL, SimSiam, I-JEPA / V-JEPA): the online network chases a
#   slowly moving target. With stop-gradient (the target gets no gradient), the collapsed
#   solution is not an easy descent direction: the online branch cannot drag the target
#   towards a constant. It is a training-dynamics argument, not a loss that collapse violates -
#   which is why the LeJEPA / LeWM lineage replaces it with an explicit regulariser (wm03, wm08).
# * Time scale: an EMA with momentum m averages over about 1 / (1 - m) steps
#   (m = 0.996 -> ~250 steps, m = 0.9999 -> ~10k). Ramping m -> 1 freezes the target at the
#   end of training, which stabilises the final phase. BYOL and DINO use this cosine ramp; the
#   I-JEPA and V-JEPA reference code uses a linear ramp between two values.
# * Order in the training step: zero_grad -> forward -> backward -> optimizer.step() -> EMA.
#   Updating before the step makes the target lag one extra step behind (it averages in the
#   pre-step weights); with gradient accumulation, update only on real optimizer steps.
# * Why _foreach: a Python loop issues one small kernel per tensor (hundreds for a ViT);
#   torch._foreach_mul_ / _foreach_add_ launch fused multi-tensor kernels. Same maths, fewer
#   launches - V-JEPA's training loop does exactly this.
# * Pitfalls: forgetting no_grad (the update builds an autograd graph and memory grows);
#   target = online (an alias, not a copy); passing target params to the optimizer; EMA in
#   bf16 - keep the target in fp32 (bf16 resolves only ~0.4-0.8% relative changes, and
#   (1 - m) * (online - target) is usually smaller, so the update rounds away); zip over
#   mismatched modules silently truncates.
# * DDP / FSDP: after the all-reduced step every rank holds the same online weights, so each
#   rank can update its own target copy with no communication. With FSDP, update the local
#   shards (the EMA is elementwise, so shards are independent).
# * Follow-ups: "Does the target need train() or eval() mode?" (it runs in no_grad; with BN,
#   mode matters); "Could the target be the online net with stop-grad (m = 0)?" (SimSiam: works
#   with a predictor, but is less stable); "Why copy buffers instead of averaging?" (integer
#   counters cannot be averaged; running stats are already averages).
# <<< HIDE
