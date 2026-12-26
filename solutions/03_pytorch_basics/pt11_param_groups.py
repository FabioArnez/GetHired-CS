"""pt11 · Parameter Groups: No-Decay Sets, LR Multipliers, Freezing  (medium · 20 min)

Skills: named_modules / named_parameters, optimizer param groups, requires_grad   Similar: minGPT configure_optimizers
Why it matters: every serious training script builds its optimiser from parameter groups:
no weight decay on biases, norm gains and embeddings; a smaller LR for a pretrained backbone
when fine-tuning; frozen encoders for linear probing (standard for SSL / JEPA evaluation).
It is a favourite "extend this training script" task, and name-matching bugs here are silent.

Problem
-------
A small model `TinyNet` is given (embedding -> residual blocks with LayerNorm + Linear ->
RMSNorm -> linear head); its parameter names look like
    backbone.embed.weight, backbone.blocks.0.norm.weight, backbone.blocks.0.fc.bias, ...,
    backbone.norm.weight, head.weight, head.bias
Your functions must work for any nn.Module, not only TinyNet.

A parameter name MATCHES a prefix if it equals the prefix or starts with prefix + "."
("backbone.blocks.1" matches "backbone.blocks.1.fc.weight" but NOT "backbone.blocks.10.fc.weight").

  * `split_decay(model) -> tuple[list[str], list[str]]`: names of the trainable
    (requires_grad) parameters, split into (decay, no_decay). NO decay for: every parameter
    named "bias", every parameter of a normalisation layer (nn.LayerNorm, nn.RMSNorm,
    nn.BatchNorm1d/2d/3d, nn.GroupNorm), every nn.Embedding weight. Everything else decays.
  * `freeze_by_prefix(model, prefixes) -> list[str]`: set requires_grad=False on every
    parameter whose name matches any of the prefixes; return the frozen names.
  * `build_param_groups(model, base_lr, weight_decay, lr_multipliers=None) -> list[dict]`:
    param groups for torch.optim.AdamW. Each group is a dict with keys "params" (list of
    tensors), "lr" and "weight_decay". A parameter's lr is base_lr times the multiplier of
    the LONGEST prefix in `lr_multipliers` that matches its name (1.0 if none matches); its
    weight_decay is `weight_decay` or 0.0 according to split_decay. Frozen parameters appear
    in no group; every trainable parameter appears in exactly one group; no empty groups.

Examples
--------
    model = TinyNet(n_blocks=2)
    decay, no_decay = split_decay(model)
    decay     -> ['backbone.blocks.0.fc.weight', 'backbone.blocks.1.fc.weight', 'head.weight']
    freeze_by_prefix(model, ["backbone.embed"])  -> ['backbone.embed.weight']
    groups = build_param_groups(model, 1e-3, 0.1, {"backbone": 0.1})
    torch.optim.AdamW(groups)  # 4 groups: {decay, no decay} x {lr 1e-4, lr 1e-3}

Aim for
-------
Decide per parameter from the module that directly owns it (named_modules + recurse=False),
not from string patterns like "norm" in name.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

NORM_TYPES = (nn.LayerNorm, nn.RMSNorm, nn.BatchNorm1d, nn.BatchNorm2d, nn.BatchNorm3d, nn.GroupNorm)

# >>> HIDE
HINTS = [
    "split_decay: for mod_name, mod in model.named_modules(): for p_name, p in mod.named_parameters(recurse=False): "
    "full = f'{mod_name}.{p_name}' if mod_name else p_name. Now you know the owning module's type.",
    "No decay if p_name == 'bias' or isinstance(mod, NORM_TYPES) or isinstance(mod, nn.Embedding). Skip params "
    "with requires_grad False.",
    "Prefix matching: name == prefix or name.startswith(prefix + '.'). The '.' is what stops 'blocks.1' "
    "from matching 'blocks.10'.",
    "build_param_groups: key each trainable parameter by (lr, wd) in a dict of lists, then emit one group per "
    "key: [{'params': ps, 'lr': lr, 'weight_decay': wd} for (lr, wd), ps in buckets.items()].",
]
# <<< HIDE


class Block(nn.Module):
    def __init__(self, d: int):
        super().__init__()
        self.norm = nn.LayerNorm(d)
        self.fc = nn.Linear(d, d)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x + self.fc(F.gelu(self.norm(x)))


class TinyNet(nn.Module):
    def __init__(self, vocab: int = 50, d: int = 16, n_blocks: int = 2, n_classes: int = 3):
        super().__init__()
        self.backbone = nn.ModuleDict(
            {
                "embed": nn.Embedding(vocab, d),
                "blocks": nn.ModuleList([Block(d) for _ in range(n_blocks)]),
                "norm": nn.RMSNorm(d),
            }
        )
        self.head = nn.Linear(d, n_classes)

    def forward(self, tokens: torch.Tensor) -> torch.Tensor:
        h = self.backbone["embed"](tokens)  # (B, T, d)
        for block in self.backbone["blocks"]:
            h = block(h)
        return self.head(self.backbone["norm"](h).mean(dim=1))  # (B, n_classes)


def split_decay(model: nn.Module) -> tuple[list[str], list[str]]:
    # >>> SOLUTION
    decay, no_decay = [], []
    seen: set[int] = set()
    for mod_name, mod in model.named_modules():
        for p_name, p in mod.named_parameters(recurse=False):  # only params this module owns
            if not p.requires_grad or id(p) in seen:  # skip frozen and tied duplicates
                continue
            seen.add(id(p))
            full = f"{mod_name}.{p_name}" if mod_name else p_name
            if p_name == "bias" or isinstance(mod, NORM_TYPES) or isinstance(mod, nn.Embedding):
                no_decay.append(full)
            else:
                decay.append(full)
    return decay, no_decay
    # <<< SOLUTION


def freeze_by_prefix(model: nn.Module, prefixes: list[str]) -> list[str]:
    # >>> SOLUTION
    frozen = []
    for name, p in model.named_parameters():
        if any(name == pre or name.startswith(pre + ".") for pre in prefixes):
            p.requires_grad_(False)
            frozen.append(name)
    return frozen
    # <<< SOLUTION


def build_param_groups(
    model: nn.Module, base_lr: float, weight_decay: float, lr_multipliers: dict[str, float] | None = None
) -> list[dict]:
    # >>> SOLUTION
    lr_multipliers = lr_multipliers or {}
    decay, _ = split_decay(model)
    decay = set(decay)

    def lr_for(name: str) -> float:
        matches = [pre for pre in lr_multipliers if name == pre or name.startswith(pre + ".")]
        return base_lr * (lr_multipliers[max(matches, key=len)] if matches else 1.0)  # longest prefix wins

    buckets: dict[tuple[float, float], list[torch.Tensor]] = {}
    for name, p in model.named_parameters():  # de-duplicates tied parameters
        if not p.requires_grad:
            continue  # frozen: not handed to the optimiser at all
        key = (lr_for(name), weight_decay if name in decay else 0.0)
        buckets.setdefault(key, []).append(p)
    return [{"params": ps, "lr": lr, "weight_decay": wd} for (lr, wd), ps in buckets.items()]
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why no decay on biases / norm gains / embeddings: weight decay pulls parameters towards 0.
#   For a LayerNorm gain, 0 means "switch the feature off", not "simpler function"; biases have
#   no scale symmetry to exploit; embeddings of rare tokens get few gradient updates, so decay
#   would shrink them towards 0 between visits. The usual rule of thumb in LLM codebases:
#   decay only matrices that multiply activations (Linear / Conv weights).
# * Shortcut used by nanoGPT: decay iff p.dim() >= 2. Same answer for biases and norms, but it
#   DOES decay embedding tables; state which convention you follow.
# * Deciding from the owning module (named_modules + recurse=False) is robust; string rules
#   like "norm" in name break on a layer called "normaliser_proj" or on nn.GroupNorm named "gn".
# * Prefix matching with the "." boundary: "blocks.1" must not match "blocks.10". This bug
#   silently changes the LR of the wrong layers and nothing crashes.
# * Freezing: set requires_grad=False (no grads computed, saves memory and compute) AND keep the
#   params out of the optimiser. A frozen param left in an AdamW group with a zero (not None)
#   gradient would still be decayed every step. For BatchNorm in a frozen backbone also call
#   .eval() on it, or its running statistics keep changing.
# * Linear probing (SSL / JEPA evaluation): freeze the encoder, train only a linear head on top
#   of detached features; fine-tuning often uses layer-wise LR decay (lr * 0.75^(L - l)), which
#   is exactly lr_multipliers with one prefix per block.
# * Checking your groups: sum of group sizes == number of trainable params; each param in one
#   group (torch raises "some parameters appear in more than one parameter group").
# * Related: pt06 (registration), pt09 (optimisers), pt10 (schedules act per group).
# <<< HIDE
