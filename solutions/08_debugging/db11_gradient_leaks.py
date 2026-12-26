"""db11 · Gradients Leaking Where They Shouldn't (3 bugs)  (medium · 25 min)

Skills: requires_grad, stop-gradient (detach), autograd and in-place ops, .data      Similar: SimSiam (Chen & He, 2021)
Why it matters: controlling where gradients flow is the core of frozen-backbone fine-tuning, linear
probes, teacher-student and JEPA-style training. Getting it wrong never crashes; the model silently
trains the wrong thing. Interviewers ask "which parameters get a gradient here, and why?".

The situation
-------------
A SimSiam-style head is trained on top of a PRETRAINED backbone that must stay frozen:

    f = backbone(x)    z = projector(f)    p = predictor(z)
    D(p, z) = - mean over the batch of < p / ||p||, stopgrad(z) / ||z|| >
    loss = ( D(p1, z2) + D(p2, z1) ) / 2          for two views x1, x2 of the same inputs

  * `make_optimizer(model, lr=0.05)`: freezes `model.backbone` (its parameters must not require grad)
    and returns SGD (momentum 0.9, weight decay 1e-4) over the parameters that are still trainable.
  * `l2_normalise(v, eps=1e-8)`: v / max(||v||, eps) along the last dim. Differentiable, and it must not
    modify its input.
  * `simsiam_loss(model, x1, x2)`: the loss above; the stop-gradient means the target branch z is
    treated as a constant, so gradients reach the projector only through p.
  * `train_step(model, opt, x1, x2)` (given): one optimiser step, returns the loss.

Observed: within about 50 steps the projector outputs blow up to inf (the logged loss reads -0.0 or
nan), and the weights of the "frozen" backbone have changed by orders of magnitude.
torch.autograd.gradcheck fails on l2_normalise. A colleague who patched the normalisation reports the
next layer of symptoms: the loss now drops to -1 within 50 steps while all normalised outputs become
the same vector (collapse), and the backbone still drifts. There are exactly 3 bugs.

What the tests check
--------------------
  * After make_optimizer and a few training steps: backbone parameters unchanged and without
    gradients, projector and predictor parameters changed.
  * l2_normalise: values and gradients equal those of F.normalize; the input is left untouched.
  * simsiam_loss: value and parameter gradients equal a reference with an explicit stop-gradient.
"""

from __future__ import annotations

import torch
import torch.nn as nn

# >>> HIDE
HINTS = [
    "Checksum every parameter group before and after a training step ({n: p.detach().clone() for n, p in "
    "model.named_parameters()}). Which groups move? Then print p.requires_grad for the backbone.",
    "nn.Module happily accepts any new attribute: `module.requires_grad = False` just stores a Python "
    "attribute. The method that changes the parameters is module.requires_grad_(False).",
    "Compare l2_normalise's gradient with F.normalize's on a random input. Operations on .data are "
    "invisible to autograd: the backward pass behaves as if they never happened.",
    "Stop-gradient in PyTorch is .detach(). Where is it in simsiam_loss?",
]
# <<< HIDE


class SiameseNet(nn.Module):
    def __init__(self, in_dim: int = 8, feat_dim: int = 16, proj_dim: int = 8):
        super().__init__()
        self.backbone = nn.Sequential(nn.Linear(in_dim, feat_dim), nn.ReLU(), nn.Linear(feat_dim, feat_dim))
        self.projector = nn.Linear(feat_dim, proj_dim)
        self.predictor = nn.Sequential(nn.Linear(proj_dim, proj_dim), nn.ReLU(), nn.Linear(proj_dim, proj_dim))


def make_optimizer(model: SiameseNet, lr: float = 0.05) -> torch.optim.Optimizer:
    # >>> SOLUTION
    model.backbone.requires_grad_(False)  # the method, not an attribute assignment
    params = [p for p in model.parameters() if p.requires_grad]
    return torch.optim.SGD(params, lr=lr, momentum=0.9, weight_decay=1e-4)
    # === STUB
    # model.backbone.requires_grad = False
    # params = [p for p in model.parameters() if p.requires_grad]
    # return torch.optim.SGD(params, lr=lr, momentum=0.9, weight_decay=1e-4)
    # <<< SOLUTION


def l2_normalise(v: torch.Tensor, eps: float = 1e-8) -> torch.Tensor:
    # >>> SOLUTION
    # Out of place: autograd records the division and the norm, and the caller's tensor is untouched.
    return v / v.norm(dim=-1, keepdim=True).clamp_min(eps)
    # === STUB
    # v.data /= v.data.norm(dim=-1, keepdim=True).clamp_min(eps)
    # return v
    # <<< SOLUTION


def simsiam_loss(model: SiameseNet, x1: torch.Tensor, x2: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    z1 = model.projector(model.backbone(x1))
    z2 = model.projector(model.backbone(x2))
    p1, p2 = model.predictor(z1), model.predictor(z2)

    def neg_cos(p: torch.Tensor, z: torch.Tensor) -> torch.Tensor:
        return -(l2_normalise(p) * l2_normalise(z.detach())).sum(dim=-1).mean()  # stop-gradient on z

    return 0.5 * (neg_cos(p1, z2) + neg_cos(p2, z1))
    # === STUB
    # z1 = model.projector(model.backbone(x1))
    # z2 = model.projector(model.backbone(x2))
    # p1, p2 = model.predictor(z1), model.predictor(z2)

    # def neg_cos(p: torch.Tensor, z: torch.Tensor) -> torch.Tensor:
    #     return -(l2_normalise(p) * l2_normalise(z)).sum(dim=-1).mean()

    # return 0.5 * (neg_cos(p1, z2) + neg_cos(p2, z1))
    # <<< SOLUTION


def train_step(
    model: SiameseNet, opt: torch.optim.Optimizer, x1: torch.Tensor, x2: torch.Tensor
) -> float:
    loss = simsiam_loss(model, x1, x2)
    opt.zero_grad()
    loss.backward()
    opt.step()
    return loss.item()


# >>> HIDE
# Notes
# -----
# The three bugs
# 1. `model.backbone.requires_grad = False` sets a plain Python attribute on the Module; the parameters
#    still require grad, so the list comprehension keeps them and SGD updates them. Symptom: the
#    "frozen" backbone drifts (and weight decay shrinks it too). Find it: assert not any(p.requires_grad
#    for p in model.backbone.parameters()); checksum before/after a step. Fix: requires_grad_(False)
#    (the method, with underscore) or a loop over parameters. Also consider backbone.eval() if it has
#    BatchNorm/Dropout, and torch.no_grad() around its forward to save memory.
# 2. No stop-gradient on the target branch: gradients flow into z through both terms, so the network
#    can lower the loss by moving the TARGETS towards the predictions; the cheapest way is a constant
#    output, i.e. collapse (the "loss -> -1, all outputs equal" symptom). SimSiam's key finding is that
#    the stop-gradient is what prevents this. (With the fix, the loss here also approaches -0.96, but
#    the normalised outputs keep their spread: always log a collapse metric next to the loss.)
#    Find it: compare the projector's gradient with a reference that detaches z (as the test does).
#    Fix: z.detach().
# 3. `v.data /= norm`: typically written after `v /= v.norm(...)` raised "one of the variables needed
#    for gradient computation has been modified by an inplace operation". .data silences the error by
#    hiding the operation from autograd: backward treats the normalisation as the identity. The true
#    gradient of <v/||v||, target> is orthogonal to v (scale-invariant); the identity version has a
#    component along v that keeps growing ||p||, so weights grow until overflow (inf/nan in ~50 steps
#    here). The caller's tensor is also overwritten (here z1/z2, which the predictor already saved for
#    its own backward: a second silent corruption). Find it: torch.autograd.gradcheck on double inputs,
#    or compare with F.normalize. Fix: out-of-place v / v.norm(dim=-1, keepdim=True).clamp_min(eps)
#    (= F.normalize).
#
# Method
# * "Does every parameter get the gradient it should, and ONLY those?": after backward, list
#   (name, p.grad is None, p.grad.norm()) for all parameters; after step, list which ones changed.
# * Gradient checks: torch.autograd.gradcheck on small double-precision inputs for any custom op.
# * Never use .data in new code: use torch.no_grad() for updates that should not be tracked, and
#   .detach() for values that should be constants.
#
# Follow-ups
# * detach() vs no_grad(): detach cuts one tensor out of the graph; no_grad stops recording for a whole
#   block (teacher forward, EMA updates, evaluation).
# * Frozen parameters in the optimiser: with requires_grad=False their grad stays None and SGD/AdamW
#   skip them (no weight decay either); if a grad exists (even zeros), weight decay still moves them.
# * Partial freezing (e.g. only LayerNorms trainable) and parameter groups with different lr/wd.
# Related: db06 (EMA teacher: the other way to build a target), db05 (anti-collapse by SIGReg, no
# stop-gradient needed), db01.
# <<< HIDE
