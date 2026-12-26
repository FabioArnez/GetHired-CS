import math

import numpy as np
import torch

from gymlib.loader import load_for

m = load_for(__file__)


def gen(seed):
    return torch.Generator().manual_seed(seed)


def ref_rankme(z, eps=1e-7):
    s = np.linalg.svd(z.double().numpy(), compute_uv=False)
    p = s / s.sum() + eps
    return float(np.exp(-(p * np.log(p)).sum()))


def orthonormal_rank_k(N, D, k, seed):
    g = gen(seed)
    Q, _ = torch.linalg.qr(torch.randn(D, k, generator=g))  # (D, k) orthonormal columns
    return torch.randn(N, k, generator=g) @ Q.T  # spread equally over k directions


def test_per_dim_std():
    z = torch.randn(100, 5, generator=gen(0)) * torch.tensor([1.0, 2.0, 0.5, 0.0, 3.0])
    got = m.per_dim_std(z)
    assert got.shape == (5,), f"one std per dimension: expected shape (5,), got {tuple(got.shape)}"
    torch.testing.assert_close(got, z.std(dim=0), msg="std over the batch axis (dim 0), unbiased")
    assert float(got[3]) == 0.0


def test_rankme_matches_reference():
    for seed, (N, D) in enumerate([(50, 8), (30, 12), (200, 4)]):
        z = torch.randn(N, D, generator=gen(seed)) @ torch.randn(D, D, generator=gen(seed + 10))
        got = m.rankme(z)
        assert isinstance(got, float), "return a Python float"
        want = ref_rankme(z)
        assert abs(got - want) < 1e-4 * want, f"rankme = {got:.5f}, expected {want:.5f} (p = s / s.sum() + eps)"


def test_rankme_isotropic_rank_k_and_collapsed():
    iso = m.rankme(torch.randn(2000, 16, generator=gen(1)))
    assert 15.0 < iso <= 16.0 + 1e-6, f"isotropic Gaussian in D = 16 should give ~16, got {iso:.2f}"
    rk = m.rankme(orthonormal_rank_k(2000, 16, 4, seed=2))
    assert 3.7 < rk < 4.3, f"rank-4 data with an equal spectrum should give ~4, got {rk:.2f}"
    col = m.rankme(torch.ones(50, 8) + 1e-6 * torch.randn(50, 8, generator=gen(3)))
    assert 0.99 < col < 1.1, f"collapsed embeddings should give ~1, got {col:.3f}"


def test_dimensional_collapse_fools_std_but_not_rankme():
    u = torch.ones(16) / 4.0  # a unit direction with equal weight on every coordinate
    z = 4 * torch.randn(1000, 1, generator=gen(4)) * u  # all samples on one line through the origin
    std = m.per_dim_std(z)
    assert (std > 0.8).all(), "sanity: a single direction still has std ~1 in every coordinate"
    assert m.rankme(z) < 1.5, "RankMe must expose dimensional collapse"


def test_mean_pairwise_cosine_examples():
    got = m.mean_pairwise_cosine(torch.tensor([[1.0, 0.0], [0.0, 1.0], [1.0, 1.0]]))
    assert isinstance(got, float)
    assert abs(got - (2 / math.sqrt(2)) / 3) < 1e-6, f"expected 0.4714 (diagonal excluded), got {got:.4f}"
    assert abs(m.mean_pairwise_cosine(torch.ones(10, 4) * 3.0) - 1.0) < 1e-6, "collapsed -> 1"
    assert abs(m.mean_pairwise_cosine(torch.randn(500, 64, generator=gen(5)))) < 0.02, "random high-D vectors -> ~0"


def test_mean_pairwise_cosine_matches_loop():
    z = torch.randn(7, 3, generator=gen(6))
    vals = [float(torch.nn.functional.cosine_similarity(z[i], z[j], dim=0))
            for i in range(7) for j in range(7) if i != j]
    assert abs(m.mean_pairwise_cosine(z) - sum(vals) / len(vals)) < 1e-6
