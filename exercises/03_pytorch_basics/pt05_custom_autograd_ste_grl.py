"""pt05 · Custom autograd.Function: Straight-Through Estimator and Gradient Reversal  (medium · 25 min)

Skills: torch.autograd.Function, ctx.save_for_backward, surrogate gradients   Similar: QAT, DANN (Ganin 2015)
Why it matters: whenever the forward pass is not differentiable (rounding, sampling, argmax)
or you want a gradient that is deliberately not the true one (adversarial feature learning),
you write a custom Function. Quantization-aware training rests on the straight-through
estimator; domain-adversarial training rests on the gradient reversal layer. Interviewers
ask you to write one from memory and to explain why gradcheck would reject it.

Background
----------
A custom op subclasses torch.autograd.Function with two static methods:

    forward(ctx, *inputs)      -> output(s). Runs without recording a graph. Stash what backward
                                  needs: ctx.save_for_backward(tensors...) for tensors,
                                  ctx.<name> = value for Python scalars.
    backward(ctx, grad_output) -> one gradient per forward input (None for non-tensor inputs,
                                  or inputs that need no gradient). Receives dLoss/dOutput and
                                  returns dLoss/dInput (a vector-Jacobian product).

It is called as MyFunction.apply(x, ...), never MyFunction.forward(...) directly.

Problem
-------
  A. Warm-up. `SiLUFunction`: forward y = x * sigmoid(x); backward computes the true gradient
     dy/dx = s + x * s * (1 - s) with s = sigmoid(x), from x saved with ctx.save_for_backward.
     It must pass torch.autograd.gradcheck in float64.
  B. `RoundSTE`: forward = torch.round(x) (round half to even); backward = identity (pass the
     incoming gradient through unchanged, as if round were y = x).
     Then `fake_quantize(x, scale, n_bits=8)`: symmetric signed fake quantization
         q = clamp(round_ste(x / scale), -2**(n_bits-1), 2**(n_bits-1) - 1) * scale
     Forward and gradient must match torch.fake_quantize_per_tensor_affine(x, scale, 0, qmin, qmax):
     gradient 1 where the ROUNDED value r = round(x / scale) satisfies qmin <= r <= qmax (bounds
     included), 0 where it was clipped. Careful: torch.clamp's own gradient is 0 exactly at its
     bounds, and after rounding many entries sit exactly on qmin or qmax. Build the mask yourself.
  C. `GradReverse`: forward(ctx, x, lambd) = identity (returns x's values); backward multiplies
     the incoming gradient by -lambd. `lambd` is a Python float and gets no gradient.

The one-line wrappers `silu`, `round_ste` and `grad_reverse` are given: they show how .apply is used.

Examples
--------
    x = torch.tensor([0.4, 1.5, 2.5, -0.6], requires_grad=True)
    round_ste(x)                     -> [0., 2., 2., -1.]        (half to even: 2.5 -> 2)
    round_ste(x).sum().backward(); x.grad -> [1., 1., 1., 1.]     (true derivative would be 0)

    x = torch.tensor([1.0, -2.0], requires_grad=True)
    y = grad_reverse(x, 0.5);  y     -> [1., -2.]
    (y * torch.tensor([3.0, 4.0])).sum().backward();  x.grad -> [-1.5, -2.0]

    fake_quantize(torch.tensor([0.12, 0.5, -3.0]), scale=0.1, n_bits=4)
                                     -> [0.1, 0.5, -0.8]          (range [-8, 7] * 0.1)
    x = torch.tensor([0.74, 0.76], requires_grad=True)   # x / scale = 7.4 and 7.6
    fake_quantize(x, 0.1, 4).sum().backward(); x.grad    -> [1., 0.]  (7 is in range, 8 is clipped)

Aim for
-------
Short forward/backward bodies. Be ready to say why gradcheck fails for B and C (on purpose).
"""

from __future__ import annotations

import torch


class SiLUFunction(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


class RoundSTE(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


class GradReverse(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor, lambd: float) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor):
        # TODO: your code here
        raise NotImplementedError


def silu(x: torch.Tensor) -> torch.Tensor:
    return SiLUFunction.apply(x)


def round_ste(x: torch.Tensor) -> torch.Tensor:
    return RoundSTE.apply(x)


def grad_reverse(x: torch.Tensor, lambd: float = 1.0) -> torch.Tensor:
    return GradReverse.apply(x, lambd)


def fake_quantize(x: torch.Tensor, scale: float, n_bits: int = 8) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
