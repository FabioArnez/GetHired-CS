"""ar06 · Rotary Position Embeddings (RoPE)  (medium · 30 min)

Skills: frequency tables, broadcasting, 2-D rotations                 Similar: RoFormer (Su et al., 2021), Llama
Why it matters: RoPE is the position encoding of nearly every open LLM (Llama, Mistral, Qwen,
Gemma) and appears in video and world-model transformers too. Interviewers ask you to write it,
to explain why q.k then depends only on relative position, and how context extension (NTK,
YaRN, position interpolation) changes it. The two pairing conventions are a real-world
source of silent bugs.

Problem
-------
Split each head vector x (length Dh, even) into pairs (x[i], x[i + Dh/2]) for i < Dh/2
(the "rotate-half" convention of GPT-NeoX and Hugging Face Llama). At position m, rotate pair i
by the angle m * theta_i, with theta_i = base^(-2i / Dh):

    out[i]        = x[i] * cos(m theta_i) - x[i + Dh/2] * sin(m theta_i)
    out[i + Dh/2] = x[i + Dh/2] * cos(m theta_i) + x[i] * sin(m theta_i)

Implement:

  * `rope_cos_sin(T, Dh, base=10000.0) -> (cos, sin)`: two (T, Dh) float tensors with
    cos[m, i] = cos[m, i + Dh/2] = cos(m * theta_i) (the Dh/2 angles repeated twice), same
    for sin. Raise ValueError if Dh is odd.
  * `rotate_half(x) -> tensor`: (..., Dh) -> (..., Dh), [x1, x2] -> [-x2, x1] where x1, x2
    are the first and second halves of the last dim.
  * `apply_rope(x, cos, sin) -> tensor`: x is (B, H, T, Dh), cos/sin are (T, Dh); return
    x * cos + rotate_half(x) * sin (the formula above, vectorised). Same shape and dtype as x.

RoPE is applied to queries and keys (not values), per head, after the q/k projections.

Examples
--------
    cos, sin = rope_cos_sin(T=3, Dh=4)          # theta = [1, 0.01]
    cos[:, 0] -> [1, cos 1, cos 2] = [1.0000, 0.5403, -0.4161]
    cos[:, 1] -> [1, cos .01, cos .02]
    rotate_half(torch.tensor([1., 2., 3., 4.])) -> [-3., -4., 1., 2.]
    apply_rope(x, cos, sin)[..., 0, :] == x[..., 0, :]      # position 0 is not rotated

Shapes
------
    positions (T,) outer theta (Dh/2,) -> angles (T, Dh/2) -> cat twice -> (T, Dh)
    x (B, H, T, Dh) * cos (T, Dh) broadcasts over B and H

Aim for
-------
No loops. Explain out loud why <R_m q, R_n k> depends only on m - n.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Hint 1: theta = base ** (-torch.arange(0, Dh, 2) / Dh) has Dh/2 entries; "
    "angles = torch.arange(T)[:, None] * theta[None, :] is (T, Dh/2).",
    "Hint 2: duplicate the angles to match the rotate-half pairing: emb = torch.cat([angles, angles], dim=-1) "
    "(T, Dh); return emb.cos(), emb.sin().",
    "Hint 3: rotate_half: x1, x2 = x.chunk(2, dim=-1); return torch.cat([-x2, x1], dim=-1). Then apply_rope is "
    "one line: x * cos + rotate_half(x) * sin.",
]
# <<< HIDE


def rope_cos_sin(T: int, Dh: int, base: float = 10000.0) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    if Dh % 2:
        raise ValueError(f"head dim must be even, got {Dh}")
    theta = base ** (-torch.arange(0, Dh, 2, dtype=torch.float64) / Dh)  # (Dh/2,), from 1 down to ~1/base
    pos = torch.arange(T, dtype=torch.float64)  # (T,)
    angles = pos[:, None] * theta[None, :]  # (T, Dh/2): angle of pair i at position m
    emb = torch.cat([angles, angles], dim=-1)  # (T, Dh): pair i lives at columns i and i + Dh/2
    return emb.cos().float(), emb.sin().float()  # float64 for the angles: large m * theta stays exact
    # <<< SOLUTION


def rotate_half(x: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    x1, x2 = x.chunk(2, dim=-1)  # first and second halves of the last dim
    return torch.cat([-x2, x1], dim=-1)
    # <<< SOLUTION


def apply_rope(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    # (x1, x2) -> (x1 cos - x2 sin, x2 cos + x1 sin): a 2-D rotation of every pair.
    return (x * cos + rotate_half(x) * sin).to(x.dtype)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why relative: treat pair i as a complex number z = x[i] + j x[i + Dh/2]. RoPE multiplies it
#   by e^{j m theta_i}. The real dot product of two rotated vectors is
#   sum_i Re(q_i conj(k_i) e^{j (m - n) theta_i}): the absolute positions cancel and only m - n
#   remains. So attention scores are translation invariant, while q and k themselves still
#   carry absolute position (useful for the KV cache: rotate each key once, at its position,
#   and cache the rotated key).
# * Norm preserving (a rotation), so RoPE does not change the scale of q.k; no extra
#   parameters; cost O(T * Dh), negligible next to attention.
# * Frequencies: theta_i goes from 1 rad/token (i = 0, fast, local) down to about 1/base
#   (slow, long range). The slowest pair has wavelength 2 pi base^((Dh-2)/Dh), ~ 54k tokens
#   for base 10000 and Dh = 128.
# * Two conventions: rotate-half pairs (i, i + Dh/2) (GPT-NeoX, HF Llama); interleaved pairs
#   (2i, 2i + 1) (the original RoFormer/GPT-J and Meta's reference Llama code, via
#   torch.view_as_complex). They are the same maths up to a fixed permutation of the q/k
#   projection rows, which is why HF's Llama conversion script permutes the weights. Mixing
#   them silently destroys a pretrained model.
# * Does RoPE extrapolate? Only partly. Relative scores generalise across positions, but
#   beyond the training length the slow pairs reach angles never seen in training and quality
#   drops. Context-extension tricks all rescale the angles: position interpolation (divide
#   positions by the extension factor s, then fine-tune briefly), NTK-aware scaling (raise the
#   base so fast pairs are untouched and slow pairs are interpolated), YaRN (per-frequency
#   interpolation plus an attention temperature), or simply train with a larger base
#   (Llama 3 uses 500000).
# * Common bugs: rotating v; applying RoPE before splitting heads with the wrong Dh; using
#   positions 0..T-1 during cached decoding instead of T_past..T_past+T-1 (slice cos/sin with
#   the offset); computing the angles in fp16/bf16 (large m * theta loses precision: do it in
#   fp32 or fp64, as here).
# * Follow-ups: "2-D RoPE for images/video?" (split Dh into parts rotated by row, column and
#   time index; used in ViT/video variants). "ALiBi?" (a per-head linear bias -slope * (i - j)
#   added to the scores, no rotation).
# * Related: ar02 (attention), ar08 (GQA: RoPE on the shared KV heads), ar09 (KV cache offsets).
# <<< HIDE
