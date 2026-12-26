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


def enable_mc_dropout(model: nn.Module) -> nn.Module:
    # TODO: your code here
    raise NotImplementedError


def mc_predict(model: nn.Module, x: torch.Tensor, n_samples: int = 20) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
