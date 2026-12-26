"""un05 · MC Dropout Inference  (medium · 20 min)

Skills: module modes (train/eval), model.modules(), torch.no_grad (PyTorch)     Similar: Gal & Ghahramani 2016
Why it matters: the cheapest Bayesian-flavoured uncertainty, and a favourite PyTorch
"gotcha" question: model.train() at test time also switches BatchNorm to batch statistics and
silently updates its running averages. Knowing exactly what .train()/.eval() touch is basic
PyTorch literacy for any research-engineer loop.

Problem
-------
PyTorch. `model` maps a batch x to logits (N, C) and may contain BatchNorm and Dropout layers,
possibly nested inside submodules.

  * enable_mc_dropout(model) -> model
        Put the whole model in eval mode, then switch ONLY the dropout layers (every nn.Dropout,
        nn.Dropout1d/2d/3d, nn.AlphaDropout, nn.FeatureAlphaDropout, wherever they sit) back to
        training mode. Return the same model object (for chaining).
  * mc_predict(model, x, n_samples=20) -> (mean_probs, samples)
        Call enable_mc_dropout, then run n_samples stochastic forward passes WITHOUT building a
        graph (torch.no_grad), turn each output into probabilities with a softmax over the last
        dimension, and return
            samples    (n_samples, N, C)  the per-pass probabilities
            mean_probs (N, C)             their average (the MC predictive distribution)
        BatchNorm running statistics must be left untouched. The model is left in MC mode;
        a later model.eval() restores ordinary deterministic inference.

Examples
--------
    model = nn.Sequential(nn.Linear(8, 32), nn.BatchNorm1d(32), nn.ReLU(), nn.Dropout(0.5), nn.Linear(32, 3))
    mean, samples = mc_predict(model, torch.randn(5, 8), n_samples=10)
    mean.shape, samples.shape       ->  (5, 3), (10, 5, 3)
    model.training, model[1].training, model[3].training   ->  False, False, True

Aim for
-------
A loop over model.modules() with isinstance, and a list comprehension of forward passes
stacked along a new first axis. Say out loud what model.train() would break.
"""

from __future__ import annotations

import torch
import torch.nn as nn

# >>> HIDE
HINTS = [
    "model.eval() recursively sets training=False on every submodule. Afterwards, walk model.modules() "
    "(recursive too) and call .train() on the dropout layers only.",
    "All dropout variants inherit from nn.modules.dropout._DropoutNd; or list them explicitly in an isinstance "
    "tuple: (nn.Dropout, nn.Dropout1d, nn.Dropout2d, nn.Dropout3d, nn.AlphaDropout, nn.FeatureAlphaDropout).",
    "with torch.no_grad(): samples = torch.stack([model(x).softmax(dim=-1) for _ in range(n_samples)]); "
    "mean_probs = samples.mean(dim=0).",
]
# <<< HIDE


def enable_mc_dropout(model: nn.Module) -> nn.Module:
    # >>> SOLUTION
    dropout_types = (nn.Dropout, nn.Dropout1d, nn.Dropout2d, nn.Dropout3d, nn.AlphaDropout, nn.FeatureAlphaDropout)
    model.eval()  # BatchNorm -> running stats (and no updates), every other layer -> inference mode
    for module in model.modules():  # recursive: finds dropout inside nested submodules
        if isinstance(module, dropout_types):
            module.train()  # only dropout keeps sampling masks
    return model
    # <<< SOLUTION


def mc_predict(model: nn.Module, x: torch.Tensor, n_samples: int = 20) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    enable_mc_dropout(model)
    with torch.no_grad():  # inference only: no graph, n_samples times less memory
        samples = torch.stack([model(x).softmax(dim=-1) for _ in range(n_samples)])  # (S, N, C)
    return samples.mean(dim=0), samples
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: n_samples full forward passes (S times the latency). Cheaper variants: run the
#   deterministic trunk once and sample dropout only in the last layers ("last-layer MC dropout"),
#   or batch the S passes by repeating x along the batch dimension (one big forward; needs memory).
# * The bug this exercise is about: model.train() for MC sampling
#     - BatchNorm then normalises with the statistics of the test batch (outputs depend on which
#       other samples are in the batch; a batch of 1 breaks) and UPDATES running_mean/var, so the
#       deployed model drifts every time you estimate uncertainty;
#     - other train-mode behaviour (stochastic depth, some augmentation layers) also switches on.
# * Other pitfalls:
#     - functional dropout, F.dropout(h, p, training=self.training) inside a custom module, follows
#       the PARENT module's flag, not a Dropout layer's: enable_mc_dropout does not see it. Either
#       use nn.Dropout modules or force training=True in an MC flag.
#     - averaging logits instead of probabilities gives a different (sharper) predictive; average
#       probabilities for the Bayesian model average.
#     - forgetting torch.no_grad(): S graphs are kept alive, memory explodes.
#     - dropout rate 0.1 in a big pretrained model gives tiny sample diversity: MC dropout
#       uncertainty is usually under-dispersed relative to deep ensembles (Ovadia et al. 2019).
# * Follow-ups:
#     - "What is it approximating?" Variational inference with a Bernoulli-mask approximate
#       posterior (Gal & Ghahramani 2016); the approximation is crude (the posterior family is fixed by
#       the dropout rate, and does not concentrate with data unless p is tuned, e.g. concrete dropout).
#     - "How do you use the samples?" Mean for prediction; the (S, N, C) array goes straight into the
#       entropy / mutual-information decomposition of un04.
#     - "Transformers / LLMs?" Most modern LLMs train without dropout, so MC dropout is unavailable;
#       sampling-based alternatives (multiple generations, semantic entropy) take its place.
# * Related: un04 (decomposition of the samples), un06 (deep ensembles, the stronger baseline).
# <<< HIDE
