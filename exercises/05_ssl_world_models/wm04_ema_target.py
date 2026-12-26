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


def make_target(online: nn.Module) -> nn.Module:
    # TODO: your code here
    raise NotImplementedError


def ema_update(target: nn.Module, online: nn.Module, m: float) -> None:
    # TODO: your code here
    raise NotImplementedError


def momentum_schedule(step: int, total_steps: int, m0: float = 0.996, m1: float = 1.0) -> float:
    # TODO: your code here
    raise NotImplementedError
