"""un02 · Temperature Scaling  (medium · 25 min)

Skills: one-parameter fitting in PyTorch, log-parametrization, LBFGS closures     Similar: Guo et al. 2017
Why it matters: the default post-hoc calibration baseline, and a compact test of PyTorch
fluency (detach the inputs, optimize an unconstrained parameter, write an LBFGS closure).
Expect the follow-ups: why it cannot change accuracy, why fit on held-out data, and when a
single scalar is not enough (dataset shift, class-dependent miscalibration).

Problem
-------
PyTorch.

Temperature scaling divides the logits of a trained classifier by one scalar T > 0,
p = softmax(z / T). T > 1 softens over-confident predictions, T < 1 sharpens under-confident
ones; the argmax, hence the accuracy, never changes. T is fitted on a held-out validation set by
minimizing the mean negative log-likelihood (cross-entropy) of the labels.

Implement

  * fit_temperature(logits, labels, max_iter=100) -> float
        logits (N, C) float tensor, labels (N,) int64 tensor. Optimize t = log T (T = exp(t)
        is then positive without any constraint), starting from T = 1, and return T as a Python
        float. Use torch.optim.LBFGS (recommended, with line_search_fn="strong_wolfe"; LBFGS
        needs a closure that recomputes the loss) or Adam with a few hundred steps.
        Do not modify the inputs, and do not let gradients flow back into them (the logits may
        arrive with requires_grad=True).

Examples
--------
    z = true logits of a calibrated model;  labels ~ softmax(z)
    fit_temperature(2.0 * z, labels)   ->  about 2.0     (over-confident by a factor 2)
    fit_temperature(0.5 * z, labels)   ->  about 0.5     (under-confident)

Shapes
------
    logits (N, C), labels (N,)  ->  float

Aim for
-------
A dozen lines. Say why you optimize log T, and why the fit must use held-out data.
"""

from __future__ import annotations

import torch
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "The only trainable thing is a scalar. Make it a leaf tensor with requires_grad=True and give it "
    "to an optimizer; detach the logits first.",
    "Parametrize T = exp(log_t) with log_t initialized to 0 (T = 1). The loss is "
    "F.cross_entropy(logits / log_t.exp(), labels).",
    "LBFGS: opt = torch.optim.LBFGS([log_t], lr=1.0, max_iter=max_iter, line_search_fn='strong_wolfe'); "
    "def closure(): opt.zero_grad(); loss = ...; loss.backward(); return loss; then opt.step(closure) once.",
]
# <<< HIDE


def fit_temperature(logits: torch.Tensor, labels: torch.Tensor, max_iter: int = 100) -> float:
    # >>> SOLUTION
    logits = logits.detach()  # the network is frozen: no graph back into it
    labels = labels.long()
    log_t = torch.zeros((), dtype=logits.dtype, requires_grad=True)  # T = exp(0) = 1
    opt = torch.optim.LBFGS([log_t], lr=1.0, max_iter=max_iter, line_search_fn="strong_wolfe")

    def closure():
        opt.zero_grad()
        loss = F.cross_entropy(logits / log_t.exp(), labels)
        loss.backward()
        return loss

    opt.step(closure)  # one step() runs up to max_iter LBFGS iterations
    return float(log_t.detach().exp())
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: each NLL evaluation is O(N C); LBFGS converges in ~10-30 evaluations on this smooth
#   1-D problem. Adam also works (lr ~ 0.01-0.05, a few hundred steps) but is slower and needs
#   tuning; a golden-section or grid search over log T is a perfectly good answer too.
# * Why log T: T must be positive; optimizing T directly can step to T <= 0 (nan / sign flip).
#   Bonus fact: the NLL is convex in the inverse temperature beta = 1/T (cross-entropy is convex
#   in the logits, and the logits beta * z are linear in beta), so the 1-D problem has a unique
#   minimum and any reasonable optimizer finds it; in log T it is not convex but still unimodal.
# * Why held-out data: on the training set the network is over-fitted and over-confident in a
#   way that does not transfer: training accuracy is near 100%, so the fitted T comes out too
#   small (often < 1) and makes the model even more confident on new data. Standard
#   practice: fit T on the validation split, report ECE/NLL on the test split.
# * Pitfalls: forgetting to detach (you backprop into the network, or error out on a second
#   backward); passing probabilities instead of logits; fitting T by minimizing ECE instead of
#   NLL (ECE is not differentiable in the bins and not a proper score); returning a tensor.
# * Follow-ups:
#     - "Does it change accuracy / AUROC of MSP?" Accuracy: no (argmax unchanged). The ranking of
#       samples by max-softmax CAN change with T (softmax max is not a monotone function of T
#       jointly across samples), so selective-prediction and OoD AUROC may move slightly.
#     - "When does it fail?" Under dataset shift the fitted T is wrong (Ovadia et al. 2019: every
#       post-hoc method degrades under shift); a single scalar cannot fix class-dependent or
#       confidence-dependent miscalibration -> vector/matrix (Dirichlet) scaling, histogram
#       binning, isotonic regression, or ensembles.
#     - "Temperature in energy scores / LLM sampling?" Same knob: energy uses T (un07); LLM sampling
#       temperature changes the sampled distribution, not the scoring model's calibration.
# * Related: un01 (ECE), un07 (energy with T), un08 (conformal needs no calibration at all).
# <<< HIDE
