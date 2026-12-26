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

# >>> HIDE
HINTS = [
    "Test ema_update on two tiny nn.Linear layers with hand-picked weights and momentum 0.9. Then try "
    "momentum = 1 (teacher must not move) and momentum = 0 (teacher must equal the student).",
    "BatchNorm's own `momentum` argument uses the opposite convention (running = (1 - m) * running + "
    "m * batch, with m = 0.1). Which convention does the EMA-teacher rule use?",
    "What does model.parameters() NOT contain? BatchNorm's running statistics are buffers: "
    "model.buffers() or model.named_buffers().",
    "In train_step, which student weights does the teacher average in: the ones before opt.step() or "
    "the ones after? Read the order of the four lines at the end.",
]
# <<< HIDE


def make_teacher(student: nn.Module) -> nn.Module:
    teacher = copy.deepcopy(student)
    for p in teacher.parameters():
        p.requires_grad_(False)
    return teacher.eval()


@torch.no_grad()
def ema_update(teacher: nn.Module, student: nn.Module, momentum: float) -> None:
    # >>> SOLUTION
    for t, s in zip(teacher.parameters(), student.parameters()):
        t.mul_(momentum).add_(s, alpha=1 - momentum)  # keep `momentum` of the old teacher
    # Buffers are not parameters: BatchNorm running statistics must be carried over explicitly.
    for tb, sb in zip(teacher.buffers(), student.buffers()):
        if tb.dtype.is_floating_point:
            tb.mul_(momentum).add_(sb, alpha=1 - momentum)
        else:
            tb.copy_(sb)
    # === STUB
    # for t, s in zip(teacher.parameters(), student.parameters()):
    #     t.mul_(1 - momentum).add_(s, alpha=momentum)
    # <<< SOLUTION


def train_step(
    student: nn.Module,
    teacher: nn.Module,
    opt: torch.optim.Optimizer,
    x_student: torch.Tensor,
    x_teacher: torch.Tensor,
    momentum: float,
) -> float:
    # >>> SOLUTION
    with torch.no_grad():
        target = F.normalize(teacher(x_teacher), dim=-1)
    pred = F.normalize(student(x_student), dim=-1)
    loss = (pred - target).pow(2).sum(dim=-1).mean()
    opt.zero_grad()
    loss.backward()
    opt.step()
    ema_update(teacher, student, momentum)  # after the step: follow the UPDATED student
    return loss.item()
    # === STUB
    # with torch.no_grad():
    #     target = F.normalize(teacher(x_teacher), dim=-1)
    # pred = F.normalize(student(x_student), dim=-1)
    # loss = (pred - target).pow(2).sum(dim=-1).mean()
    # opt.zero_grad()
    # loss.backward()
    # ema_update(teacher, student, momentum)
    # opt.step()
    # return loss.item()
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The three bugs
# 1. Reversed momentum: t = (1 - m) t + m s. With m = 0.996 the teacher is 99.6% student after every
#    step, i.e. teacher == student: no slow target, and BYOL-style training collapses. The confusion is
#    natural because nn.BatchNorm's `momentum=0.1` means the weight of the NEW value. Find it: momentum
#    = 1 must leave the teacher unchanged; print ||teacher - student|| over steps (it should be large
#    and slowly varying, not ~0). Fix: t.mul_(m).add_(s, alpha=1 - m) (or torch._foreach_lerp_, or
#    t.lerp_(s, 1 - m)).
# 2. Buffers ignored: only parameters are averaged, so the eval-mode teacher normalises with the
#    initial running_mean = 0, running_var = 1 forever ("BatchNorm never saw any data"). Find it:
#    compare dict(teacher.named_buffers()) with the student's after training. Fix: iterate over
#    buffers too (EMA the float ones, copy the integer counters). Some codebases copy all buffers
#    instead; either way, decide explicitly. LayerNorm-only models (ViTs, I-JEPA) have no such buffers,
#    which is one reason this bug survives in code ported from them.
# 3. EMA before opt.step(): the teacher averages in the student from BEFORE this step's update, so it
#    lags one extra step. Small effect per step but a real deviation from the algorithm, and with
#    gradient accumulation or several optimiser steps per EMA call it grows. Find it: a unit test with
#    a known lr, exactly like the one here. Fix: zero_grad -> backward -> step -> EMA.
#
# Method
# * Write the invariants of an EMA: m = 1 identity, m = 0 copy, fixed point when teacher == student.
# * Check teacher/student distance, teacher requires_grad, and teacher.training at every log step.
# * Remember: state_dict() = parameters + buffers; parameters() alone misses BatchNorm statistics.
#
# Follow-ups
# * Why must the teacher get no gradient? It is a target: back-propagating into it lets both branches
#   move towards each other, which is the collapse shortcut (see db11 for stop-gradient).
# * Momentum schedules: BYOL/DINO raise m from 0.996 to 1 with a cosine schedule, so the target becomes
#   stationary at the end of training.
# * Distributed training: the EMA must be applied identically on every rank (params are already
#   synchronised after the all-reduced step), or done once and broadcast.
# * Effective averaging window of an EMA with momentum m: about 1 / (1 - m) steps (250 for 0.996).
# Related: db05 (a JEPA without EMA, anti-collapse by SIGReg), db07 (train/eval modes), db11.
# <<< HIDE
