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

# >>> HIDE
HINTS = [
    "__enter__: first resolve all modules, modules = [(n, self.model.get_submodule(n)) for n in names] (this raises "
    "on a bad name before anything is registered), then register one hook per module and keep the handles.",
    "The hook needs to know its layer name: build it in a helper, def make_hook(name): def hook(module, inputs, "
    "output): self.features[name] = output.detach().clone(); return hook.",
    "__exit__(self, exc_type, exc, tb): for h in self._handles: h.remove(); clear the list; return False.",
    "extract_features: was_training = model.training; model.eval(); with torch.no_grad(), FeatureExtractor(...) as fe: "
    "model(x); then model.train(was_training).",
]
# <<< HIDE


class FeatureExtractor:
    def __init__(self, model: nn.Module, layer_names: list[str]):
        self.model = model
        self.layer_names = list(layer_names)
        self.features: dict[str, torch.Tensor] = {}
        self._handles: list = []

    def __enter__(self) -> "FeatureExtractor":
        # >>> SOLUTION
        # Resolve every name first: a typo raises here, before any hook exists (nothing leaks).
        modules = [(name, self.model.get_submodule(name)) for name in self.layer_names]

        def make_hook(name: str):
            def hook(module: nn.Module, inputs, output: torch.Tensor) -> None:
                # detach: do not keep the graph alive; clone: detach shares memory, so a later
                # in-place op (ReLU(inplace=True)) would silently rewrite the stored features
                self.features[name] = output.detach().clone()

            return hook

        for name, module in modules:
            self._handles.append(module.register_forward_hook(make_hook(name)))
        return self
        # <<< SOLUTION

    def __exit__(self, exc_type, exc, tb) -> bool:
        # >>> SOLUTION
        for handle in self._handles:
            handle.remove()
        self._handles.clear()
        return False  # never swallow the exception
        # <<< SOLUTION


def extract_features(model: nn.Module, x: torch.Tensor, layer_names: list[str]) -> dict[str, torch.Tensor]:
    # >>> SOLUTION
    was_training = model.training
    model.eval()  # deterministic features: dropout off, BatchNorm running stats
    try:
        with torch.no_grad(), FeatureExtractor(model, layer_names) as fe:
            model(x)
    finally:
        model.train(was_training)  # restore the caller's mode even on error
    return fe.features
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why latent features for OoD / uncertainty: the softmax output of a classifier is trained to
#   be confident and discards most information about the input; intermediate representations
#   keep it. Feature-space detectors fit a density or distance on in-distribution features and
#   score test inputs: Mahalanobis distance to class means on penultimate features (Lee et al.
#   2018), KNN distance in normalised feature space (Sun et al. 2022), energy/entropy scores,
#   and LaREx-style scores on the entropy of latent representations. All of them start with
#   exactly this FeatureExtractor, run over a calibration set with extract_features.
# * The in-place trap: detach() returns a tensor that SHARES MEMORY with the output. If the
#   next layer is ReLU(inplace=True) (common in torchvision ResNets), your stored "pre-ReLU"
#   features silently become post-ReLU. clone() costs one copy and removes the doubt.
# * Leaks: a hook holds references to whatever its closure captures (here: self and its
#   features dict). Forgetting handle.remove() keeps hooks running on every forward, forever,
#   and keeps storing tensors. The context manager makes removal automatic.
# * Resolving names before registering makes __enter__ "all or nothing". Python does not call
#   __exit__ if __enter__ raises, so partial registration would leak.
# * Other hooks: register_forward_pre_hook (see/modify inputs), register_full_backward_hook
#   (gradients w.r.t. module inputs/outputs: Grad-CAM), tensor.register_hook (gradient of one
#   tensor), and with_kwargs=True for modules called with keyword arguments. Returning a value
#   from a forward hook REPLACES the module output (used for activation steering / ablations).
# * Modules that return tuples (nn.LSTM, nn.MultiheadAttention): store the element you need;
#   modules called several times per forward (weight sharing): append to a list instead.
# * Alternative without hooks: torchvision.models.feature_extraction.create_feature_extractor
#   (FX tracing) returns a new model with the requested nodes as outputs.
# * Related: pt04 (detach vs no_grad), 06_uncertainty_reliability (Mahalanobis / KNN OoD).
# <<< HIDE
