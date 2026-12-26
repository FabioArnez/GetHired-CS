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

# >>> HIDE
HINTS = [
    "Skeleton: loss = closure() inside `with torch.enable_grad():` if given; then for group in "
    "self.param_groups: read lr etc. from group; for p in group['params']: if p.grad is None: continue; "
    "state = self.state[p] (a dict you fill). Return loss.",
    "SGD: if 'momentum_buffer' not in state: state['momentum_buffer'] = g.clone(); else buf.mul_(momentum).add_(g). "
    "Then p.add_(buf, alpha=-lr). g = p.grad + wd * p must be a NEW tensor (do not modify p.grad).",
    "Adam: on first use state['step'] = 0, state['exp_avg'] = torch.zeros_like(p), state['exp_avg_sq'] = "
    "torch.zeros_like(p). Then step += 1; exp_avg.mul_(b1).add_(g, alpha=1 - b1); "
    "exp_avg_sq.mul_(b2).addcmul_(g, g, value=1 - b2).",
    "Bias correction: bc1 = 1 - b1**t, bc2 = 1 - b2**t; p.addcdiv_(exp_avg / bc1, (exp_avg_sq / bc2).sqrt() + eps, "
    "value=-lr). AdamW: if self.decoupled: p.mul_(1 - lr * wd) BEFORE the update, and no wd in g.",
]
# <<< HIDE


class SGDMomentum(Optimizer):
    def __init__(self, params: Iterable, lr: float = 1e-2, momentum: float = 0.0, weight_decay: float = 0.0):
        defaults = dict(lr=lr, momentum=momentum, weight_decay=weight_decay)
        super().__init__(params, defaults)

    @torch.no_grad()  # the update must not be recorded by autograd (p is a leaf that requires grad)
    def step(self, closure: Callable[[], torch.Tensor] | None = None):
        # >>> SOLUTION
        loss = None
        if closure is not None:
            with torch.enable_grad():  # step itself runs under no_grad; the closure needs a graph
                loss = closure()
        for group in self.param_groups:
            lr, mu, wd = group["lr"], group["momentum"], group["weight_decay"]
            for p in group["params"]:
                if p.grad is None:
                    continue
                g = p.grad
                if wd != 0:
                    g = g.add(p, alpha=wd)  # out-of-place: never modify p.grad
                if mu != 0:
                    state = self.state[p]
                    if "momentum_buffer" not in state:
                        state["momentum_buffer"] = g.clone()  # first step: buf = g (no 0.9 * 0)
                    else:
                        state["momentum_buffer"].mul_(mu).add_(g)
                    g = state["momentum_buffer"]
                p.add_(g, alpha=-lr)
        return loss
        # <<< SOLUTION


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
        # >>> SOLUTION
        loss = None
        if closure is not None:
            with torch.enable_grad():
                loss = closure()
        for group in self.param_groups:
            lr, (b1, b2), eps, wd = group["lr"], group["betas"], group["eps"], group["weight_decay"]
            for p in group["params"]:
                if p.grad is None:
                    continue
                g = p.grad
                if wd != 0:
                    if self.decoupled:
                        p.mul_(1 - lr * wd)  # AdamW: shrink the weights directly
                    else:
                        g = g.add(p, alpha=wd)  # Adam: L2 term goes through the adaptive scaling
                state = self.state[p]
                if not state:
                    state["step"] = 0
                    state["exp_avg"] = torch.zeros_like(p)  # m: EMA of gradients
                    state["exp_avg_sq"] = torch.zeros_like(p)  # v: EMA of squared gradients
                state["step"] += 1
                t, m, v = state["step"], state["exp_avg"], state["exp_avg_sq"]
                m.mul_(b1).add_(g, alpha=1 - b1)
                v.mul_(b2).addcmul_(g, g, value=1 - b2)
                # bias correction: m and v start at 0, so early EMAs are biased towards 0
                bc1, bc2 = 1 - b1**t, 1 - b2**t
                denom = v.sqrt().div_(math.sqrt(bc2)).add_(eps)  # sqrt(v_hat) + eps
                p.addcdiv_(m, denom, value=-lr / bc1)  # p -= lr * m_hat / denom
        return loss
        # <<< SOLUTION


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


# >>> HIDE
# Notes
# -----
# * Why AdamW differs from Adam + L2 (Loshchilov & Hutter, 2019). With L2 the decay term
#   wd * p is added to the gradient and then divided by sqrt(v_hat): weights with a large
#   gradient history are barely regularised, weights with tiny gradients are regularised hugely.
#   On the very first step with zero data gradient, Adam+L2 moves every weight by about lr
#   towards 0 regardless of its size (m_hat / sqrt(v_hat) = sign(p)): 10 -> 9.9 in the example.
#   AdamW applies decay outside the adaptive scaling: every weight shrinks by the same factor
#   (1 - lr * wd), which is what "weight decay" means for SGD. That is why LLM recipes use
#   AdamW with wd ~0.1 and exclude biases / norms / embeddings (pt11).
# * PyTorch's AdamW multiplies the decay by lr, so with a cosine schedule the decay anneals with
#   the learning rate. The paper's version uses a separate schedule multiplier; some codebases
#   ("independent weight decay") divide wd by the peak lr to decouple them fully.
# * Bias correction: at t = 1, m = (1 - b1) g, so m_hat = g; v_hat = g^2; the first update is
#   about lr * sign(g). Without correction m would be 10x too small and sqrt(v) ~30x too small
#   at t = 1 (first update ~3 lr). eps inside vs outside the sqrt is a known source of small mismatches.
# * Memory: Adam keeps two fp32 buffers per parameter (8 bytes/param) on top of params and
#   grads: the reason for ZeRO / FSDP sharding of optimiser state, 8-bit Adam, Adafactor.
# * PyTorch SGD momentum is "p -= lr * buf, buf = mu * buf + g" (lr outside the buffer), which
#   differs from the textbook v = mu * v - lr * g when lr changes during training.
#   Nesterov: use g + mu * buf instead of buf in the update.
# * Pitfalls: updating p outside no_grad ("a leaf Variable that requires grad is being used in
#   an in-place operation"); `p = p - lr * g` rebinds a local name and never changes the model;
#   modifying p.grad in place (g += wd * p) corrupts gradients other code may read; creating
#   state for params with grad None (they would still be decayed each step).
# * Follow-ups: "Why eps?" (division by zero, also acts as a trust region: large eps -> SGD with
#   momentum); "Adam vs SGD generalisation"; "what does Lion / Muon change?" (sign of the
#   momentum; orthogonalised momentum for matrices).
# * Related: pt10 (schedules, clipping), pt11 (parameter groups), pt15 (optimizer.state_dict()).
# <<< HIDE
