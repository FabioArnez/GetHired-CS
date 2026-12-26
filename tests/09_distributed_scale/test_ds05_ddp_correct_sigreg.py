import math

import pytest
import torch

from gymlib.distributed import run_distributed
from gymlib.loader import load_for

m = load_for(__file__)

WORLD = 2
T, D, M = 2, 6, 32
LOCAL_B = [3, 5]  # uneven on purpose: N = 8
STEP = 7


def _recipe_A(dim, num_proj, step):
    A = torch.randn(dim, num_proj, generator=torch.Generator().manual_seed(step))
    return A / A.norm(dim=0, keepdim=True)


def _ref_sigreg(proj, A):
    """Independent reference: |ECF(t) - phi(t)|^2 with complex exponentials, trapezoid rule on [0, 3]."""
    K = 17
    t = torch.linspace(0, 3, K)
    dt = 3 / (K - 1)
    w = torch.tensor([dt] + [2 * dt] * (K - 2) + [dt]) * torch.exp(-t.square() / 2)
    phi = torch.exp(-t.square() / 2)
    s = proj @ A  # (T, N, M)
    ecf = torch.exp(1j * s.unsqueeze(-1) * t).mean(dim=1)  # (T, M, K), complex
    diff = ecf - phi
    err = diff.real.square() + diff.imag.square()
    return ((err * w).sum(-1) * proj.shape[1]).mean()


def _data():
    g = torch.Generator().manual_seed(0)
    full = torch.rand(T, sum(LOCAL_B), D, generator=g) * 3 - 1  # non-Gaussian on purpose
    return list(full.split(LOCAL_B, dim=1))


def _per_rank(rank, world_size, shards):
    torch.manual_seed(1000 + rank)  # global RNG differs per rank, as with per-rank augmentation seeds
    rng_before = torch.get_rng_state()
    A = m.sigreg_projections(D, M, STEP)
    out = {"A": A, "rng_untouched": torch.equal(rng_before, torch.get_rng_state())}

    x = torch.full((3,), float(rank + 1), requires_grad=True)
    y = m.all_reduce_sum(x)
    out["x_unchanged"] = torch.equal(x.detach(), torch.full((3,), float(rank + 1)))
    (y * torch.tensor([1.0, 2.0, 3.0]) * (rank + 1)).sum().backward()  # L_r = (r + 1) * <[1, 2, 3], y>
    out["sum"], out["sum_grad"] = y.detach(), x.grad

    proj = shards[rank].clone().requires_grad_(True)
    S = m.sigreg_ddp(proj, A)
    S.backward()
    out["S"], out["grad"] = S.item(), proj.grad
    return out


@pytest.fixture(scope="module")
def outs():
    return run_distributed(__file__, "_per_rank", world_size=WORLD, args=(_data(),))


def _reference():
    full = torch.cat(_data(), dim=1).requires_grad_(True)
    A = _recipe_A(D, M, STEP)
    S = _ref_sigreg(full, A)
    S.backward()
    return S.item(), full.grad


def test_sigreg_projections():
    before = torch.get_rng_state()
    A = m.sigreg_projections(D, M, STEP)
    assert torch.equal(before, torch.get_rng_state()), "sigreg_projections must not use or reseed the global RNG"
    assert A.shape == (D, M), f"expected shape {(D, M)}, got {tuple(A.shape)}"
    torch.testing.assert_close(A.norm(dim=0), torch.ones(M), msg="columns must have unit L2 norm")
    torch.testing.assert_close(A, _recipe_A(D, M, STEP), msg="follow the recipe: randn with Generator seeded by step")
    torch.testing.assert_close(m.sigreg_projections(D, M, STEP), A, msg="same step must give the same A")
    assert not torch.allclose(m.sigreg_projections(D, M, STEP + 1), A), "a new step must give fresh directions"


def test_projections_identical_across_ranks(outs):
    for rank, out in enumerate(outs):
        assert out["rng_untouched"], f"rank {rank}: sigreg_projections changed the global RNG state"
        torch.testing.assert_close(out["A"], outs[0]["A"], msg=f"rank {rank} uses different projections than rank 0")


def test_all_reduce_sum(outs):
    for rank, out in enumerate(outs):
        assert out["x_unchanged"], "all_reduce_sum must not modify its input in place"
        torch.testing.assert_close(out["sum"], torch.full((3,), 3.0), msg="forward: sum over ranks of x")
        # d(sum_k L_k)/dx_r = sum_k (k + 1) * [1, 2, 3] = 3 * [1, 2, 3]
        torch.testing.assert_close(
            out["sum_grad"], torch.tensor([3.0, 6.0, 9.0]),
            msg=f"rank {rank}: backward must SUM the incoming gradients over ranks; got {out['sum_grad'].tolist()}",
        )


def test_statistic_equals_full_batch_statistic(outs):
    S_ref, _ = _reference()
    for rank, out in enumerate(outs):
        hint = ""
        if math.isclose(out["S"], S_ref * LOCAL_B[rank] / sum(LOCAL_B), rel_tol=1e-4):
            hint = " -- it looks scaled by the LOCAL batch size: N must be the global batch"
        assert out["S"] == pytest.approx(S_ref, rel=1e-5), (
            f"rank {rank}: sigreg_ddp = {out['S']:.6f}, full-batch statistic = {S_ref:.6f}{hint}"
        )


def test_gradients_match_full_batch(outs):
    _, g_ref = _reference()
    got = torch.cat([out["grad"] for out in outs], dim=1)
    # Convention: rank r receives d(sum_k S)/d proj_r = WORLD * dS/d proj_r; DDP's averaging then gives dS/dtheta.
    hint = ""
    if torch.allclose(got, g_ref, rtol=1e-4, atol=1e-6):
        hint = " -- it equals dS/dproj without the factor WORLD: the backward of the all-reduce must sum over ranks"
    torch.testing.assert_close(
        got, WORLD * g_ref, rtol=1e-4, atol=1e-6, msg=f"per-rank gradients != WORLD * full-batch gradient{hint}"
    )


def test_naive_average_of_rank_statistics_is_wrong(outs):
    S_ref, _ = _reference()
    A = _recipe_A(D, M, STEP)
    naive = sum(_ref_sigreg(shard, A).item() for shard in _data()) / WORLD
    assert abs(naive - S_ref) > 0.05 * abs(S_ref)  # sanity: the trap is real on this data
    for rank, out in enumerate(outs):
        assert abs(out["S"] - naive) > 0.05 * abs(S_ref), (
            f"rank {rank}: your statistic {out['S']:.5f} equals the average of per-rank statistics {naive:.5f}; "
            "reduce the cos/sin SUMS and the counts, then apply the nonlinearity once"
        )
