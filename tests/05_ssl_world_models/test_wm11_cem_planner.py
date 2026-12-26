import torch

from gymlib.loader import load_for

m = load_for(__file__)


def point_mass(z, a):
    return z + a


def gen(seed):
    return torch.Generator().manual_seed(seed)


def test_rollout_cost_point_mass():
    g = gen(0)
    B, S, H, A = 2, 7, 4, 2
    z0, goal = torch.randn(B, A, generator=g), torch.randn(B, A, generator=g)
    cand = torch.randn(B, S, H, A, generator=g)
    got = m.rollout_cost(point_mass, z0, goal, cand)
    assert got.shape == (B, S), f"expected (B, S) = {(B, S)}, got {tuple(got.shape)}"
    want = (z0[:, None] + cand.sum(dim=2) - goal[:, None]).pow(2).sum(-1)
    torch.testing.assert_close(got, want, msg="z_H = z0 + sum_t a_t for z' = z + a; cost = ||z_H - goal||^2")


def test_rollout_cost_applies_dynamics_in_order():
    def damped(z, a):
        return 0.5 * z + a

    g = gen(1)
    B, S, H, A = 3, 4, 3, 2
    z0, goal = torch.randn(B, A, generator=g), torch.randn(B, A, generator=g)
    cand = torch.randn(B, S, H, A, generator=g)
    want = torch.empty(B, S)
    for b in range(B):
        for s in range(S):
            z = z0[b]
            for t in range(H):
                z = 0.5 * z + cand[b, s, t]
            want[b, s] = ((z - goal[b]) ** 2).sum()
    torch.testing.assert_close(m.rollout_cost(damped, z0, goal, cand), want,
                               msg="apply the dynamics step by step, t = 0..H-1, starting from each env's z0")


def test_cem_mechanics(monkeypatch):
    """Intercept rollout_cost to check sampling, candidate 0, elite selection and refitting."""
    calls = []
    real = m.rollout_cost

    def spy(dynamics, z0, z_goal, candidates):
        costs = real(dynamics, z0, z_goal, candidates)
        calls.append((candidates.clone(), costs.clone()))
        return costs

    monkeypatch.setattr(m, "rollout_cost", spy)
    B, H, A, S, K = 2, 3, 2, 20, 5
    z0 = torch.zeros(B, A)
    goal = torch.tensor([[2.0, -1.0], [-3.0, 0.5]])
    plan = m.cem_plan(point_mass, z0, goal, horizon=H, action_dim=A, n_samples=S, n_elites=K, n_iters=4,
                      action_low=-1.0, action_high=1.0, generator=gen(2))
    assert len(calls) == 4, f"expected one rollout_cost call per iteration (4), got {len(calls)}"
    assert plan.shape == (B, H, A)
    mean = torch.zeros(B, H, A)
    for it, (cand, costs) in enumerate(calls):
        assert cand.shape == (B, S, H, A) and costs.shape == (B, S)
        assert cand.min() >= -1.0 and cand.max() <= 1.0, "candidates must be clamped to the action bounds"
        torch.testing.assert_close(cand[:, 0], mean, msg=f"iteration {it}: candidate 0 must be the current mean")
        idx = costs.argsort(dim=1)[:, :K]
        elites = torch.stack([cand[b, idx[b]] for b in range(B)])
        mean = elites.mean(dim=1)
    torch.testing.assert_close(plan, mean, msg="return the mean of the last iteration's elites (smallest costs)")


def test_unreachable_goal_saturates_the_actions():
    z0 = torch.zeros(1, 2)
    goal = torch.tensor([[6.0, 0.0]])
    plan = m.cem_plan(point_mass, z0, goal, horizon=5, action_dim=2, action_low=-1.0, action_high=1.0, generator=gen(3))
    assert torch.allclose(plan[0, :, 0], torch.ones(5), atol=0.05), f"x actions should all be ~1, got {plan[0, :, 0].tolist()}"
    final = z0 + plan.sum(dim=1)
    cost = float(((final - goal) ** 2).sum())
    assert abs(cost - 1.0) < 0.1, f"best reachable cost is (6 - 5)^2 = 1, got {cost:.3f}"


def test_batched_reachable_goals():
    z0 = torch.tensor([[0.5, 0.5], [0.0, 0.0], [-1.0, 2.0]])
    goal = torch.tensor([[1.5, -2.0], [-2.0, 3.0], [0.0, 0.0]])
    plan = m.cem_plan(point_mass, z0, goal, horizon=5, action_dim=2, generator=gen(4))
    final = z0 + plan.sum(dim=1)
    err = ((final - goal) ** 2).sum(-1)
    assert (err < 1e-2).all(), f"every environment should reach its own goal, squared errors {err.tolist()}"


def test_deterministic_with_generator():
    z0, goal = torch.zeros(2, 2), torch.ones(2, 2)
    kw = dict(horizon=4, action_dim=2, n_samples=50, n_elites=5, n_iters=5)
    a = m.cem_plan(point_mass, z0, goal, generator=gen(5), **kw)
    b = m.cem_plan(point_mass, z0, goal, generator=gen(5), **kw)
    assert torch.equal(a, b), "the same generator seed must give the same plan"


def test_mpc_step_returns_first_action_of_the_plan():
    z0, goal = torch.tensor([[0.0, 1.0]]), torch.tensor([[2.0, -1.0]])
    kw = dict(horizon=4, action_dim=2, n_samples=60, n_elites=6, n_iters=6, action_low=-1.0, action_high=1.0)
    a = m.mpc_step(point_mass, z0, goal, generator=gen(6), **kw)
    plan = m.cem_plan(point_mass, z0, goal, generator=gen(6), **kw)
    assert a.shape == (1, 2), f"mpc_step returns the first action (B, A), got {tuple(a.shape)}"
    torch.testing.assert_close(a, plan[:, 0])


def test_closed_loop_corrects_model_error():
    """The real actuator is 20% weaker than the model thinks; replanning corrects it."""
    goal = torch.tensor([[3.0, -2.0]])
    kw = dict(action_dim=2, n_samples=100, n_elites=10, n_iters=10, action_low=-1.0, action_high=1.0)
    # 1) textbook MPC: plan, execute the first action, replan (horizon 1 keeps the plan identifiable)
    z, g = torch.zeros(1, 2), gen(7)
    for _ in range(12):
        z = z + 0.8 * m.mpc_step(point_mass, z, goal, horizon=1, generator=g, **kw)
    assert float((z - goal).norm()) < 0.05, f"MPC should end at the goal, distance {float((z - goal).norm()):.3f}"
    # 2) LeWM-eval style: execute the whole 5-step plan, then replan from the observed state
    z = torch.zeros(1, 2)
    for _ in range(4):
        z = z + 0.8 * m.cem_plan(point_mass, z, goal, horizon=5, generator=g, **kw).sum(dim=1)
    assert float((z - goal).norm()) < 0.1, f"chunked replanning should end at the goal, distance {float((z - goal).norm()):.3f}"
