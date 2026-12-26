import copy

import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)

D, A = 3, 2
CALLS = {"forward": 0}


class MLPMember(nn.Module):
    def __init__(self, seed):
        super().__init__()
        torch.manual_seed(seed)
        self.net = nn.Sequential(nn.Linear(D + A, 16), nn.Tanh(), nn.Linear(16, D))
        self.register_buffer("shift", torch.randn(D))

    def forward(self, z, a):
        CALLS["forward"] += 1
        return z + self.net(torch.cat([z, a], dim=-1)) + self.shift


class BumpMember(nn.Module):
    """z' = z + a + scale * bump(z) * e_y: members only disagree near the bump centre (2, 0)."""

    def __init__(self, scale):
        super().__init__()
        self.scale = nn.Parameter(torch.tensor(scale))
        self.register_buffer("center", torch.tensor([2.0, 0.0]))

    def forward(self, z, a):
        bump = torch.exp(-((z - self.center) ** 2).sum(-1, keepdim=True) / (2 * 0.5**2))
        return z + a + self.scale * bump * torch.tensor([0.0, 1.0])


def bump_ensemble():
    return m.Ensemble([BumpMember(s) for s in (-1.0, -0.5, 0.5, 1.0)])  # mean perturbation is zero


def test_vectorised_matches_loop_over_members():
    members = [MLPMember(seed) for seed in range(5)]
    g = torch.Generator().manual_seed(0)
    z, a = torch.randn(7, D, generator=g), torch.randn(7, A, generator=g)
    ens = m.Ensemble(members)
    CALLS["forward"] = 0
    with torch.no_grad():
        got = ens(z, a)
    assert CALLS["forward"] == 1, (
        f"forward ran {CALLS['forward']} times: evaluate all members in ONE vmapped functional_call, not a loop"
    )
    assert got.shape == (5, 7, D), f"expected (K, N, D) = (5, 7, {D}), got {tuple(got.shape)}"
    with torch.no_grad():
        want = torch.stack([mem(z, a) for mem in members])
    torch.testing.assert_close(got, want, msg="member k's prediction (parameters AND buffers of member k)")


def test_disagreement_definition():
    preds = torch.tensor([[[0.0, 1.0]], [[2.0, 1.0]], [[4.0, 4.0]]])  # K = 3, N = 1, D = 2
    got = m.disagreement(preds)
    assert got.shape == (1,)
    want = (torch.tensor([0.0, 2.0, 4.0]).var(unbiased=False) + torch.tensor([1.0, 1.0, 4.0]).var(unbiased=False)) / 2
    torch.testing.assert_close(got, want.reshape(1), msg="population variance across members, averaged over D")
    rand = torch.randn(4, 6, D, generator=torch.Generator().manual_seed(1))
    torch.testing.assert_close(m.disagreement(rand), rand.var(dim=0, unbiased=False).mean(-1))


def test_identical_members_do_not_disagree():
    base = MLPMember(3)
    ens = m.Ensemble([copy.deepcopy(base) for _ in range(4)])
    g = torch.Generator().manual_seed(2)
    z0, actions = torch.randn(5, D, generator=g), torch.randn(5, 4, A, generator=g)
    goal = torch.zeros(D)
    with torch.no_grad():
        preds = ens(z0, actions[:, 0])
        assert float(m.disagreement(preds).abs().max()) < 1e-10, "identical members -> zero disagreement"
        torch.testing.assert_close(m.plan_cost(ens, z0, actions, goal, beta=3.0), m.plan_cost(ens, z0, actions, goal, beta=0.0),
                                   msg="with identical members the epistemic term vanishes")


def test_plan_cost_matches_loop_reference():
    members = [MLPMember(seed) for seed in (10, 11, 12)]
    ens = m.Ensemble(members)
    g = torch.Generator().manual_seed(3)
    z0, actions, goal = torch.randn(4, D, generator=g), torch.randn(4, 5, A, generator=g), torch.randn(D, generator=g)
    with torch.no_grad():
        got = m.plan_cost(ens, z0, actions, goal, beta=0.7)
        z, dis = z0, torch.zeros(4)
        for t in range(5):
            preds = torch.stack([mem(z, actions[:, t]) for mem in members])
            dis += preds.var(dim=0, unbiased=False).mean(-1)
            z = preds.mean(0)
        want = ((z - goal) ** 2).sum(-1) + 0.7 * dis
    assert got.shape == (4,)
    torch.testing.assert_close(got, want, msg="roll out with the ensemble mean; add beta * sum of per-step disagreements")


def test_beta_prefers_the_path_where_members_agree():
    ens = bump_ensemble()
    z0, goal = torch.zeros(1, 2), torch.tensor([4.0, 0.0])
    straight = torch.tensor([[[0.5, 0.0]] * 8])  # through the bump
    detour = torch.tensor([[[0.5, 0.5]] * 3 + [[0.5, 0.0]] * 2 + [[0.5, -0.5]] * 3])  # around it
    with torch.no_grad():
        s0, d0 = float(m.plan_cost(ens, z0, straight, goal, 0.0)), float(m.plan_cost(ens, z0, detour, goal, 0.0))
        s1, d1 = float(m.plan_cost(ens, z0, straight, goal, 1.0)), float(m.plan_cost(ens, z0, detour, goal, 1.0))
    assert abs(s0) < 1e-6 and abs(d0) < 1e-6, "beta = 0: both paths reach the goal under the ensemble mean"
    assert s1 > 0.3 and d1 < 0.01, f"beta = 1: straight {s1:.4f} should cost much more than the detour {d1:.4f}"


def cem(cost_fn, seed, S=100, H=8, iters=12, K=10):
    g = torch.Generator().manual_seed(seed)
    mean, std = torch.zeros(H, 2), torch.ones(H, 2)
    for _ in range(iters):
        cand = (mean + std * torch.randn(S, H, 2, generator=g)).clamp(-1, 1)
        cand[0] = mean
        elites = cand[cost_fn(cand).topk(K, largest=False).indices]
        mean, std = elites.mean(0), elites.std(0).clamp_min(1e-3)
    return mean


def test_planner_avoids_the_unknown_region_when_beta_is_positive():
    ens = bump_ensemble()
    z0, goal = torch.zeros(1, 2), torch.tensor([4.0, 0.0])
    results = {}
    for beta in (0.0, 5.0):
        with torch.no_grad():
            plan = cem(lambda c: m.plan_cost(ens, z0.expand(c.shape[0], 2), c, goal, beta), seed=1)
        states = z0 + plan.cumsum(0)
        bump = torch.exp(-((states - torch.tensor([2.0, 0.0])) ** 2).sum(-1) / 0.5)
        results[beta] = (float(bump.max()), float((states[-1] - goal).norm()))
    assert results[0.0][0] > 0.3, f"sanity: without the epistemic term the plan crosses the bump ({results[0.0]})"
    assert results[5.0][0] < 0.1, f"with beta > 0 the plan should stay where members agree, max bump {results[5.0][0]:.3f}"
    assert results[5.0][1] < 0.1, f"... and still reach the goal (distance {results[5.0][1]:.3f})"
