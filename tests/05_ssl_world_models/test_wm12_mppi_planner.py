import torch

from gymlib.loader import load_for

m = load_for(__file__)


def point_mass(z, a):
    return z + a


def gen(seed):
    return torch.Generator().manual_seed(seed)


def test_weights_examples_and_reference():
    w = m.mppi_weights(torch.tensor([[0.0, 1.0, 2.0]]), 1.0)
    torch.testing.assert_close(w, torch.tensor([[0.66524096, 0.24472847, 0.09003057]]))
    costs = torch.randn(4, 9, generator=gen(0)) * 3
    for T in (0.1, 1.0, 5.0):
        w = m.mppi_weights(costs, T)
        assert w.shape == (4, 9)
        torch.testing.assert_close(w.sum(dim=1), torch.ones(4), msg="weights must sum to 1 over the samples of each row")
        torch.testing.assert_close(w, torch.softmax(-costs.double() / T, dim=1).float(), msg="w = softmax(-cost / T) per row")
    torch.testing.assert_close(m.mppi_weights(costs + 100.0, 1.0), m.mppi_weights(costs, 1.0),
                               msg="adding a constant to every cost must not change the weights")


def test_weights_are_numerically_stable():
    w = m.mppi_weights(torch.tensor([[1000.0, 1001.0], [5e4, 4e4]]), 0.01)
    assert torch.isfinite(w).all(), f"got {w}: subtract the row minimum before exponentiating"
    torch.testing.assert_close(w, torch.tensor([[1.0, 0.0], [0.0, 1.0]]))


def test_temperature_limits():
    costs = torch.tensor([[3.0, 1.0, 2.0, 5.0]])
    cold = m.mppi_weights(costs, 1e-4)
    hot = m.mppi_weights(costs, 1e6)
    torch.testing.assert_close(cold, torch.tensor([[0.0, 1.0, 0.0, 0.0]]), msg="T -> 0 puts all weight on the best sample")
    torch.testing.assert_close(hot, torch.full((1, 4), 0.25), msg="T -> infinity gives uniform weights")


def test_shift_plan():
    plan = torch.tensor([[[1.0], [2.0], [3.0]], [[4.0], [5.0], [6.0]]])
    got = m.shift_plan(plan)
    assert torch.equal(got, torch.tensor([[[2.0], [3.0], [0.0]], [[5.0], [6.0], [0.0]]])), f"got {got.tolist()}"
    assert torch.equal(plan[0, 0], torch.tensor([1.0])), "do not modify the input plan in place"


def spy_on_costs(monkeypatch):
    calls = []
    real = m.rollout_cost

    def spy(dynamics, z0, z_goal, candidates):
        costs = real(dynamics, z0, z_goal, candidates)
        calls.append((candidates.clone(), costs.clone()))
        return costs

    monkeypatch.setattr(m, "rollout_cost", spy)
    return calls


def test_mppi_mechanics(monkeypatch):
    calls = spy_on_costs(monkeypatch)
    B, H, A = 2, 3, 2
    z0, goal = torch.zeros(B, A), torch.tensor([[1.0, 2.0], [-1.0, 0.5]])
    init = torch.full((B, H, A), 0.1)
    plan = m.mppi_plan(point_mass, z0, goal, H, A, n_samples=25, n_iters=3, temperature=0.7, init_mean=init,
                       action_low=-1.0, action_high=1.0, generator=gen(1))
    assert len(calls) == 3, f"one rollout_cost call per iteration expected, got {len(calls)}"
    mean = init
    for it, (cand, costs) in enumerate(calls):
        assert cand.shape == (B, 25, H, A)
        assert cand.min() >= -1.0 and cand.max() <= 1.0, "clamp the candidates to the action bounds"
        torch.testing.assert_close(cand[:, 0], mean, msg=f"iteration {it}: candidate 0 must be the current mean "
                                                          "(the warm start init_mean at iteration 0)")
        w = torch.softmax(-(costs - costs.min(1, keepdim=True).values) / 0.7, dim=1)
        mean = (w[:, :, None, None] * cand).sum(dim=1)
    torch.testing.assert_close(plan, mean, msg="new mean = sum_s w_s * candidate_s")


def test_low_temperature_follows_the_best_sample(monkeypatch):
    calls = spy_on_costs(monkeypatch)
    z0, goal = torch.zeros(1, 2), torch.tensor([[2.0, -1.0]])
    dists = {}
    for T in (1e-3, 10.0):
        plan = m.mppi_plan(point_mass, z0, goal, 4, 2, n_samples=50, n_iters=1, temperature=T, generator=gen(2))
        cand, costs = calls[-1]
        best = cand[0, costs[0].argmin()]
        dists[T] = float((plan[0] - best).norm())
    assert dists[1e-3] < 1e-4, "with a tiny temperature the plan is (almost exactly) the best sample"
    assert dists[1e-3] < dists[10.0], "a lower temperature must bring the plan closer to the best sample"


def test_reaches_reachable_goals():
    z0 = torch.tensor([[0.5, 0.5], [0.0, 0.0]])
    goal = torch.tensor([[1.5, -2.0], [-2.0, 3.0]])
    plan = m.mppi_plan(point_mass, z0, goal, 5, 2, n_iters=15, generator=gen(3))
    err = ((z0 + plan.sum(dim=1) - goal) ** 2).sum(-1)
    assert (err < 0.05).all(), f"final squared distances {err.tolist()} should be ~0"


def test_warm_start_saves_iterations():
    z, goal = torch.zeros(1, 2), torch.tensor([[10.0, -8.0]])  # far away: needs many cold iterations
    plan = m.mppi_plan(point_mass, z, goal, 5, 2, n_iters=30, generator=gen(4))
    z = z + plan[:, 0]  # execute the first action; the model is exact
    kw = dict(n_iters=1, generator=gen(5))
    warm = m.mppi_plan(point_mass, z, goal, 5, 2, init_mean=m.shift_plan(plan), **kw)
    cold = m.mppi_plan(point_mass, z, goal, 5, 2, **kw)
    cost = lambda p: float(((z + p.sum(dim=1) - goal) ** 2).sum())
    assert cost(warm) < 0.5, f"the shifted previous plan is already near-optimal: cost {cost(warm):.3f}"
    assert cost(warm) < 0.1 * cost(cold), (
        f"after one iteration the warm-started plan should be far better: warm {cost(warm):.4f}, cold {cost(cold):.4f}"
    )
