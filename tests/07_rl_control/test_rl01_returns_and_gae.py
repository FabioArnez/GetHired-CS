import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


# ----------------------------------------------------------------------------- brute-force references


def episode_end(dones, t):
    """Index of the last step of the episode containing step t, and whether it terminated."""
    T = len(dones)
    k = t
    while k < T - 1 and not dones[k]:
        k += 1
    return k, bool(dones[k])


def brute_returns(rewards, dones, gamma, last_value):
    """G_t as an explicit forward sum over the rest of the episode (plus a bootstrap if cut off)."""
    T = len(rewards)
    out = np.zeros(T)
    for t in range(T):
        end, terminated = episode_end(dones, t)
        out[t] = sum(gamma ** (k - t) * rewards[k] for k in range(t, end + 1))
        if not terminated:  # the rollout ended mid-episode: bootstrap from V(s_T)
            out[t] += gamma ** (T - t) * last_value
    return out


def brute_gae(rewards, values, dones, last_value, gamma, lam):
    """A_t = sum_k (gamma * lam)^k delta_{t+k} within the episode, deltas computed one by one."""
    T = len(rewards)
    v_next = [0.0 if dones[t] else (values[t + 1] if t + 1 < T else last_value) for t in range(T)]
    deltas = [rewards[t] + gamma * v_next[t] - values[t] for t in range(T)]
    adv = np.zeros(T)
    for t in range(T):
        end, _ = episode_end(dones, t)
        adv[t] = sum((gamma * lam) ** (k - t) * deltas[k] for k in range(t, end + 1))
    return adv


def random_rollout(rng, T, p_done=0.2):
    rewards = rng.normal(size=T)
    values = rng.normal(size=T)
    dones = rng.random(T) < p_done
    return rewards, values, dones, float(rng.normal())


# ----------------------------------------------------------------------------- tests


def test_docstring_examples():
    got = m.discounted_returns(np.array([1.0, 1.0, 1.0]), np.array([0, 0, 1]), gamma=0.5)
    np.testing.assert_allclose(got, [1.75, 1.5, 1.0], err_msg="rewards [1,1,1], dones [0,0,1], gamma 0.5")
    got = m.discounted_returns(np.ones(4), np.array([0, 1, 0, 0]), gamma=0.9, last_value=10.0)
    np.testing.assert_allclose(
        got, [1.9, 1.0, 10.0, 10.0],
        err_msg="dones[1] = 1 ends the first episode: G_1 = r_1 only; the second episode bootstraps from 10",
    )


def test_returns_match_brute_force():
    rng = np.random.default_rng(0)
    for T in (1, 2, 7, 25):
        for _ in range(5):
            r, _, d, lv = random_rollout(rng, T)
            got = m.discounted_returns(r, d, 0.9, lv)
            np.testing.assert_allclose(got, brute_returns(r, d, 0.9, lv), rtol=1e-12, atol=1e-12,
                                       err_msg=f"T={T}, dones={d.astype(int)}")


def test_returns_terminal_last_step_ignores_last_value():
    r, d = np.array([1.0, 2.0]), np.array([False, True])
    np.testing.assert_allclose(m.discounted_returns(r, d, 0.9, last_value=1e6), [1.0 + 0.9 * 2.0, 2.0],
                               err_msg="dones[-1] = 1: the episode is over, last_value must not be used")


def test_gae_matches_brute_force():
    rng = np.random.default_rng(1)
    for T in (1, 3, 10, 30):
        for lam in (0.0, 0.5, 0.95, 1.0):
            r, v, d, lv = random_rollout(rng, T)
            adv, ret = m.gae(r, v, d, lv, gamma=0.97, lam=lam)
            want = brute_gae(r, v, d, lv, 0.97, lam)
            np.testing.assert_allclose(adv, want, rtol=1e-10, atol=1e-10,
                                       err_msg=f"T={T}, lam={lam}, dones={d.astype(int)}")
            np.testing.assert_allclose(ret, want + v, rtol=1e-10, atol=1e-10,
                                       err_msg="returns must equal advantages + values")


def test_gae_lambda_one_is_monte_carlo_advantage():
    r, v, d, lv = random_rollout(np.random.default_rng(2), 40)
    adv, _ = m.gae(r, v, d, lv, gamma=0.99, lam=1.0)
    np.testing.assert_allclose(adv, m.discounted_returns(r, d, 0.99, lv) - v, rtol=1e-10, atol=1e-10)


def test_gae_lambda_zero_is_td_error():
    r, v, d, lv = random_rollout(np.random.default_rng(3), 40)
    adv, _ = m.gae(r, v, d, lv, gamma=0.99, lam=0.0)
    v_next = np.append(v[1:], lv) * (1.0 - d)
    np.testing.assert_allclose(adv, r + 0.99 * v_next - v, rtol=1e-12, atol=1e-12)


def test_vectorised_over_environments():
    rng = np.random.default_rng(4)
    T, N = 12, 5
    r, v = rng.normal(size=(T, N)), rng.normal(size=(T, N))
    d = rng.random((T, N)) < 0.25
    lv = rng.normal(size=N)
    G = m.discounted_returns(r, d, 0.9, lv)
    adv, ret = m.gae(r, v, d, lv, 0.9, 0.8)
    assert G.shape == adv.shape == ret.shape == (T, N), f"expected (T, N) = {(T, N)}, got {G.shape}, {adv.shape}"
    for n in range(N):  # every column is an independent environment
        np.testing.assert_allclose(G[:, n], brute_returns(r[:, n], d[:, n], 0.9, lv[n]), atol=1e-12,
                                   err_msg=f"returns, env column {n}")
        np.testing.assert_allclose(adv[:, n], brute_gae(r[:, n], v[:, n], d[:, n], lv[n], 0.9, 0.8), atol=1e-10,
                                   err_msg=f"advantages, env column {n}")


def test_inputs_are_not_modified():
    r, v, d, lv = random_rollout(np.random.default_rng(5), 8)
    r0, v0, d0 = r.copy(), v.copy(), d.copy()
    m.discounted_returns(r, d, 0.9, lv)
    m.gae(r, v, d, lv, 0.9, 0.9)
    assert np.array_equal(r, r0) and np.array_equal(v, v0) and np.array_equal(d, d0), "inputs were modified"
