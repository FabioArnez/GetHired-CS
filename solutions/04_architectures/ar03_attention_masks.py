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

# >>> HIDE
HINTS = [
    "Hint 1: write the rule for entry (i, j) first, then vectorise it: i = torch.arange(T)[:, None] "
    "and j = torch.arange(T)[None, :] broadcast to a (T, T) grid, e.g. causal is j <= i.",
    "Hint 2: padding: torch.arange(T)[None, :] < lengths[:, None] is (B, T); add the two singleton "
    "dims with [:, None, None, :]. Sliding window: (i - j >= 0) & (i - j < window).",
    "Hint 3: block-causal: compare the frame of every key with the frame of every query, "
    "frame_ids[..., None, :] <= frame_ids[..., :, None]. combine: functools.reduce(torch.logical_and, masks) "
    "(the & operator broadcasts too).",
]
# <<< HIDE


def causal_mask(T: int, device: torch.device | str | None = None) -> torch.Tensor:
    # >>> SOLUTION
    i = torch.arange(T, device=device)[:, None]  # (T, 1) query positions
    j = torch.arange(T, device=device)[None, :]  # (1, T) key positions
    return j <= i  # (T, T); same as torch.ones(T, T, dtype=torch.bool).tril()
    # <<< SOLUTION


def padding_mask(lengths: torch.Tensor, T: int) -> torch.Tensor:
    # >>> SOLUTION
    j = torch.arange(T, device=lengths.device)  # (T,) key positions
    keep = j[None, :] < lengths[:, None]  # (B, T): real tokens are True
    return keep[:, None, None, :]  # (B, 1, 1, T): broadcasts over heads and queries
    # <<< SOLUTION


def sliding_window_mask(T: int, window: int, device: torch.device | str | None = None) -> torch.Tensor:
    # >>> SOLUTION
    if window < 1:
        raise ValueError(f"window must be >= 1, got {window}")
    i = torch.arange(T, device=device)[:, None]
    j = torch.arange(T, device=device)[None, :]
    dist = i - j  # how far back key j is from query i
    return (dist >= 0) & (dist < window)  # causal AND within the window (itself counts as 1)
    # <<< SOLUTION


def block_causal_mask(frame_ids: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    query_frame = frame_ids[..., :, None]  # (..., T, 1)
    key_frame = frame_ids[..., None, :]  # (..., 1, T)
    return key_frame <= query_frame  # (..., T, T): same or earlier frame
    # <<< SOLUTION


def combine(*masks: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    if not masks:
        raise ValueError("combine() needs at least one mask")
    out = masks[0]
    for mk in masks[1:]:
        out = out & mk  # bool AND broadcasts like any elementwise op
    return out
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Everything is O(T^2) memory, like the attention weights themselves. In production kernels
#   (FlashAttention, FlexAttention) these masks are never materialised: the kernel evaluates
#   the rule for (i, j) on the fly and skips whole tiles that are fully blocked. That is why
#   sliding-window and block-causal attention are actually cheaper, not just masked.
# * Padding: only KEYS are masked. Padded QUERY rows still produce (garbage) outputs; you
#   ignore them in the loss (ignore_index) or pooling. Masking queries too would create fully
#   blocked rows (nan with a naive softmax, see ar01). Left padding (common for batched
#   generation) needs the same care: combined with a causal mask, the first real token's row
#   is fine, but the pad rows before it are fully blocked.
# * Sliding window (Mistral 7B uses W = 4096): each layer sees W tokens back, but information
#   hops one window per layer, so after L layers the receptive field is about L * W tokens.
#   The KV cache becomes a rolling buffer of W entries (position p is stored at slot p mod W),
#   so memory stops growing with sequence length. Off-by-one check: window=1 lets a token see
#   only itself; window=T is plain causal.
# * Block-causal (frame-level causality): tokens of one frame see each other bidirectionally
#   and see all earlier frames. Action-conditioned video world models such as V-JEPA 2-AC use
#   this so that the prediction for frame t (patches plus action/proprioception tokens) can
#   use frames <= t only, and one forward pass trains every step of the rollout at once
#   (teacher forcing). frame_ids need not be sorted: the rule is purely about frame indices.
#   With frame_ids = arange(T) it reduces to the causal mask; with all-equal ids it is
#   full bidirectional attention.
# * Conventions again: this file and SDPA use True = attend; nn.MultiheadAttention's
#   attn_mask and key_padding_mask use True = BLOCKED. Converting is `~mask`.
# * Follow-ups: "Prefix-LM mask?" (combine: j < prefix_len OR causal: use `|`, not `&`).
#   "Document masking for packed sequences?" (block-diagonal: doc_id[j] == doc_id[i],
#   AND causal). "Chunked local attention?" (same chunk AND causal: i // C == j // C and
#   j <= i). "Cost with a window?" (O(T * W) instead of O(T^2) with a kernel that skips blocked tiles).
# * Related: ar01 (using masks), ar09 (KV cache, bottom-right causal alignment).
# <<< HIDE
