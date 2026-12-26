import numpy as np
import torch

from gymlib.loader import load_for

m = load_for(__file__)


def achievable_sizes(scale_range, aspect_range, grid):
    """Every (h, w) the size rule can produce for scale/aspect inside the ranges (dense grid)."""
    H, W = grid
    s, r = np.meshgrid(np.linspace(*scale_range, 601), np.linspace(*aspect_range, 601))
    n = np.floor(H * W * s)
    h = np.clip(np.round(np.sqrt(n * r)), 1, H).astype(int)
    w = np.clip(np.round(np.sqrt(n / r)), 1, W).astype(int)
    return set(zip(h.ravel().tolist(), w.ravel().tolist()))


def rect_indices(top, left, h, w, W):
    return [r * W + c for r in range(top, top + h) for c in range(left, left + w)]


def as_rectangle(idx, W):
    """(top, left, h, w) if the flat indices form a full rectangle, else None."""
    rows, cols = [i // W for i in idx], [i % W for i in idx]
    top, left = min(rows), min(cols)
    h, w = max(rows) - top + 1, max(cols) - left + 1
    return (top, left, h, w) if sorted(idx) == rect_indices(top, left, h, w, W) else None


def test_block_size_examples():
    assert m.block_size(0.2, 1.0, (14, 14)) == (6, 6)
    assert m.block_size(0.2, 1.5, (14, 14)) == (8, 5), "h = round(sqrt(n * aspect)), w = round(sqrt(n / aspect))"
    assert m.block_size(1.0, 3.0, (14, 14)) == (14, 8), "clamp h to the grid height"
    assert m.block_size(0.5, 0.5, (8, 12)) == (5, 10), "grid = (H, W): n = int(8 * 12 * 0.5) = 48"
    assert m.block_size(0.001, 1.0, (14, 14)) == (1, 1), "a block has at least one patch per side"
    h, w = m.block_size(0.2, 1.0, (14, 14))
    assert type(h) is int and type(w) is int, "return Python ints"


def test_docstring_rectangle_indexing():
    ctx, tgt = m.multiblock_masks(2, grid=(4, 5), n_pred=1, pred_scale=(0.3, 0.3), pred_aspect=(0.66, 0.66),
                                  ctx_scale=(1.0, 1.0), generator=torch.Generator().manual_seed(0))
    # block_size(0.3, 0.66, (4, 5)): n = 6 -> h = round(1.99) = 2, w = round(3.02) = 3
    assert tgt.shape == (2, 1, 6)
    for b in range(2):
        rect = as_rectangle(tgt[b, 0].tolist(), 5)
        assert rect is not None and rect[2:] == (2, 3), f"sample {b}: expected a 2 x 3 rectangle, got {tgt[b, 0].tolist()}"


def check_batch(ctx, tgt, B, grid, n_pred, pred_scale, pred_aspect, ctx_scale):
    H, W = grid
    assert ctx.dtype == torch.long and tgt.dtype == torch.long, "return int64 index tensors"
    assert ctx.dim() == 2 and ctx.shape[0] == B and ctx.shape[1] > 0
    assert tgt.dim() == 3 and tgt.shape[:2] == (B, n_pred)
    assert int(ctx.min()) >= 0 and int(ctx.max()) < H * W and int(tgt.min()) >= 0 and int(tgt.max()) < H * W

    sizes = achievable_sizes(pred_scale, pred_aspect, grid)
    tsize = None
    for b in range(B):
        for k in range(n_pred):
            idx = tgt[b, k].tolist()
            assert idx == sorted(set(idx)), f"sample {b}, block {k}: indices must be unique and ascending"
            rect = as_rectangle(idx, W)
            assert rect is not None, f"sample {b}, block {k}: {idx} is not a full rectangle (flat index = r * W + c)"
            assert rect[2:] in sizes, f"block size {rect[2:]} is outside pred_scale={pred_scale}, pred_aspect={pred_aspect}"
            tsize = tsize or rect[2:]
            assert rect[2:] == tsize, "all target blocks of one call share the same size"

    ctx_sides = achievable_sizes(ctx_scale, (1.0, 1.0), grid)
    Nc = ctx.shape[1]
    untruncated = False
    for b in range(B):
        c = ctx[b].tolist()
        assert c == sorted(set(c)), f"sample {b}: context indices must be unique and ascending"
        covered = set(tgt[b].flatten().tolist())
        assert not set(c) & covered, f"sample {b}: context and targets overlap at {sorted(set(c) & covered)}"
        matches = []
        for h, w in ctx_sides:
            for top in range(H - h + 1):
                for left in range(W - w + 1):
                    full = [i for i in rect_indices(top, left, h, w, W) if i not in covered]
                    if full[:Nc] == c:
                        matches.append(len(full))
        assert matches, (
            f"sample {b}: context is not (a context block of size in ctx_scale) minus the targets, "
            "truncated to its first Nc indices"
        )
        untruncated |= Nc in matches
    assert untruncated, "Nc must be the SMALLEST context size in the batch (some sample keeps its whole context)"


def test_default_collator_properties():
    B = 6
    ctx, tgt = m.multiblock_masks(B, generator=torch.Generator().manual_seed(1))
    check_batch(ctx, tgt, B, (14, 14), 4, (0.15, 0.2), (0.75, 1.5), (0.85, 1.0))


def test_rectangular_grid_and_other_ranges():
    B, grid = 5, (8, 12)
    kw = dict(n_pred=2, pred_scale=(0.1, 0.25), pred_aspect=(0.5, 2.0), ctx_scale=(0.6, 0.8))
    ctx, tgt = m.multiblock_masks(B, grid=grid, generator=torch.Generator().manual_seed(2), **kw)
    check_batch(ctx, tgt, B, grid, kw["n_pred"], kw["pred_scale"], kw["pred_aspect"], kw["ctx_scale"])


def test_deterministic_with_generator_and_random_across_samples():
    a = m.multiblock_masks(8, generator=torch.Generator().manual_seed(3))
    b = m.multiblock_masks(8, generator=torch.Generator().manual_seed(3))
    assert torch.equal(a[0], b[0]) and torch.equal(a[1], b[1]), "same generator seed -> same masks"
    c = m.multiblock_masks(8, generator=torch.Generator().manual_seed(4))
    assert not (a[1].shape == c[1].shape and torch.equal(a[1], c[1])), "different seeds should give different masks"
    firsts = {tuple(a[1][i, 0].tolist()) for i in range(8)}
    assert len(firsts) > 1, "target positions must be sampled independently for every sample"
