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
    x * cos + rotate_half(x) * sin (the formula above, vectorized). Same shape and dtype as x.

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


def rope_cos_sin(T: int, Dh: int, base: float = 10000.0) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError


def rotate_half(x: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def apply_rope(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
