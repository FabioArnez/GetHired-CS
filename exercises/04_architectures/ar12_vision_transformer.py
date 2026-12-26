"""ar12 · Vision Transformer  (medium · 35 min)

Skills: patch embedding, CLS token, learned positions, pre-LN stack    Similar: ViT (Dosovitskiy et al., 2021)
Why it matters: ViTs are the default image and video encoder in SSL and world-model work (DINO, MAE,
I-JEPA, V-JEPA, and the encoders of JEPA-style world models). You should be able to build one from
parts in a few minutes and explain why a stride-P convolution is just a linear map on patches.

Problem
-------
1. `PatchEmbed(patch_size, in_chans, d_model)`: attribute `self.proj = nn.Conv2d(in_chans, d_model,
   kernel_size=patch_size, stride=patch_size)` and `self.patch_size`. `forward(x)` maps images
   (B, C, H, W) to patch tokens (B, N, d_model), N = (H/P) * (W/P), patches in row-major order
   (left to right along the first row of patches, then the next row). H and W are multiples of P.

2. `patch_embed_via_unfold(x, proj) -> (B, N, d_model)`: the same computation WITHOUT a convolution.
   Cut x into non-overlapping P x P patches (F.unfold, or reshape/permute), flatten each patch into a
   vector of length C*P*P, and apply one matrix multiply with proj's weight reshaped to
   (d_model, C*P*P), plus proj's bias. It must agree with PatchEmbed for the same conv `proj`.

3. `ViT(img_size=32, patch_size=8, in_chans=3, n_classes=10, d_model=64, depth=4, n_heads=4,
   mlp_ratio=4.0, dropout=0.0)` for square images, with attributes:
     * `patch_embed`: PatchEmbed(patch_size, in_chans, d_model)
     * `cls_token`: nn.Parameter (1, 1, d_model)
     * `pos_embed`: nn.Parameter (1, N + 1, d_model), learned (one row per patch plus one for CLS);
       initialize cls_token and pos_embed with small random values (e.g. trunc_normal_, std 0.02)
     * `blocks`: nn.ModuleList of `depth` pre-LN encoder blocks. You may use
       nn.TransformerEncoderLayer(d_model, n_heads, dim_feedforward=int(mlp_ratio * d_model),
       dropout=dropout, activation="gelu", batch_first=True, norm_first=True)
     * `norm`: nn.LayerNorm(d_model) applied after the last block
     * `head`: nn.Linear(d_model, n_classes)
   `forward_features(x) -> (B, N + 1, d_model)`: patch tokens, prepend the CLS token (position 0),
   add pos_embed, run the blocks, apply the final norm.
   `forward(x) -> (B, n_classes)`: head applied to the CLS token of forward_features.

Examples
--------
    vit = ViT(img_size=32, patch_size=8)          # 4 x 4 = 16 patches + CLS = 17 tokens
    vit.forward_features(torch.randn(2, 3, 32, 32)).shape   -> (2, 17, 64)
    vit(torch.randn(2, 3, 32, 32)).shape                    -> (2, 10)

Shapes
------
    image (B, C, H, W) -> conv (B, D, H/P, W/P) -> flatten(2) (B, D, N) -> transpose (B, N, D)
    cat CLS -> (B, N+1, D) -> + pos_embed (1, N+1, D) -> blocks -> norm -> [:, 0] -> head (B, n_classes)
    unfold: (B, C, H, W) -> (B, C*P*P, N) -> transpose (B, N, C*P*P) -> @ W^T (C*P*P, D) -> (B, N, D)

Aim for
-------
No loops over patches. Be able to say why unfold's (c, i, j) ordering matches conv.weight.reshape(D, -1).
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


class PatchEmbed(nn.Module):
    def __init__(self, patch_size: int, in_chans: int, d_model: int):
        super().__init__()
        # TODO: store self.patch_size; create self.proj = nn.Conv2d(in_chans, d_model, ...)
        #       with kernel_size = stride = patch_size
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


def patch_embed_via_unfold(x: torch.Tensor, proj: nn.Conv2d) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


class ViT(nn.Module):
    def __init__(
        self,
        img_size: int = 32,
        patch_size: int = 8,
        in_chans: int = 3,
        n_classes: int = 10,
        d_model: int = 64,
        depth: int = 4,
        n_heads: int = 4,
        mlp_ratio: float = 4.0,
        dropout: float = 0.0,
    ):
        super().__init__()
        # TODO: create (the tests use these names)
        #   self.patch_embed = PatchEmbed(patch_size, in_chans, d_model)
        #   self.cls_token   = nn.Parameter of shape (1, 1, d_model)
        #   self.pos_embed   = nn.Parameter of shape (1, n_patches + 1, d_model)
        #   self.blocks      = nn.ModuleList of `depth` pre-LN encoder blocks
        #   self.norm        = nn.LayerNorm(d_model)
        #   self.head        = nn.Linear(d_model, n_classes)
        raise NotImplementedError

    def forward_features(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
