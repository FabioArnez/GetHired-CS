"""pt12 · Losses from Scratch  (medium · 30 min)

Skills: log-sum-exp stability, masking with ignore_index, label smoothing, focal loss, KL direction
Similar: "implement cross-entropy", "why is BCEWithLogits stable?", distillation losses
Why it matters: losses are where numerical stability, masking and conventions bite. You will
be asked to write cross-entropy with label smoothing, explain BCE-with-logits' stable form,
implement focal loss for imbalanced detection, and use KL divergence for distillation or
calibration without getting the argument order of F.kl_div backwards. For uncertainty work
(calibration, OoD), knowing exactly what these losses compute is part of the job.

Problem
-------
Do not call F.cross_entropy, F.nll_loss, F.binary_cross_entropy(_with_logits), F.kl_div or
the nn.*Loss classes (the tests compare against them). torch.logsumexp, F.log_softmax,
F.logsigmoid, F.softplus and elementary ops are allowed. All losses return a 0-dim tensor
and must be differentiable.

  * `cross_entropy(logits, target, ignore_index=-100, label_smoothing=0.0)`:
    logits (N, C), target (N,) int64. Must equal F.cross_entropy with the same arguments
    (mean reduction). With smoothing eps, the per-sample loss is
        (1 - eps) * (-log p_target) + eps * mean_c(-log p_c)
    and samples whose target == ignore_index are excluded from the mean (their target may be
    out of range, e.g. -100, so do not index with it). If every sample is ignored, return nan
    (as PyTorch does).
  * `bce_with_logits(logits, targets)`: any shape, targets in [0, 1] (soft labels allowed),
    mean over all elements. Value AND gradient must be finite and correct for logits like
    +-1e4, and the gradient must also be right at logits exactly 0 (zero-initialised heads
    produce them; formulas built from max(x, 0) and |x| get a wrong subgradient there).
  * `focal_loss(logits, targets, gamma=2.0, alpha=0.25)`: binary focal loss (Lin et al. 2017),
    mean over all elements. With p = sigmoid(logits) and y = targets in {0, 1}:
        p_t = p if y == 1 else 1 - p;   alpha_t = alpha if y == 1 else 1 - alpha
        loss = alpha_t * (1 - p_t)**gamma * BCE(logits, y)
    alpha=None means no alpha weighting (alpha_t = 1). gamma=0, alpha=None gives plain BCE.
  * `kl_div_logits(p_logits, q_logits)`: KL(P || Q) = sum_c P_c (log P_c - log Q_c) with
    P = softmax(p_logits), Q = softmax(q_logits) over the last dim, averaged over the batch
    (rows). Equals F.kl_div(F.log_softmax(q_logits, -1), F.log_softmax(p_logits, -1),
    reduction="batchmean", log_target=True). Note the order: F.kl_div(input=log Q, target=P).

Examples
--------
    cross_entropy(torch.zeros(2, 4), torch.tensor([1, 3]))                 -> log 4 = 1.3863
    cross_entropy(torch.tensor([[2.0, 0.0], [0.0, 1.0]]), torch.tensor([0, -100]))
                                                                            -> 0.1269  (row 2 ignored)
    bce_with_logits(torch.tensor([1e4, -1e4]), torch.tensor([1.0, 1.0]))    -> 5000.0  (naive: inf/nan)
    kl_div_logits(x, x)                                                     -> 0.0

Aim for
-------
One stable formula per loss (no exp of large numbers, no log of 0). Say which direction of KL
you are computing and why.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "cross_entropy: logp = F.log_softmax(logits, 1). valid = target != ignore_index; safe = target.masked_fill(~valid, 0) "
    "so gather never sees -100. nll = -logp.gather(1, safe[:, None]).squeeze(1); smooth = -logp.mean(1).",
    "Per-sample loss = (1 - eps) * nll + eps * smooth; return loss[valid].sum() / valid.sum() "
    "(0 / 0 = nan when everything is ignored, like PyTorch).",
    "bce: log(sigmoid(x)) = -softplus(-x) and log(1 - sigmoid(x)) = -softplus(x), so "
    "loss = y * F.softplus(-x) + (1 - y) * F.softplus(x): stable for huge |x| and smooth at x = 0.",
    "focal: p_t = exp(-bce_per_element) is stable; loss = alpha_t * (1 - p_t)**gamma * bce. "
    "KL: logp, logq = log_softmax of each; (logp.exp() * (logp - logq)).sum(-1).mean().",
]
# <<< HIDE


def cross_entropy(
    logits: torch.Tensor, target: torch.Tensor, ignore_index: int = -100, label_smoothing: float = 0.0
) -> torch.Tensor:
    # >>> SOLUTION
    logp = F.log_softmax(logits, dim=1)  # (N, C), stable
    valid = target != ignore_index  # (N,) bool
    safe = target.masked_fill(~valid, 0)  # any in-range id: the row is masked out anyway
    nll = -logp.gather(1, safe.unsqueeze(1)).squeeze(1)  # -log p_target
    smooth = -logp.mean(dim=1)  # cross-entropy with the uniform distribution
    loss = (1 - label_smoothing) * nll + label_smoothing * smooth
    return loss[valid].sum() / valid.sum()  # mean over non-ignored samples only
    # <<< SOLUTION


def bce_with_logits(logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return _bce_elementwise(logits, targets).mean()
    # <<< SOLUTION


# >>> HIDE
def _bce_elementwise(x: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    # -[y log s(x) + (1 - y) log(1 - s(x))] with log s(x) = -softplus(-x), log(1 - s(x)) = -softplus(x).
    # F.softplus never exponentiates a large positive number (it returns x itself above 20), and
    # it is smooth, so autograd gives the exact gradient sigmoid(x) - y everywhere, also at x = 0.
    return y * F.softplus(-x) + (1 - y) * F.softplus(x)
# <<< HIDE


def focal_loss(
    logits: torch.Tensor, targets: torch.Tensor, gamma: float = 2.0, alpha: float | None = 0.25
) -> torch.Tensor:
    # >>> SOLUTION
    ce = _bce_elementwise(logits, targets)  # = -log p_t, stable
    p_t = torch.exp(-ce)  # probability assigned to the true class, without sigmoid(1e4) - 1 cancellation
    loss = (1 - p_t) ** gamma * ce  # down-weight easy examples (p_t -> 1)
    if alpha is not None:
        alpha_t = alpha * targets + (1 - alpha) * (1 - targets)
        loss = alpha_t * loss
    return loss.mean()
    # <<< SOLUTION


def kl_div_logits(p_logits: torch.Tensor, q_logits: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    logp = F.log_softmax(p_logits, dim=-1)
    logq = F.log_softmax(q_logits, dim=-1)
    kl_rows = (logp.exp() * (logp - logq)).sum(dim=-1)  # KL(P || Q) per row
    return kl_rows.mean()  # "batchmean": sum over classes, mean over rows
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cross-entropy = log-sum-exp minus the target logit: -log p_y = logsumexp(z) - z_y. Never
#   compute softmax then log (underflow to log 0 = -inf). Gradient w.r.t. logits:
#   softmax(z) - onehot(y) (smoothed: softmax(z) - [(1 - eps) onehot + eps / C]).
# * Label smoothing in PyTorch mixes the target with the uniform distribution over ALL C
#   classes (including the true one): target = (1 - eps) onehot + eps / C. Some papers use
#   eps / (C - 1) on the wrong classes only; they differ slightly.
# * ignore_index: the classic bug is gathering with -100 (index error on CPU, device-side
#   assert on GPU) or averaging over N instead of the number of valid tokens (loss shrinks as
#   padding grows). For LLM training, "mean over valid tokens in the batch" vs "mean per
#   sequence then mean" weights long sequences differently; know which one your code does.
# * BCE stability: sigmoid(1e4) == 1.0 in float32, so log(1 - sigmoid(x)) = log 0 = -inf, and
#   its gradient is nan. The softplus form never exponentiates a positive number.
# * The kink trap: the textbook stable form max(x, 0) - x*y + log1p(exp(-|x|)) has the right
#   VALUE everywhere, but autograd differentiates max and |x| separately; at x == 0 exactly
#   their subgradients (0 and 0) do not add up to the true derivative sigmoid(0) - y = 0.5 - y.
#   With y = 1 you get -1 instead of -0.5. Zero-initialised output layers hit x == 0 exactly
#   on the first step. PyTorch avoids it with a hand-written backward: (sigmoid(x) - y) * grad.
# * Focal loss: (1 - p_t)^gamma kills the loss of easy, well-classified examples, so the many
#   easy negatives (background anchors in detection) stop dominating. alpha = 0.25 on
#   positives looks backwards but it compensates for gamma already down-weighting negatives.
#   It also changes calibration: focal-trained models are often better calibrated than CE
#   (Mukhoti et al. 2020), a relevant talking point for uncertainty research.
# * KL argument-order trap: F.kl_div(input, target) computes KL(target || input) and expects
#   `input` to be LOG-probabilities of the model distribution Q and `target` to be
#   probabilities P (or log-probabilities with log_target=True). Passing probabilities as input,
#   or swapping them, silently computes something else. reduction="mean" divides by N*C
#   (wrong for KL); use "batchmean".
# * Forward vs reverse KL: KL(P || Q) with P the data/teacher is mass-covering (Q must put
#   mass wherever P does); KL(Q || P) is mode-seeking. Distillation uses KL(teacher || student)
#   with temperature T (and multiplies by T^2 to keep gradient scale).
# * Zero probabilities: with P_c = 0 the term 0 * log 0 should be 0 but evaluates to nan; use
#   torch.xlogy(p, p) - p * logq, or mask p > 0.
# * Related: np02 (stable softmax), pt03 (gather), 06_uncertainty_reliability (calibration).
# <<< HIDE
