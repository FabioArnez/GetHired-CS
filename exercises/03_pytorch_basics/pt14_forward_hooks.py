"""pt14 · Forward Hooks: Capturing Intermediate Features  (easy · 20 min)

Skills: register_forward_hook, hook handles, context managers, get_submodule    Similar: feature-space OoD detectors, probing
Why it matters: feature-space OoD detection (Mahalanobis, KNN, entropy of latent
representations as in LaREx), linear probing of SSL / JEPA encoders, and representation
analysis all need intermediate activations of a model you did not write, without editing its
forward(). Hooks do that. Interviewers check that you detach, that you clean up (leaked hooks
are a classic memory leak and a source of "why is my model slow / wrong"), and that you know
the in-place-op trap.

Background
----------
    handle = module.register_forward_hook(fn)   # fn(module, inputs, output) runs after forward
    handle.remove()                              # unregisters it
    model.get_submodule("encoder.1")             # dotted names, as in model.named_modules()

Problem
-------
  * `FeatureExtractor(model, layer_names)`: a context manager.
      - `__enter__`: look up every name with model.get_submodule(name) and register a forward
        hook on it; return self. If a name does not exist, raise (AttributeError, KeyError or
        ValueError) WITHOUT leaving any hook registered.
      - While active, every forward pass of the model stores, for each name, a detached COPY of
        that module's output in `self.features[name]` (later calls overwrite earlier ones).
        "Copy": later in-place operations (e.g. a following nn.ReLU(inplace=True)) must not
        change what you stored.
      - `__exit__`: remove every hook it registered (also when the with-block raised), and
        do not swallow the exception. `self.features` stays readable afterwards.
  * `extract_features(model, x, layer_names) -> dict[str, Tensor]`: run model(x) once in
    eval mode, without building a graph, capturing the named layers; restore the model's
    previous train/eval mode before returning; return the features dict.

Examples
--------
    model = nn.Sequential(nn.Linear(4, 8), nn.ReLU(inplace=True), nn.Linear(8, 2))
    with FeatureExtractor(model, ["0", "2"]) as fe:
        logits = model(x)
    fe.features["0"]      # (B, 8) pre-activation features, including negative values
    fe.features["2"]      # (B, 2) == logits.detach()
    # here no hook is left on any module

Aim for
-------
A small class with a dict of features and a list of handles. Clean-up in __exit__ must be
unconditional.
"""

from __future__ import annotations

import torch
import torch.nn as nn


class FeatureExtractor:
    def __init__(self, model: nn.Module, layer_names: list[str]):
        self.model = model
        self.layer_names = list(layer_names)
        self.features: dict[str, torch.Tensor] = {}
        self._handles: list = []

    def __enter__(self) -> "FeatureExtractor":
        # TODO: your code here
        raise NotImplementedError

    def __exit__(self, exc_type, exc, tb) -> bool:
        # TODO: your code here
        raise NotImplementedError


def extract_features(model: nn.Module, x: torch.Tensor, layer_names: list[str]) -> dict[str, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError
