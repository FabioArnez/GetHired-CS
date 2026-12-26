"""db06 · EMA Teacher Gone Wrong (3 bugs)  (medium · 20 min)

Skills: EMA target networks, optimiser step order, parameters vs buffers      Similar: BYOL, DINO, I-JEPA
Why it matters: every self-distillation method (BYOL, DINO, I-JEPA, V-JEPA, data2vec) has a teacher that
is an exponential moving average of the student. The update is four lines long and easy to get subtly
wrong; world-model and SSL labs expect you to write it, and to explain what each mistake does.

The situation
-------------
A student network is trained to match a teacher's output on another view of the same input. The
teacher is never trained by gradient descent; it follows the student slowly:

    teacher <- momentum * teacher + (1 - momentum) * student          (momentum ~ 0.99 - 0.999)

  * `make_teacher(student)`: a deep copy with requires_grad disabled, kept in eval mode (so its
    BatchNorm layers use running statistics; those statistics come from the student, see below).
  * `ema_update(teacher, student, momentum)`: applies the rule above to every parameter AND to every
    floating-point buffer (BatchNorm running_mean / running_var); integer buffers (num_batches_tracked)
    are copied from the student. Parameters and buffers are matched by position (same architecture).
  * `train_step(student, teacher, opt, x_student, x_teacher, momentum)`: computes the loss (squared
    distance between L2-normalised student and teacher outputs, teacher without gradient), takes one
    optimiser step on the student, then moves the teacher towards the UPDATED student. Returns the loss.

Observed: with momentum = 0.996 the teacher should lag far behind the student, yet after a few steps
its weights are almost identical to the student's, and the run collapses. The teacher, evaluated on
its own, behaves as if its BatchNorm layers had never seen any data. And a unit test that checks the
teacher after one step finds it one step behind where it should be. There are exactly 3 bugs.

What the tests check
--------------------
  * ema_update on parameters: exact values for momentum 0.9, and the extremes 1 (no change) and 0 (copy).
  * ema_update on BatchNorm buffers: running_mean / running_var follow the rule, num_batches_tracked
    is copied.
  * train_step: after the call, teacher = momentum * old teacher + (1 - momentum) * NEW student;
    the teacher never receives gradients.
"""

from __future__ import annotations

import copy

import torch
import torch.nn as nn
import torch.nn.functional as F


def make_teacher(student: nn.Module) -> nn.Module:
    teacher = copy.deepcopy(student)
    for p in teacher.parameters():
        p.requires_grad_(False)
    return teacher.eval()


@torch.no_grad()
def ema_update(teacher: nn.Module, student: nn.Module, momentum: float) -> None:
    for t, s in zip(teacher.parameters(), student.parameters()):
        t.mul_(1 - momentum).add_(s, alpha=momentum)


def train_step(
    student: nn.Module,
    teacher: nn.Module,
    opt: torch.optim.Optimizer,
    x_student: torch.Tensor,
    x_teacher: torch.Tensor,
    momentum: float,
) -> float:
    with torch.no_grad():
        target = F.normalize(teacher(x_teacher), dim=-1)
    pred = F.normalize(student(x_student), dim=-1)
    loss = (pred - target).pow(2).sum(dim=-1).mean()
    opt.zero_grad()
    loss.backward()
    ema_update(teacher, student, momentum)
    opt.step()
    return loss.item()
