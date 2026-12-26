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


def grad_of(f: Callable[[torch.Tensor], torch.Tensor], x: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def stop_gradient(x: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def straight_through(hard: torch.Tensor, soft: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def input_saliency(model: nn.Module, x: torch.Tensor, target: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def second_derivative(f: Callable[[torch.Tensor], torch.Tensor], x: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
