import torch

from gymlib.loader import load_for

m = load_for(__file__)

Z0 = torch.zeros(1, 2)
GOAL = torch.tensor([[4.0, 0.0]])
CENTER = torch.tensor([2.0, 0.0])
R = 0.8


def gen(seed):
    return torch.Generator().manual_seed(seed)


def states_of(plan):
    return m.rollout_states(Z0, plan[:, None])[:, 0]  # (B, H, 2)


def max_violation(plan):
    return float(m.disk_constraint(states_of(plan)[:, None], CENTER, R).max())


def goal_distance(plan):
    return float((states_of(plan)[:, -1] - GOAL).norm())


def probe_candidates():
    g = gen(99)
    return torch.randn(1, 40, 8, 2, generator=g).clamp(-1, 1)


def capture_cost_fns(monkeypatch):
    """Wrap the given cem: evaluate each cost_fn on fixed probe candidates at call time."""
    probes = []
    real = m.cem

    def spy(cost_fn, *args, **kwargs):
        probes.append(cost_fn(probe_candidates()).detach().clone())
        return real(cost_fn, *args, **kwargs)

    monkeypatch.setattr(m, "cem", spy)
    return probes


def pieces(cand):
    states = m.rollout_states(Z0, cand)
    return m.task_cost(states, cand, GOAL), m.disk_constraint(states, CENTER, R)


def test_unconstrained_crosses_disk_and_penalty_avoids_it():
    free = m.plan_unconstrained(Z0, GOAL, generator=gen(0))
    assert max_violation(free) > 0.2, "sanity: the unconstrained plan should go straight through the disk"
    plan = m.plan_penalty(Z0, GOAL, CENTER, R, generator=gen(0))
    assert plan.shape == (1, 8, 2), f"expected a (B, H, 2) plan, got {tuple(plan.shape)}"
    assert max_violation(plan) < 0.05, f"penalty plan enters the disk (max c = {max_violation(plan):.3f})"
    assert goal_distance(plan) < 0.3, f"penalty plan should still reach the goal (distance {goal_distance(plan):.3f})"


def test_penalty_cost_function(monkeypatch):
    probes = capture_cost_fns(monkeypatch)
    m.plan_penalty(Z0, GOAL, CENTER, R, weight=7.0, generator=gen(1), n_iters=2)
    assert len(probes) == 1, "plan_penalty should call cem once"
    task, c = pieces(probe_candidates())
    torch.testing.assert_close(probes[0], task + 7.0 * torch.relu(c).pow(2).sum(-1),
                               msg="penalty cost = task_cost + weight * sum_t relu(c_t)^2")


def test_rejection_ranks_feasible_first(monkeypatch):
    probes = []
    real = m.cem
    detour = torch.tensor([[0.5, 1.0]] * 2 + [[0.5, 0.0]] * 4 + [[0.5, -1.0]] * 2)  # over the disk
    straight = torch.tensor([[0.5, 0.0]] * 8)  # through the center: cheap but infeasible
    grazing = torch.tensor([[0.5, 0.3]] * 2 + [[0.5, 0.0]] * 4 + [[0.5, -0.3]] * 2)  # clips the disk
    cand = torch.stack([detour, straight, grazing])[None]  # (1, 3, 8, 2)

    def spy(cost_fn, *args, **kwargs):
        probes.append(cost_fn(cand).detach().clone())
        return real(cost_fn, *args, **kwargs)

    monkeypatch.setattr(m, "cem", spy)
    m.plan_rejection(Z0, GOAL, CENTER, R, generator=gen(2), n_iters=2)
    key = probes[0][0]
    task, c = pieces(cand)
    assert (c[0, 0] <= 0).all() and (c[0, 1] > 0).any() and (c[0, 2] > 0).any(), "sanity of the probe paths"
    assert float(task[0, 1]) < float(task[0, 0]), "sanity: the straight path has the lower task cost"
    torch.testing.assert_close(key[0], task[0, 0], msg="a feasible sample is ranked by its task cost")
    assert key[0] < key[2] < key[1], (
        f"keys {key.tolist()}: feasible first, then infeasible samples by total violation (grazing < straight)"
    )


def test_rejection_plan_is_feasible(monkeypatch):
    outputs = []
    real = m.cem

    def spy(*args, **kwargs):
        out = real(*args, **kwargs)
        outputs.append(out)
        return out

    monkeypatch.setattr(m, "cem", spy)
    plan = m.plan_rejection(Z0, GOAL, CENTER, R, generator=gen(3))
    assert plan.shape == (1, 8, 2)
    assert len(outputs) == 1 and torch.equal(plan, outputs[0][1]), (
        "return the CEM's `best` sample (checked feasible), not the mean: the mean of feasible samples can be infeasible"
    )
    assert max_violation(plan) <= 1e-6, f"rejection must return a feasible (checked) sample, max c = {max_violation(plan):.4f}"
    assert goal_distance(plan) < 0.3, f"and still get close to the goal (distance {goal_distance(plan):.3f})"


def test_auglag_dual_updates_and_result(monkeypatch):
    probes = capture_cost_fns(monkeypatch)
    plan, lam, history = m.plan_auglag(Z0, GOAL, CENTER, R, n_outer=6, rho_init=0.1, rho_scale=2.0, generator=gen(4))
    assert plan.shape == (1, 8, 2) and lam.shape == (1, 8), "plan (B, H, 2) and one multiplier per time step (B, H)"
    assert isinstance(history, list) and len(history) == 6, "one history entry per outer step"
    assert len(probes) == 6, "one CEM solve per outer step"
    task, c = pieces(probe_candidates())
    for k, h in enumerate(history):
        assert abs(h["rho"] - min(1e4, 0.1 * 2.0**k)) < 1e-12, f"step {k}: rho should be {0.1 * 2.0**k}"
        assert (h["lam"] >= 0).all(), "multipliers must stay non-negative"
        want = task + (h["lam"][:, None, :] * c).sum(-1) + h["rho"] * torch.relu(c).pow(2).sum(-1)
        torch.testing.assert_close(probes[k], want, msg=f"step {k}: L = task + sum lam_t c_t + rho sum relu(c_t)^2 "
                                                          "with the lam and rho recorded for this step")
        nxt = history[k + 1]["lam"] if k + 1 < len(history) else lam
        torch.testing.assert_close(nxt, (h["lam"] + h["rho"] * h["c"]).clamp_min(0.0),
                                   msg=f"step {k}: dual update lam <- max(0, lam + rho * c(plan))")
        violated = h["c"] > 0
        assert (nxt[violated] > h["lam"][violated]).all(), "multipliers must grow where the constraint is violated"
    torch.testing.assert_close(history[0]["lam"], torch.zeros(1, 8), msg="multipliers start at zero")
    torch.testing.assert_close(history[-1]["c"], m.disk_constraint(states_of(plan)[:, None], CENTER, R)[:, 0],
                               msg="history c must be the constraint values of the returned plan")
    assert (history[0]["c"] > 0).any(), "sanity: with rho_init = 0.1 the first plan should still clip the disk"
    assert max(float(h["lam"].max()) for h in history[1:]) > 0, "some multiplier should have become active"
    assert max_violation(plan) < 0.05, f"final plan should (almost) respect the disk, max c = {max_violation(plan):.3f}"
    assert goal_distance(plan) < 0.3, f"final plan should reach the goal (distance {goal_distance(plan):.3f})"
