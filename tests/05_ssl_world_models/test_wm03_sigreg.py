import torch

from gymlib.loader import load_for

m = load_for(__file__)


def gen(seed):
    return torch.Generator().manual_seed(seed)


def loop_reference(proj, num_proj, seed, t_max=3.0, n_points=17):
    """Independent version: loops over time steps and directions, complex ECF, and a plain
    trapezoid rule on the SYMMETRIC grid [-t_max, t_max] (which equals the one-sided weights)."""
    if proj.dim() == 2:
        proj = proj[None]
    T, B, D = proj.shape
    A = torch.randn(D, num_proj, generator=gen(seed), dtype=proj.dtype).double()
    A = A / A.norm(dim=0, keepdim=True)
    t = torch.linspace(-t_max, t_max, 2 * n_points - 1, dtype=torch.float64)
    phi = torch.exp(-t**2 / 2)
    total = 0.0
    for ti in range(T):
        for j in range(num_proj):
            x = proj[ti].double() @ A[:, j]  # (B,)
            ecf = torch.exp(1j * t[:, None] * x[None, :]).mean(dim=1)  # (2K - 1,)
            integrand = (ecf - phi).abs() ** 2 * phi
            total += B * torch.trapezoid(integrand, t).item()
    return total / (T * num_proj)


def test_matches_independent_loop_reference():
    x = torch.randn(2, 40, 5, generator=gen(0))
    x[1] = x[1] * 0.3 + 1.0  # second time step is off-target
    got = m.sigreg(x, num_proj=8, generator=gen(7))
    assert got.shape == (), f"return a 0-dim tensor, got shape {tuple(got.shape)}"
    want = loop_reference(x, 8, seed=7)
    assert abs(float(got) - want) < 1e-3 * max(1.0, want), (
        f"got {float(got):.5f}, expected {want:.5f}. Check: A = torch.randn(D, num_proj, generator=...) drawn "
        "first, unit COLUMNS, mean over the batch axis, weights 2dt / dt at the ends times phi, x B, mean over "
        "time and directions."
    )


def test_other_grid_arguments():
    x = torch.randn(1, 30, 4, generator=gen(1)) * 1.5
    got = m.sigreg(x, num_proj=6, generator=gen(3), t_max=4.0, n_points=9)
    want = loop_reference(x, 6, seed=3, t_max=4.0, n_points=9)
    assert abs(float(got) - want) < 1e-3 * max(1.0, want), "use the t_max and n_points arguments"


def test_2d_input_is_one_time_step():
    x = torch.randn(64, 8, generator=gen(2))
    a = m.sigreg(x, num_proj=32, generator=gen(5))
    b = m.sigreg(x[None], num_proj=32, generator=gen(5))
    torch.testing.assert_close(a, b, msg="(B, D) input must behave like (1, B, D)")


def test_small_for_standard_gaussian():
    x = torch.randn(1, 512, 16, generator=gen(3))
    val = float(m.sigreg(x, num_proj=256, generator=gen(0)))
    assert val < 3.0, f"N(0, I) embeddings are the target: expected about 1, got {val:.2f}"


def test_large_for_collapsed_low_rank_or_scaled():
    B, D = 512, 16
    g = gen(4)
    cases = {
        "complete collapse": torch.ones(1, B, D),
        "rank 1": (torch.randn(B, 1, generator=g) @ torch.randn(1, D, generator=g))[None] / 4,
        "3 x N(0, I)": 3 * torch.randn(1, B, D, generator=g),
        "0.5 x N(0, I)": 0.5 * torch.randn(1, B, D, generator=g),
    }
    for name, x in cases.items():
        val = float(m.sigreg(x, num_proj=256, generator=gen(0)))
        assert val > 50.0, f"{name}: expected a large statistic (>> 1), got {val:.2f}"


def test_each_time_step_is_its_own_batch():
    good = torch.randn(1, 256, 8, generator=gen(5))
    bad = torch.ones(1, 256, 8)
    both = torch.cat([good, bad], dim=0)  # (T=2, B, D)
    val_good = float(m.sigreg(good, num_proj=64, generator=gen(1)))
    val_bad = float(m.sigreg(bad, num_proj=64, generator=gen(1)))
    val_both = float(m.sigreg(both, num_proj=64, generator=gen(1)))
    assert abs(val_both - 0.5 * (val_good + val_bad)) < 1e-3 * val_bad, (
        "for (T, B, D) input the statistic is computed per time step (mean over dim -3 = the batch) "
        "and then averaged over time"
    )


def test_permutation_invariant_over_batch():
    x = torch.randn(3, 50, 6, generator=gen(6))
    perm = torch.randperm(50, generator=gen(0))
    a = m.sigreg(x, num_proj=16, generator=gen(9))
    b = m.sigreg(x[:, perm], num_proj=16, generator=gen(9))
    torch.testing.assert_close(a, b, msg="shuffling the samples must not change the statistic")


def test_new_directions_on_every_call():
    x = torch.randn(1, 64, 8, generator=gen(7)) * 1.3
    g = gen(0)
    a, b = m.sigreg(x, num_proj=8, generator=g), m.sigreg(x, num_proj=8, generator=g)
    assert float(a) != float(b), "directions must be resampled on every call (do not cache A)"


def test_differentiable_and_optimisable_from_collapse():
    torch.manual_seed(0)
    z = (torch.ones(128, 8) + 1e-2 * torch.randn(128, 8, generator=gen(8))).requires_grad_()
    opt = torch.optim.Adam([z], lr=0.1)
    g = gen(10)
    start = float(m.sigreg(z.detach(), num_proj=64, generator=gen(123)))
    for step in range(60):
        loss = m.sigreg(z, num_proj=64, generator=g)
        opt.zero_grad()
        loss.backward()
        assert z.grad is not None and torch.isfinite(z.grad).all(), "SIGReg must be differentiable"
        opt.step()
    end = float(m.sigreg(z.detach(), num_proj=64, generator=gen(123)))
    assert end < 0.2 * start, f"minimising SIGReg from a collapsed start should spread the samples: {start:.1f} -> {end:.1f}"
