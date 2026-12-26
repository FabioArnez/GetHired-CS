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

# >>> HIDE
HINTS = [
    "SiLU: in forward, ctx.save_for_backward(x) and return x * torch.sigmoid(x). In backward, "
    "(x,) = ctx.saved_tensors, recompute s = sigmoid(x), return grad_output * (s + x * s * (1 - s)).",
    "RoundSTE.backward just returns grad_output. fake_quantize: r = round_ste(x / scale) (gradient "
    "1/scale thanks to the STE), inside = (r >= qmin) & (r <= qmax), qmin, qmax = -2**(n_bits-1), 2**(n_bits-1) - 1.",
    "Keep the gradient only where inside: torch.where(inside, r, r.detach().clamp(qmin, qmax)) * scale. "
    "The detached branch is a constant, so clipped entries get gradient 0; do not rely on clamp's gradient.",
    "GradReverse.forward: store ctx.lambd = lambd and return x.view_as(x) (a new tensor object with the "
    "same values). backward must return TWO things, one per forward input: (-ctx.lambd * grad_output, None).",
]
# <<< HIDE


class SiLUFunction(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        ctx.save_for_backward(x)  # tensors go through save_for_backward (version-checked, no leaks)
        return x * torch.sigmoid(x)
        # <<< SOLUTION

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        (x,) = ctx.saved_tensors
        s = torch.sigmoid(x)
        return grad_output * (s + x * s * (1 - s))  # chain rule: upstream * local derivative
        # <<< SOLUTION


class RoundSTE(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        return torch.round(x)
        # <<< SOLUTION

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        return grad_output  # pretend round(x) = x in the backward pass
        # <<< SOLUTION


class GradReverse(torch.autograd.Function):
    @staticmethod
    def forward(ctx, x: torch.Tensor, lambd: float) -> torch.Tensor:
        # >>> SOLUTION
        ctx.lambd = lambd  # a Python float: plain attribute, not save_for_backward
        return x.view_as(x)  # identity, returned as a new tensor object
        # <<< SOLUTION

    @staticmethod
    def backward(ctx, grad_output: torch.Tensor):
        # >>> SOLUTION
        return -ctx.lambd * grad_output, None  # one entry per forward input; lambd gets None
        # <<< SOLUTION


def silu(x: torch.Tensor) -> torch.Tensor:
    return SiLUFunction.apply(x)


def round_ste(x: torch.Tensor) -> torch.Tensor:
    return RoundSTE.apply(x)


def grad_reverse(x: torch.Tensor, lambd: float = 1.0) -> torch.Tensor:
    return GradReverse.apply(x, lambd)


def fake_quantize(x: torch.Tensor, scale: float, n_bits: int = 8) -> torch.Tensor:
    # >>> SOLUTION
    qmin, qmax = -(2 ** (n_bits - 1)), 2 ** (n_bits - 1) - 1
    r = round_ste(x / scale)  # integer grid; d r / d x = 1 / scale through the STE
    inside = (r >= qmin) & (r <= qmax)  # bool mask (bounds included), carries no gradient
    # Clipped entries become a detached constant (gradient 0). torch.clamp(r, qmin, qmax) alone
    # would also zero the gradient of entries sitting exactly on qmin / qmax.
    q = torch.where(inside, r, r.detach().clamp(qmin, qmax))
    return q * scale  # back to the real line ("fake": still stored as float)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * gradcheck compares your backward with finite differences of your forward. SiLU passes.
#   RoundSTE and GradReverse fail ON PURPOSE: round is piecewise constant (true gradient 0 almost
#   everywhere), and the identity's true gradient is +1, not -lambda. Test surrogate gradients by
#   comparing the Jacobian from backward with the Jacobian you intend (the tests here do that).
# * Why the STE works at all: the loss landscape seen through round(x) is flat almost everywhere,
#   so the true gradient carries no signal. The STE uses the gradient of a smooth surrogate
#   (identity) and relies on the rounding error being small relative to the weights. Clipping
#   the gradient outside [qmin, qmax] (the "clipped STE") stops weights drifting out of range.
# * The clamp trap: in current PyTorch, torch.clamp(v, lo, hi) back-propagates 0 when v == lo or
#   v == hi exactly (with tensor bounds it splits the gradient 0.5 / 0.5). After rounding, every
#   value in the outermost bins sits exactly on a bound, so clamp(round_ste(v)) silently freezes
#   those weights. Subgradient conventions at kinks are implementation details: when the exact
#   mask matters, build it explicitly.
#   LSQ / PACT additionally learn the scale; that needs a gradient w.r.t. scale as well.
# * Pure-autograd equivalent (no Function): x + (torch.round(x) - x).detach() (pt04's
#   straight_through). The Function version saves memory and makes intent explicit.
# * Gradient reversal (Ganin & Lempitsky 2015): features feed a domain classifier through GRL.
#   The domain head minimizes its loss; the feature extractor receives the reversed gradient, so
#   it maximizes the domain loss: features become domain-invariant. lambda is often ramped from 0
#   to 1 during training (2 / (1 + exp(-10 p)) - 1).
# * Pitfalls: returning x itself from forward (use view_as or clone so autograd sees a new output);
#   returning the wrong number of gradients from backward ("returned an incorrect number of
#   gradients"); saving intermediate tensors as ctx attributes instead of save_for_backward
#   (reference cycles and no in-place checks); forgetting that forward runs under no_grad.
# * Follow-ups: "support double backward" -> write backward with differentiable torch ops (SiLU
#   above already is) or use @once_differentiable to declare you don't; "mark non-differentiable
#   outputs" -> ctx.mark_non_differentiable (e.g. argmax indices); "stochastic rounding" ->
#   floor(x + U[0,1)) with the same STE backward.
# * Related: pt04 (straight_through with detach), 06_uncertainty_reliability (quantization reliability).
# <<< HIDE
