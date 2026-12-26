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
    # TODO: your code here
    raise NotImplementedError


def freeze_by_prefix(model: nn.Module, prefixes: list[str]) -> list[str]:
    # TODO: your code here
    raise NotImplementedError


def build_param_groups(
    model: nn.Module, base_lr: float, weight_decay: float, lr_multipliers: dict[str, float] | None = None
) -> list[dict]:
    # TODO: your code here
    raise NotImplementedError
