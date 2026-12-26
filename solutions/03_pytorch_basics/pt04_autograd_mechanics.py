"""pt04 · Autograd Mechanics  (medium · 20 min)

Skills: torch.autograd.grad, detach, create_graph, leaf tensors    Similar: saliency maps, VQ-VAE, BYOL/JEPA
Why it matters: research code constantly needs gradients that are not "loss.backward() then
optimizer.step()": input gradients (saliency, adversarial/OoD perturbations such as ODIN),
stop-gradients (the target branch of BYOL/JEPA, VQ-VAE's straight-through trick), and
higher-order derivatives (gradient penalties, meta-learning, Hessian-vector products).
Interviewers probe whether you know what builds a graph, what frees it and where .grad goes.

Background
----------
  * Only tensors with requires_grad=True are tracked. A tensor you create is a LEAF; results
    of operations on tracked tensors have a grad_fn and form the graph.
  * loss.backward() ACCUMULATES (+=) into the .grad of every leaf that requires grad.
    torch.autograd.grad(out, inputs) instead RETURNS the gradients and touches no .grad.
  * By default the graph is freed after one backward pass; create_graph=True keeps it and
    makes the returned gradient itself differentiable (needed for second derivatives).
  * x.detach() returns a tensor sharing x's memory but cut from the graph (no gradient
    flows through it). torch.no_grad() stops recording altogether inside a block.

Problem
-------
Implement:

  * `grad_of(f, x) -> Tensor`: the gradient of the scalar f(x) w.r.t. x (same shape as x).
    x may or may not require grad. Do not modify x, do not leave anything in any `.grad`,
    and return a plain tensor (no graph attached).
  * `stop_gradient(x) -> Tensor`: identity in the forward pass, blocks all gradients.
  * `straight_through(hard, soft) -> Tensor`: forward value equals `hard`; the gradient
    flows to `soft` as if the function were the identity on `soft` (use stop_gradient).
    Used for hard one-hot samples (Gumbel-softmax "hard"), VQ-VAE codes, rounding.
  * `input_saliency(model, x, target) -> Tensor`: x is a batch (B, ...), target (B,) int64
    class ids. Return d model(x)[i, target[i]] / d x[i] for every i, shape (B, ...). The
    samples are independent (no BatchNorm in train mode). Do not modify x and do not leave
    anything in the parameters' `.grad`.
  * `second_derivative(f, x) -> Tensor`: f is an element-wise function (e.g. torch.sin).
    Return f''(x) element-wise, same shape as x. For a linear f return zeros (do not crash).

Examples
--------
    x = torch.tensor([1.0, 2.0])
    grad_of(lambda t: (t ** 3).sum(), x)        -> [3.0, 12.0]
    x = torch.tensor([3.0], requires_grad=True)
    (stop_gradient(x) * x).sum().backward();  x.grad   -> [3.0]     (not 6.0)
    second_derivative(torch.sin, torch.tensor([0.5]))  -> [-sin(0.5)] = [-0.4794]
    second_derivative(lambda t: 2 * t, torch.tensor([1.0, 2.0]))  -> [0.0, 0.0]

Aim for
-------
torch.autograd.grad everywhere (never .backward()); say which tensors are leaves.
"""

from __future__ import annotations

from typing import Callable

import torch
import torch.nn as nn

# >>> HIDE
HINTS = [
    "grad_of: work on a fresh leaf, xg = x.detach().requires_grad_(True); then "
    "(g,) = torch.autograd.grad(f(xg), xg). autograd.grad returns gradients instead of writing .grad.",
    "stop_gradient is x.detach(). straight_through: soft + stop_gradient(hard - soft). Forward: soft + hard - "
    "soft = hard; backward: the detached term is a constant, so d/d soft = identity.",
    "input_saliency: select one logit per row with gather (or logits[torch.arange(B), target]), sum them "
    "(samples are independent, so d sum / d x_i = d logit_i / d x_i) and use autograd.grad w.r.t. the input only.",
    "second_derivative: (g,) = autograd.grad(f(xg).sum(), xg, create_graph=True) gives f'(x) with a graph; "
    "then autograd.grad(g.sum(), xg). If g.requires_grad is False, f' is constant: return zeros.",
]
# <<< HIDE


def grad_of(f: Callable[[torch.Tensor], torch.Tensor], x: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    xg = x.detach().requires_grad_(True)  # fresh leaf: x itself is untouched
    (g,) = torch.autograd.grad(f(xg), xg)  # returns the gradient; no .grad is written
    return g
    # <<< SOLUTION


def stop_gradient(x: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return x.detach()
    # <<< SOLUTION


def straight_through(hard: torch.Tensor, soft: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # value: soft + hard - soft = hard;  gradient: d/d soft [soft + const] = identity
    return soft + stop_gradient(hard - soft)
    # <<< SOLUTION


def input_saliency(model: nn.Module, x: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    xg = x.detach().requires_grad_(True)
    logits = model(xg)  # (B, C)
    picked = logits.gather(1, target.view(-1, 1)).sum()  # sum_i logit_i[target_i]
    # inputs=xg only: parameter .grad fields are left alone
    (g,) = torch.autograd.grad(picked, xg)
    return g
    # <<< SOLUTION


def second_derivative(f: Callable[[torch.Tensor], torch.Tensor], x: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    xg = x.detach().requires_grad_(True)
    # f is element-wise, so d(sum f)/dx_i = f'(x_i): the sum trick gives the whole diagonal.
    (g,) = torch.autograd.grad(f(xg).sum(), xg, create_graph=True)  # keep a graph of f'
    if not g.requires_grad:  # f' does not depend on x (f linear): f'' = 0
        return torch.zeros_like(x)
    (h,) = torch.autograd.grad(g.sum(), xg, allow_unused=True)
    return torch.zeros_like(x) if h is None else h.detach()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why a fresh leaf (x.detach().requires_grad_()): calling x.requires_grad_() on the caller's
#   tensor mutates their object; and if x is not a leaf (it has a grad_fn) the graph would
#   also flow into whatever produced x. Detaching gives an independent leaf sharing memory.
# * backward() vs autograd.grad: backward accumulates into .grad of ALL leaves in the graph
#   (including model parameters); autograd.grad computes only what you ask for. For saliency
#   inside a training loop, backward() would pollute the parameter grads of the next step.
# * The sum trick needs independence: for a batch, d(sum_i y_i)/dx_j = dy_j/dx_j only if y_i
#   does not depend on x_j for i != j. BatchNorm in train mode breaks it (batch statistics);
#   for general per-sample Jacobians use torch.func.vmap(torch.func.jacrev(f)).
# * Similarly for element-wise f: the gradient of sum f(x) is the diagonal of the (diagonal)
#   Jacobian. For a general Hessian, the same trick gives Hessian-vector products:
#   Hv = grad(grad(f, x, create_graph=True) @ v, x) at the cost of two backward passes.
# * detach vs no_grad vs inference_mode vs .data:
#     - detach(): one tensor cut from the graph, shares memory (in-place edits are seen by both
#       and autograd's version counter still catches misuse).
#     - torch.no_grad(): nothing inside is recorded; results have requires_grad=False.
#     - torch.inference_mode(): like no_grad plus no version counters/view tracking (faster);
#       tensors created inside can never be used in autograd later.
#     - .data: legacy, like detach but invisible to the version counter: silent wrong grads.
# * straight_through is the pure-autograd form of the STE (pt05 writes the same thing as a
#   custom autograd.Function). stop_gradient is the heart of BYOL / SimSiam / I-JEPA target
#   branches: without it the joint embedding collapses much faster.
# * Follow-ups: "gradient penalty (WGAN-GP)": grad of D(x_hat) w.r.t. x_hat with
#   create_graph=True, then penalize (||g|| - 1)^2 and backprop through it. "Why can't I call
#   backward twice?" -> graph freed; use retain_graph=True (or recompute the forward).
# * Related: pt05 (custom Functions), pt14 (hooks), 06_uncertainty_reliability (ODIN-style
#   input perturbations use input gradients).
# <<< HIDE
