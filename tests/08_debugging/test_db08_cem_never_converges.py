import torch

from gymlib.loader import load_for

m = load_for(__file__)


class Recorder:
    """Wraps a cost function and records every (samples, costs) pair it sees."""

    def __init__(self, cost_fn):
        self.cost_fn, self.calls = cost_fn, []

    def __call__(self, samples):
        costs = self.cost_fn(samples)
        self.calls.append((samples.detach().clone(), costs.detach().clone()))
        return costs


def gen(seed):
    return torch.Generator().manual_seed(seed)


def test_output_shapes():
    cost_fn, _ = m.waypoint_problem(horizon=4, action_dim=3)
    mean, std = m.cem_plan(cost_fn, 4, 3, n_iters=2, generator=gen(0))
    assert mean.shape == (4, 3) and std.shape == (4, 3), f"got {tuple(mean.shape)} and {tuple(std.shape)}"


def test_one_iteration_refits_to_the_lowest_cost_samples():
    cost_fn, _ = m.waypoint_problem(horizon=4, action_dim=2, seed=1)
    rec = Recorder(cost_fn)
    min_std = 0.8  # high enough that the floor is active for some entries
    mean, std = m.cem_plan(rec, 4, 2, n_samples=64, n_elites=8, n_iters=1, min_std=min_std, generator=gen(2))
    assert len(rec.calls) == 1, f"cost_fn called {len(rec.calls)} times for n_iters=1"
    samples, costs = rec.calls[0]
    assert samples.shape == (64, 4, 2), f"cost_fn received {tuple(samples.shape)}, expected (S, H, A) = (64, 4, 2)"
    elites = samples[costs.argsort()[:8]]
    torch.testing.assert_close(mean, elites.mean(dim=0), msg="mean must be the mean of the 8 LOWEST-cost samples")
    want_std = torch.maximum(elites.std(dim=0), torch.tensor(min_std))
    torch.testing.assert_close(std, want_std, msg="std must be the elite std, floored at min_std")


def test_sampled_noise_is_independent_across_time_steps():
    cost_fn, _ = m.waypoint_problem(horizon=5, action_dim=2)
    rec = Recorder(cost_fn)
    m.cem_plan(rec, 5, 2, n_samples=400, n_iters=1, init_std=1.0, generator=gen(3))
    samples = rec.calls[0][0]  # first iteration: mean 0, std 1
    assert samples.shape == (400, 5, 2)
    per_entry_std = samples.std(dim=0)
    assert ((per_entry_std > 0.85) & (per_entry_std < 1.15)).all(), f"per-entry std {per_entry_std}"
    corr = torch.corrcoef(torch.stack([samples[:, 0, 0], samples[:, 1, 0], samples[:, 4, 0]]))
    off_diag = corr[~torch.eye(3, dtype=torch.bool)].abs().max().item()
    assert off_diag < 0.25, f"noise at different time steps is correlated (max |corr| = {off_diag:.2f})"


def test_std_never_drops_below_min_std():
    cost_fn, _ = m.waypoint_problem(seed=2)
    _, std = m.cem_plan(cost_fn, 5, 2, min_std=0.1, generator=gen(4))
    assert (std >= 0.1 - 1e-6).all(), f"final std {std.min().item():.2e} is below min_std = 0.1"


def test_finds_the_optimum_of_the_waypoint_problem():
    for seed in range(3):
        cost_fn, a_star = m.waypoint_problem(horizon=5, action_dim=2, seed=seed)
        mean, _ = m.cem_plan(cost_fn, 5, 2, generator=gen(10 + seed))
        err = (mean - a_star).abs().max().item()
        zero_cost = cost_fn(torch.zeros(5, 2)).item()
        plan_cost = cost_fn(mean).item()
        assert err < 0.15 and plan_cost < 0.01 * zero_cost, (
            f"seed {seed}: max |plan - optimum| = {err:.3f}, plan cost {plan_cost:.3g} "
            f"(all-zero plan costs {zero_cost:.3g})"
        )


def test_best_cost_improves_over_iterations():
    cost_fn, _ = m.waypoint_problem(seed=4)
    rec = Recorder(cost_fn)
    m.cem_plan(rec, 5, 2, n_iters=15, generator=gen(5))
    best = [c.min().item() for _, c in rec.calls]
    assert best[-1] < 0.05 * best[0], f"best cost per iteration: {[round(b, 3) for b in best]}"


def test_reproducible_with_a_seeded_generator():
    cost_fn, _ = m.waypoint_problem(seed=5)
    a = m.cem_plan(cost_fn, 5, 2, n_iters=5, generator=gen(6))
    b = m.cem_plan(cost_fn, 5, 2, n_iters=5, generator=gen(6))
    torch.testing.assert_close(a[0], b[0])
    torch.testing.assert_close(a[1], b[1])
