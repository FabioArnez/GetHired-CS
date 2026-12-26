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
  * `l2_normalize(v, eps=1e-8)`: v / max(||v||, eps) along the last dim. Differentiable, and it must not
    modify its input.
  * `simsiam_loss(model, x1, x2)`: the loss above; the stop-gradient means the target branch z is
    treated as a constant, so gradients reach the projector only through p.
  * `train_step(model, opt, x1, x2)` (given): one optimizer step, returns the loss.

Observed: within about 50 steps the projector outputs blow up to inf (the logged loss reads -0.0 or
nan), and the weights of the "frozen" backbone have changed by orders of magnitude.
torch.autograd.gradcheck fails on l2_normalize. A colleague who patched the normalization reports the
next layer of symptoms: the loss now drops to -1 within 50 steps while all normalized outputs become
the same vector (collapse), and the backbone still drifts. There are exactly 3 bugs.

What the tests check
--------------------
  * After make_optimizer and a few training steps: backbone parameters unchanged and without
    gradients, projector and predictor parameters changed.
  * l2_normalize: values and gradients equal those of F.normalize; the input is left untouched.
  * simsiam_loss: value and parameter gradients equal a reference with an explicit stop-gradient.
"""

from __future__ import annotations

import torch
import torch.nn as nn


class SiameseNet(nn.Module):
    def __init__(self, in_dim: int = 8, feat_dim: int = 16, proj_dim: int = 8):
        super().__init__()
        self.backbone = nn.Sequential(nn.Linear(in_dim, feat_dim), nn.ReLU(), nn.Linear(feat_dim, feat_dim))
        self.projector = nn.Linear(feat_dim, proj_dim)
        self.predictor = nn.Sequential(nn.Linear(proj_dim, proj_dim), nn.ReLU(), nn.Linear(proj_dim, proj_dim))


def make_optimizer(model: SiameseNet, lr: float = 0.05) -> torch.optim.Optimizer:
    model.backbone.requires_grad = False
    params = [p for p in model.parameters() if p.requires_grad]
    return torch.optim.SGD(params, lr=lr, momentum=0.9, weight_decay=1e-4)


def l2_normalize(v: torch.Tensor, eps: float = 1e-8) -> torch.Tensor:
    v.data /= v.data.norm(dim=-1, keepdim=True).clamp_min(eps)
    return v


def simsiam_loss(model: SiameseNet, x1: torch.Tensor, x2: torch.Tensor) -> torch.Tensor:
    z1 = model.projector(model.backbone(x1))
    z2 = model.projector(model.backbone(x2))
    p1, p2 = model.predictor(z1), model.predictor(z2)

    def neg_cos(p: torch.Tensor, z: torch.Tensor) -> torch.Tensor:
        return -(l2_normalize(p) * l2_normalize(z)).sum(dim=-1).mean()

    return 0.5 * (neg_cos(p1, z2) + neg_cos(p2, z1))


def train_step(
    model: SiameseNet, opt: torch.optim.Optimizer, x1: torch.Tensor, x2: torch.Tensor
) -> float:
    loss = simsiam_loss(model, x1, x2)
    opt.zero_grad()
    loss.backward()
    opt.step()
    return loss.item()
