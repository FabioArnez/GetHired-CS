"""pt09 · Optimisers from Scratch: SGD with Momentum, Adam, AdamW  (medium · 30 min)

Skills: torch.optim.Optimizer API (param_groups, state, step), in-place updates under no_grad
Similar: "implement Adam" (a classic ML-coding question)
Why it matters: writing Adam from memory, with bias correction and the AdamW distinction,
is one of the most common ML coding questions. It also tests whether you know how PyTorch
optimisers are structured (param_groups carry hyper-parameters, self.state carries buffers),
which you need for schedulers, parameter groups (pt11) and checkpointing (pt15).

Background
----------
torch.optim.Optimizer(params, defaults) stores `self.param_groups`: a list of dicts, each
with "params" (a list of tensors) plus hyper-parameters (the defaults, unless the group
overrides them). `self.state[p]` is a per-parameter dict for buffers (it starts empty).
`step()` reads p.grad and updates p IN PLACE; it runs under torch.no_grad(). Parameters
whose .grad is None must be skipped (no update, no decay, no state).

Problem
-------
Implement `step(closure=None)` for three optimisers whose __init__ is given. If a closure is
passed, call it (with gradients enabled) first and return its result; otherwise return None.

  * `SGDMomentum(params, lr, momentum=0.0, weight_decay=0.0)` = torch.optim.SGD with
    dampening=0, nesterov=False:
        g = grad + weight_decay * p
        buf = g                    on the first step (for this parameter)
        buf = momentum * buf + g   afterwards              (only if momentum != 0; else buf = g)
        p   = p - lr * buf
  * `Adam(params, lr=1e-3, betas=(0.9, 0.999), eps=1e-8, weight_decay=0.0)` = torch.optim.Adam.
    With t the per-parameter step count (1 on the first step):
        g = grad + weight_decay * p                        (L2 regularisation, "coupled")
        m = b1 * m + (1 - b1) * g;       v = b2 * v + (1 - b2) * g^2        (m, v start at 0)
        m_hat = m / (1 - b1^t);          v_hat = v / (1 - b2^t)
        p = p - lr * m_hat / (sqrt(v_hat) + eps)
  * `AdamW` (given: a subclass of Adam with `decoupled = True` and default weight_decay=1e-2)
    = torch.optim.AdamW. In Adam.step, when `self.decoupled` is True, do NOT add
    weight_decay * p to the gradient; instead first shrink the weights,
        p = p * (1 - lr * weight_decay)
    and then apply the Adam update with the raw gradient.

Hyper-parameters must be read from each param group (groups may have different lr/decay).

Examples
--------
    opt = Adam(model.parameters(), lr=1e-2)
    loss_fn(model(x), y).backward(); opt.step()   # identical to torch.optim.Adam(..., lr=1e-2)

    p = nn.Parameter(torch.tensor([10.0])); p.grad = torch.zeros(1)
    AdamW([p], lr=0.1, weight_decay=0.5).step();  p   -> [9.5]     (10 * (1 - 0.1 * 0.5))
    Adam([p], lr=0.1, weight_decay=0.5) on a fresh p   -> [9.9]     (moves by ~lr: see Notes)

Aim for
-------
One loop over groups, one over params, buffers in self.state[p]. Be ready to explain every
line of Adam, and why AdamW exists.
"""

from __future__ import annotations

import math
from typing import Callable, Iterable

import torch
from torch.optim import Optimizer


class SGDMomentum(Optimizer):
    def __init__(self, params: Iterable, lr: float = 1e-2, momentum: float = 0.0, weight_decay: float = 0.0):
        defaults = dict(lr=lr, momentum=momentum, weight_decay=weight_decay)
        super().__init__(params, defaults)

    @torch.no_grad()  # the update must not be recorded by autograd (p is a leaf that requires grad)
    def step(self, closure: Callable[[], torch.Tensor] | None = None):
        # TODO: your code here
        raise NotImplementedError


class Adam(Optimizer):
    decoupled = False  # AdamW sets this to True

    def __init__(
        self,
        params: Iterable,
        lr: float = 1e-3,
        betas: tuple[float, float] = (0.9, 0.999),
        eps: float = 1e-8,
        weight_decay: float = 0.0,
    ):
        defaults = dict(lr=lr, betas=betas, eps=eps, weight_decay=weight_decay)
        super().__init__(params, defaults)

    @torch.no_grad()
    def step(self, closure: Callable[[], torch.Tensor] | None = None):
        # TODO: your code here
        raise NotImplementedError


class AdamW(Adam):
    decoupled = True

    def __init__(
        self,
        params: Iterable,
        lr: float = 1e-3,
        betas: tuple[float, float] = (0.9, 0.999),
        eps: float = 1e-8,
        weight_decay: float = 1e-2,
    ):
        super().__init__(params, lr=lr, betas=betas, eps=eps, weight_decay=weight_decay)
