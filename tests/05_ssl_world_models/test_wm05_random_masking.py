import torch

from gymlib.loader import load_for

m = load_for(__file__)


def indexed_tokens(B, N, D=3):
    """x[b, n, :] = 1000 * b + n, so the value of a token tells where it came from."""
    base = (1000 * torch.arange(B)[:, None] + torch.arange(N)[None, :]).float()
    return base[:, :, None].expand(B, N, D).clone()


def test_docstring_example():
    x = torch.arange(6.0).view(1, 6, 1)
    ids_shuffle = torch.tensor([[4, 1, 5, 0, 2, 3]])
    ids_restore = torch.argsort(ids_shuffle, dim=1)
    assert ids_restore.tolist() == [[3, 1, 4, 5, 0, 2]]
    x_sh = torch.cat([x[:, [4, 1, 5]], torch.zeros(1, 3, 1)], dim=1)
    out = m.unshuffle(x_sh, ids_restore)
    assert out.flatten().tolist() == [0.0, 1.0, 0.0, 0.0, 4.0, 5.0]


def test_shapes_and_counts():
    B, N, D = 4, 16, 5
    x = torch.randn(B, N, D)
    for keep, n_keep in [(0.25, 4), (0.5, 8), (0.3, 4), (1.0, 16)]:
        x_kept, mask, ids_restore = m.random_masking(x, keep, generator=torch.Generator().manual_seed(0))
        assert x_kept.shape == (B, n_keep, D), f"keep_ratio={keep}: n_keep = int(N * keep) = {n_keep}"
        assert mask.shape == (B, N) and ids_restore.shape == (B, N)
        assert mask.is_floating_point(), "mask must be a float tensor (1.0 = removed)"
        assert set(mask.unique().tolist()) <= {0.0, 1.0}
        assert mask.sum(dim=1).tolist() == [float(N - n_keep)] * B, "each sample removes N - n_keep tokens"


def test_kept_tokens_match_mask_and_permutation():
    B, N = 6, 10
    x = indexed_tokens(B, N)
    x_kept, mask, ids_restore = m.random_masking(x, 0.4, generator=torch.Generator().manual_seed(1))
    ids_shuffle = torch.argsort(ids_restore, dim=1)
    for b in range(B):
        assert sorted(ids_restore[b].tolist()) == list(range(N)), "ids_restore must be a permutation"
        kept = (x_kept[b, :, 0] - 1000 * b).long().tolist()
        assert all(0 <= k < N for k in kept), "sample b's kept tokens must come from sample b"
        assert kept == ids_shuffle[b, :4].tolist(), (
            "x_kept must hold the tokens at ids_shuffle[:n_keep], in that order "
            "(ids_shuffle = argsort(ids_restore))"
        )
        removed = mask[b].nonzero().flatten().tolist()
        assert sorted(set(range(N)) - set(kept)) == removed, "mask must be 1.0 exactly at the removed tokens"


def test_round_trip_restores_original_order():
    B, N, D = 5, 12, 4
    x = torch.randn(B, N, D)
    x_kept, mask, ids_restore = m.random_masking(x, 0.25, generator=torch.Generator().manual_seed(2))
    ids_shuffle = torch.argsort(ids_restore, dim=1)
    x_shuffled = torch.gather(x, 1, ids_shuffle[..., None].expand(-1, -1, D))
    torch.testing.assert_close(x_shuffled[:, :3], x_kept)
    assert torch.equal(m.unshuffle(x_shuffled, ids_restore), x), "unshuffle(shuffle(x)) must give x back exactly"
    # MAE-style decoder input: kept tokens + learned mask tokens, then unshuffle.
    mask_token = torch.full((1, 1, D), -7.0)
    full = torch.cat([x_kept, mask_token.expand(B, N - 3, D)], dim=1)
    restored = m.unshuffle(full, ids_restore)
    keep = mask == 0
    assert torch.equal(restored[keep], x[keep]), "kept tokens must land back at their original positions"
    assert (restored[~keep] == -7.0).all(), "mask tokens must land exactly at the removed positions"


def test_different_masks_per_sample_and_determinism():
    x = torch.randn(8, 16, 2)
    _, mask1, _ = m.random_masking(x, 0.5, generator=torch.Generator().manual_seed(3))
    _, mask2, _ = m.random_masking(x, 0.5, generator=torch.Generator().manual_seed(3))
    assert torch.equal(mask1, mask2), "the same generator seed must give the same mask"
    assert len({tuple(r.tolist()) for r in mask1}) > 1, "each sample needs its own random mask"
    _, mask3, _ = m.random_masking(x, 0.5, generator=torch.Generator().manual_seed(4))
    assert not torch.equal(mask1, mask3)


def test_every_position_equally_likely():
    x = torch.zeros(4000, 8, 1)
    _, mask, _ = m.random_masking(x, 0.5, generator=torch.Generator().manual_seed(5))
    freq = 1 - mask.mean(dim=0)
    assert ((freq > 0.45) & (freq < 0.55)).all(), f"each position should be kept ~50% of the time, got {freq.tolist()}"


def test_gradients_flow_through_kept_tokens():
    x = torch.randn(2, 6, 3, requires_grad=True)
    x_kept, mask, _ = m.random_masking(x, 0.5, generator=torch.Generator().manual_seed(6))
    x_kept.sum().backward()
    torch.testing.assert_close(x.grad[..., 0], 1 - mask, msg="only kept tokens should receive gradient")
