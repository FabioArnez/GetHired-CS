import torch

from gymlib.loader import load_for

m = load_for(__file__)


def gen(seed):
    return torch.Generator().manual_seed(seed)


def rand_dist(g, *shape):
    return torch.softmax(torch.randn(*shape, generator=g) * 1.5, dim=-1)


def sample_drafts(q, g):
    return torch.multinomial(q, 1, generator=g).squeeze(-1)


def test_examples():
    p, q = torch.tensor([0.5, 0.5]), torch.tensor([1.0, 0.0])
    assert abs(m.expected_acceptance(p, q) - 0.5) < 1e-6
    torch.testing.assert_close(m.residual_distribution(p, q), torch.tensor([0.0, 1.0]))


def test_residual_distribution_and_expected_acceptance():
    g = gen(0)
    for _ in range(5):
        p, q = rand_dist(g, 6), rand_dist(g, 6)
        want = (p - q).clamp(min=0)
        want = want / want.sum()
        res = m.residual_distribution(p, q)
        torch.testing.assert_close(res, want)
        assert abs(res.sum().item() - 1) < 1e-5
        assert abs(m.expected_acceptance(p, q) - torch.minimum(p, q).sum().item()) < 1e-6
        # identity: rejection mass = 1 - alpha = sum of positive part of p - q
        assert abs((1 - m.expected_acceptance(p, q)) - (p - q).clamp(min=0).sum().item()) < 1e-5
    p = rand_dist(g, 5)
    assert abs(m.expected_acceptance(p, p) - 1) < 1e-5
    disj_p, disj_q = torch.tensor([0.5, 0.5, 0, 0]), torch.tensor([0, 0, 0.3, 0.7])
    assert m.expected_acceptance(disj_p, disj_q) == 0


def test_identical_models_always_accept():
    g = gen(1)
    k, V = 4, 7
    q = rand_dist(g, k, V)
    p = torch.cat([q, rand_dist(g, 1, V)])
    for seed in range(30):
        drafts = sample_drafts(q, g)
        out = m.speculative_step(p, q, drafts, gen(seed))
        assert len(out) == k + 1, f"p == q must accept all {k} drafts and add a bonus token, got {out}"
        assert out[:k] == drafts.tolist(), f"accepted tokens must be the drafts {drafts.tolist()}, got {out[:k]}"
        assert all(isinstance(t, int) for t in out)


def test_target_dominating_draft_accepts():
    # p(x) >= q(x) at the drafted token: acceptance probability is min(1, >=1) = 1
    q = torch.tensor([[0.2, 0.8]])
    p = torch.tensor([[0.6, 0.4], [0.5, 0.5]])
    for seed in range(30):
        out = m.speculative_step(p, q, torch.tensor([0]), gen(seed))
        assert len(out) == 2 and out[0] == 0, f"draft token 0 has p > q so it is always accepted, got {out}"


def test_disjoint_supports_always_reject_and_resample_from_p():
    V, k = 6, 3
    q = torch.zeros(k, V)
    q[:, :3] = torch.tensor([0.2, 0.3, 0.5])
    p = torch.zeros(k + 1, V)
    p[:, 3:] = torch.tensor([0.5, 0.25, 0.25])
    g = gen(2)
    seen = set()
    for seed in range(60):
        drafts = sample_drafts(q, g)
        out = m.speculative_step(p, q, drafts, gen(seed))
        assert len(out) == 1, f"nothing the draft proposes can be accepted, expected length 1, got {out}"
        assert out[0] in (3, 4, 5), f"the correction must come from the target support, got {out}"
        seen.add(out[0])
    assert len(seen) == 3


def test_rejection_never_outputs_zero_residual_token():
    # Whenever the output differs from the draft token, it was resampled from max(0, p - q), which is 0 where p <= q.
    g = gen(3)
    q = torch.tensor([[0.5, 0.3, 0.1, 0.1]])
    p = torch.tensor([[0.1, 0.1, 0.4, 0.4], [0.25, 0.25, 0.25, 0.25]])
    n_rej = 0
    for seed in range(150):
        x = sample_drafts(q, g)
        out = m.speculative_step(p, q, x, gen(seed))
        if len(out) == 1:
            n_rej += 1
            assert out[0] in (2, 3), f"residual = [0, 0, .5, .5], got token {out[0]} (draft {x.tolist()})"
        else:
            assert out[0] == int(x[0]) and len(out) == 2
    assert n_rej > 20


def test_reproducible_with_generator_seed():
    # All randomness must come from the generator: a global-RNG draw makes repeated calls differ.
    g = gen(4)
    q = torch.tensor([[0.6, 0.2, 0.1, 0.1]] * 3)
    p = rand_dist(g, 4, 4)
    for seed in range(40):
        drafts = sample_drafts(q, g)
        torch.manual_seed(1000 + seed)
        a = m.speculative_step(p, q, drafts, gen(seed))
        torch.manual_seed(2000 + seed)
        b = m.speculative_step(p, q, drafts, gen(seed))
        assert a == b, f"same generator seed gave different outputs {a} vs {b}: use generator= for every draw"


def test_k1_output_distribution_is_target():
    g = gen(5)
    V, N = 4, 5000
    q = torch.tensor([[0.7, 0.1, 0.1, 0.1]])
    p = torch.tensor([[0.1, 0.2, 0.3, 0.4], [0.25, 0.25, 0.25, 0.25]])
    drafts = torch.multinomial(q[0], N, replacement=True, generator=g)
    first = torch.zeros(V)
    for j in range(N):
        first[m.speculative_step(p, q, drafts[j : j + 1], g)[0]] += 1
    emp = first / N
    # The naive alternatives are far from p here: "draw from p on reject" gives ~[.16,.2,.28,.36] ... and
    # "always accept the draft" gives q itself, [.7, .1, .1, .1].
    assert (emp - p[0]).abs().max() < 0.035, f"first emitted token distribution {emp.tolist()}, target {p[0].tolist()}"


def test_k3_marginals_and_length():
    g = gen(6)
    k, V, N = 3, 4, 3500
    q = rand_dist(g, k, V)
    p = rand_dist(g, k + 1, V)
    drafts = torch.stack([torch.multinomial(q[i], N, replacement=True, generator=g) for i in range(k)], dim=1)
    first, second, lengths = torch.zeros(V), torch.zeros(V), []
    for j in range(N):
        out = m.speculative_step(p, q, drafts[j], g)
        assert 1 <= len(out) <= k + 1
        first[out[0]] += 1
        lengths.append(len(out))
        if len(out) >= 2:
            second[out[1]] += 1
    emp1 = first / N
    assert (emp1 - p[0]).abs().max() < 0.035, f"token 1: got {emp1.tolist()}, target {p[0].tolist()}"
    emp2 = second / second.sum()
    assert (emp2 - p[1]).abs().max() < 0.05, f"token 2 (given emitted): got {emp2.tolist()}, target {p[1].tolist()}"
    # E[length] = 1 + a0 + a0 a1 + a0 a1 a2 with a_i = expected_acceptance(p_i, q_i)
    alphas = [m.expected_acceptance(p[i], q[i]) for i in range(k)]
    want, prod = 1.0, 1.0
    for a in alphas:
        prod *= a
        want += prod
    got = sum(lengths) / N
    assert abs(got - want) < 0.07, f"mean number of emitted tokens {got:.3f}, theory {want:.3f}"
