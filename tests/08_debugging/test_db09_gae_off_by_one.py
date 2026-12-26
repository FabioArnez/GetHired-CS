import torch

from gymlib.loader import load_for

m = load_for(__file__)


def brute_force_gae(r, v, d, last_v, gamma, lam):
    """A_t = sum_l (gamma lam)^l delta_{t+l}, stopping after the first step whose done flag is set."""
    r, v, d = r.tolist(), v.tolist(), d.tolist()
    T = len(r)
    next_v = [v[t + 1] if t + 1 < T else last_v for t in range(T)]
    delta = [r[t] + gamma * next_v[t] * (1 - d[t]) - v[t] for t in range(T)]
    adv = []
    for t in range(T):
        total, coef = 0.0, 1.0
        for k in range(t, T):
            total += coef * delta[k]
            if d[k]:
                break
            coef *= gamma * lam
        adv.append(total)
    return torch.tensor(adv, dtype=torch.float64)


def rollout(T=12, seed=0, p_done=0.2):
    g = torch.Generator().manual_seed(seed)
    r = torch.randn(T, generator=g, dtype=torch.float64)
    v = torch.randn(T, generator=g, dtype=torch.float64) + 2.0
    d = (torch.rand(T, generator=g, dtype=torch.float64) < p_done).double()
    last_v = float(torch.randn(1, generator=g).item()) + 2.0
    return r, v, d, last_v


def test_single_step():
    r, v = torch.tensor([1.0], dtype=torch.float64), torch.tensor([0.5], dtype=torch.float64)
    for done, want in [(0.0, 1.0 + 0.9 * 2.0 - 0.5), (1.0, 1.0 - 0.5)]:
        adv, ret = m.compute_gae(r, v, torch.tensor([done], dtype=torch.float64), 2.0, gamma=0.9, lam=0.8)
        assert abs(adv.item() - want) < 1e-9, f"T=1, done={done}: advantage {adv.item()}, expected {want}"
        assert abs(ret.item() - (want + 0.5)) < 1e-9, f"T=1, done={done}: return {ret.item()}, expected {want + 0.5}"


def test_matches_brute_force():
    for seed in range(10):
        r, v, d, last_v = rollout(T=12, seed=seed)
        adv, ret = m.compute_gae(r, v, d, last_v, gamma=0.97, lam=0.9)
        want = brute_force_gae(r, v, d, last_v, 0.97, 0.9)
        torch.testing.assert_close(adv, want, msg=f"seed {seed}, dones {d.tolist()}")
        torch.testing.assert_close(ret, want + v, msg=f"seed {seed}: returns must be advantages + values")


def test_first_step_is_computed():
    r, v, d, last_v = rollout(T=6, seed=3, p_done=0.0)
    adv, _ = m.compute_gae(r, v, d, last_v, gamma=0.99, lam=0.95)
    want = brute_force_gae(r, v, d, last_v, 0.99, 0.95)
    assert abs(adv[0].item() - want[0].item()) < 1e-9, f"A_0 = {adv[0].item()}, expected {want[0].item()}"


def test_lambda_zero_is_the_td_error():
    r, v, d, last_v = rollout(T=8, seed=4)
    adv, _ = m.compute_gae(r, v, d, last_v, gamma=0.9, lam=0.0)
    next_v = torch.cat([v[1:], torch.tensor([last_v], dtype=torch.float64)])
    torch.testing.assert_close(adv, r + 0.9 * next_v * (1 - d) - v)


def test_lambda_one_is_the_discounted_return_minus_value():
    r, v, _, last_v = rollout(T=7, seed=5)
    d = torch.zeros(7, dtype=torch.float64)
    adv, ret = m.compute_gae(r, v, d, last_v, gamma=0.9, lam=1.0)
    g, disc = last_v, []
    for t in reversed(range(7)):
        g = r[t].item() + 0.9 * g
        disc.append(g)
    disc = torch.tensor(disc[::-1], dtype=torch.float64)
    torch.testing.assert_close(adv, disc - v)
    torch.testing.assert_close(ret, disc)


def test_no_bootstrap_across_episode_end():
    r, v, _, last_v = rollout(T=8, seed=6)
    d = torch.zeros(8, dtype=torch.float64)
    d[3] = 1.0  # the episode ends at step 3; step 4 starts a new one
    adv1, _ = m.compute_gae(r, v, d, last_v, gamma=0.99, lam=0.95)
    v2 = v.clone()
    v2[4] += 100.0  # value of the NEW episode's first state
    adv2, _ = m.compute_gae(r, v2, d, last_v, gamma=0.99, lam=0.95)
    torch.testing.assert_close(
        adv1[:4], adv2[:4], msg="V(first state of the next episode) leaked into the previous one"
    )


def test_returns_use_raw_advantages_when_normalizing():
    r, v, d, last_v = rollout(T=16, seed=7)
    adv_raw, ret_raw = m.compute_gae(r, v, d, last_v, normalize=False)
    adv_n, ret_n = m.compute_gae(r, v, d, last_v, normalize=True)
    torch.testing.assert_close(ret_n, ret_raw, msg="normalize must not change the returns (value targets)")
    torch.testing.assert_close(ret_raw, adv_raw + v)
    assert abs(adv_n.mean().item()) < 1e-6 and abs(adv_n.std().item() - 1.0) < 1e-6, "normalised advantages"
    torch.testing.assert_close(adv_n, (adv_raw - adv_raw.mean()) / (adv_raw.std() + 1e-8))


def test_float32_inputs_and_shapes():
    r, v, d, last_v = rollout(T=5, seed=8)
    adv, ret = m.compute_gae(r.float(), v.float(), d.float(), last_v)
    assert adv.shape == (5,) and ret.shape == (5,)
    assert adv.dtype == torch.float32 and ret.dtype == torch.float32
