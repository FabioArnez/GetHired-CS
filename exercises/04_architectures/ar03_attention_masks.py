"""ar03 · Attention Masks: Causal, Padding, Sliding Window, Block-Causal  (medium · 25 min)

Skills: broadcasting comparisons of index tensors, bool algebra     Similar: Mistral 7B (sliding window), V-JEPA 2-AC
Why it matters: most attention variants differ only in their mask. Building masks from
`arange` comparisons (no loops) and getting their shapes to broadcast against (B, H, T, S) is
routine in LLM and video world-model code, and mask bugs (off-by-one windows, leaking the
future, blocking the wrong axis) are a favourite interview follow-up.

Problem
-------
Every function returns a bool tensor with True = "query may attend to key" (row = query i,
column = key j), the convention of F.scaled_dot_product_attention. Implement:

  * `causal_mask(T, device=None) -> (T, T)`: True iff j <= i.
  * `padding_mask(lengths, T) -> (B, 1, 1, T)`: `lengths` is an int tensor (B,) giving the
    number of real tokens per sequence (right padding). True iff key position j < lengths[b].
    Only KEYS are masked, so the result broadcasts against (B, H, T_query, T).
  * `sliding_window_mask(T, window, device=None) -> (T, T)`: causal, and each query sees at
    most the last `window` positions INCLUDING itself: True iff 0 <= i - j < window.
    window >= 1 (raise ValueError otherwise); window >= T gives the plain causal mask.
  * `block_causal_mask(frame_ids) -> (..., T, T)`: `frame_ids` is an int tensor (..., T)
    giving the frame (time step) each token belongs to. Token i may attend to token j iff
    frame_ids[j] <= frame_ids[i]: everything in its own frame and in earlier frames, nothing
    in later frames. A (T,) input gives (T, T); a (B, T) input gives (B, T, T).
  * `combine(*masks) -> bool tensor`: logical AND of one or more masks, broadcasting their
    shapes (e.g. causal (T, T) & padding (B, 1, 1, T) -> (B, 1, T, T)). Raise ValueError
    when called with no masks.

Put the results on the given `device`, or on the device of the input tensor (`lengths`,
`frame_ids`). No Python loops over positions.

Examples
--------
    causal_mask(3).int()                 sliding_window_mask(4, 2).int()
      [[1, 0, 0],                          [[1, 0, 0, 0],
       [1, 1, 0],                           [1, 1, 0, 0],
       [1, 1, 1]]                           [0, 1, 1, 0],
                                            [0, 0, 1, 1]]
    padding_mask(torch.tensor([3, 1]), 4).int().squeeze()
      [[1, 1, 1, 0],
       [1, 0, 0, 0]]
    block_causal_mask(torch.tensor([0, 0, 1, 1])).int()
      [[1, 1, 0, 0],
       [1, 1, 0, 0],
       [1, 1, 1, 1],
       [1, 1, 1, 1]]

Shapes
------
    i = arange(T)[:, None]   (T, 1)   query index down the rows
    j = arange(T)[None, :]   (1, T)   key index along the columns
    any comparison of i and j  ->  (T, T)

Aim for
-------
One or two lines per function, each built from a broadcasted comparison.
"""

from __future__ import annotations

import torch


def causal_mask(T: int, device: torch.device | str | None = None) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def padding_mask(lengths: torch.Tensor, T: int) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def sliding_window_mask(T: int, window: int, device: torch.device | str | None = None) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def block_causal_mask(frame_ids: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def combine(*masks: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
