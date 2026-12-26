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

# >>> HIDE
HINTS = [
    "PatchEmbed.forward: self.proj(x) is (B, D, H/P, W/P). flatten(2) gives (B, D, N) in row-major patch "
    "order; transpose(1, 2) gives (B, N, D).",
    "Unfold: F.unfold(x, kernel_size=P, stride=P) returns (B, C*P*P, N); each column is one flattened patch, "
    "ordered (channel, row-in-patch, col-in-patch), which is exactly the order of proj.weight.reshape(D, -1).",
    "ViT: cls = self.cls_token.expand(B, -1, -1); tokens = torch.cat([cls, patches], dim=1) + self.pos_embed. "
    "Loop over self.blocks, apply self.norm, and read the CLS token with [:, 0].",
]
# <<< HIDE


class PatchEmbed(nn.Module):
    def __init__(self, patch_size: int, in_chans: int, d_model: int):
        super().__init__()
        # >>> SOLUTION
        self.patch_size = patch_size
        # kernel = stride = P: every output position sees exactly one non-overlapping patch
        self.proj = nn.Conv2d(in_chans, d_model, kernel_size=patch_size, stride=patch_size)
        # === STUB
        # # TODO: store self.patch_size; create self.proj = nn.Conv2d(in_chans, d_model, ...)
        # #       with kernel_size = stride = patch_size
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        x = self.proj(x)  # (B, D, H/P, W/P)
        return x.flatten(2).transpose(1, 2)  # (B, N, D), row-major over the patch grid
        # <<< SOLUTION


def patch_embed_via_unfold(x: torch.Tensor, proj: nn.Conv2d) -> torch.Tensor:
    # >>> SOLUTION
    P = proj.kernel_size[0]
    patches = F.unfold(x, kernel_size=P, stride=P)  # (B, C*P*P, N), columns in row-major patch order
    W = proj.weight.reshape(proj.out_channels, -1)  # (D, C*P*P), same (c, i, j) flattening as unfold
    out = patches.transpose(1, 2) @ W.T  # (B, N, D)
    if proj.bias is not None:
        out = out + proj.bias
    return out
    # <<< SOLUTION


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
        # >>> SOLUTION
        assert img_size % patch_size == 0, "img_size must be a multiple of patch_size"
        n_patches = (img_size // patch_size) ** 2
        self.patch_embed = PatchEmbed(patch_size, in_chans, d_model)
        self.cls_token = nn.Parameter(torch.zeros(1, 1, d_model))
        self.pos_embed = nn.Parameter(torch.zeros(1, n_patches + 1, d_model))
        nn.init.trunc_normal_(self.cls_token, std=0.02)
        nn.init.trunc_normal_(self.pos_embed, std=0.02)
        self.blocks = nn.ModuleList(
            nn.TransformerEncoderLayer(
                d_model,
                n_heads,
                dim_feedforward=int(mlp_ratio * d_model),
                dropout=dropout,
                activation="gelu",
                batch_first=True,
                norm_first=True,  # pre-LN: x + f(LN(x)), stable without warm-up tricks
            )
            for _ in range(depth)
        )
        self.norm = nn.LayerNorm(d_model)  # pre-LN blocks leave the residual stream un-normalized
        self.head = nn.Linear(d_model, n_classes)
        # === STUB
        # # TODO: create (the tests use these names)
        # #   self.patch_embed = PatchEmbed(patch_size, in_chans, d_model)
        # #   self.cls_token   = nn.Parameter of shape (1, 1, d_model)
        # #   self.pos_embed   = nn.Parameter of shape (1, n_patches + 1, d_model)
        # #   self.blocks      = nn.ModuleList of `depth` pre-LN encoder blocks
        # #   self.norm        = nn.LayerNorm(d_model)
        # #   self.head        = nn.Linear(d_model, n_classes)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward_features(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        tokens = self.patch_embed(x)  # (B, N, D)
        cls = self.cls_token.expand(tokens.shape[0], -1, -1)  # (B, 1, D), shared parameter
        tokens = torch.cat([cls, tokens], dim=1) + self.pos_embed  # (B, N+1, D)
        for block in self.blocks:
            tokens = block(tokens)
        return self.norm(tokens)
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        return self.head(self.forward_features(x)[:, 0])  # classify from the CLS token
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: N = (H/P)(W/P) tokens, so attention is O(N^2 D) per layer. Halving the patch size gives 4x the
#   tokens and 16x the attention cost; that is why ViTs use P = 14 or 16 at 224 px (196-256 tokens).
# * Conv == unfold + linear: with kernel = stride = P the receptive fields do not overlap, so each output
#   is a dot product of one flattened patch with each filter. Conv2d is just the fast way to write it
#   (np15 does the general, overlapping case with im2col).
# * Why ViTs need lots of data or self-supervision: they have almost no image prior. A CNN hard-codes
#   locality and translation equivariance; a ViT only has them at the patch level and must learn the
#   rest (even the 2D layout: pos_embed is learned). Trained from scratch on ImageNet-1k they lag
#   ResNets unless heavily regularized and augmented (DeiT); with JFT-300M-scale data they win.
#   Self-supervised pre-training supplies the missing signal without labels:
#     - DINO: self-distillation between a student and an EMA teacher on different crops; CLS features
#       become excellent for k-NN and the attention maps segment objects.
#     - MAE: mask ~75% of patches, encode only the visible ones, reconstruct pixels of the masked ones.
#     - I-JEPA / V-JEPA: predict the REPRESENTATIONS (from an EMA target encoder) of masked blocks from a
#       context block. No pixel reconstruction, so the model need not waste capacity on unpredictable
#       detail; this is LeCun's argument for joint-embedding predictive architectures (see wm05-wm07).
# * Pitfalls: transposing to (B, N, D) in the wrong order (column-major patches); forgetting the CLS
#   row of pos_embed; applying the head to the mean of patch tokens while claiming CLS (both are valid
#   designs, but say which); omitting the final LayerNorm in a pre-LN stack.
# * Follow-ups an interviewer may ask:
#   - Fine-tune at a higher resolution? The number of patches changes; interpolate the patch part of
#     pos_embed as a 2D grid (bicubic) and keep the CLS row.
#   - CLS token vs global average pooling? Similar accuracy when tuned; GAP is common in MAE-style
#     fine-tuning, CLS in DINO. Register tokens (Darcet et al., 2024) add extra learnable tokens that
#     absorb the high-norm "artifact" tokens ViTs otherwise create in background patches.
#   - Fixed vs learned positions? MAE uses fixed 2D sin-cos embeddings; RoPE-2D is used in newer ViTs.
# * Related: ar04 (pre-LN block), ar02 (attention), np15 (im2col), wm05 / wm06 (JEPA masking).
# <<< HIDE
