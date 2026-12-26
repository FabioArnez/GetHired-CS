import math
import warnings

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def brute_entropy(p):
    return -sum(x * math.log(x) for x in p if x > 0)


def test_entropy_known_values_and_zeros():
    np.testing.assert_allclose(m.entropy(np.full(4, 0.25)), math.log(4), err_msg="use natural logs (nats)")
    with warnings.catch_warnings():
        warnings.simplefilter("error")  # log(0) warnings count as failures here
        got = m.entropy(np.array([[1.0, 0.0, 0.0], [0.5, 0.5, 0.0]]))
    assert np.all(np.isfinite(got)), f"got {got}: 0 log 0 must be 0, not nan"
    np.testing.assert_allclose(got, [0.0, math.log(2)], atol=1e-10)


def test_entropy_matches_loop_and_axis():
    rng = np.random.default_rng(0)
    p = rng.dirichlet(np.ones(6) * 0.5, size=20)  # (20, 6), some tiny entries
    np.testing.assert_allclose(m.entropy(p), [brute_entropy(row) for row in p], rtol=1e-8, atol=1e-10)
    np.testing.assert_allclose(m.entropy(p.T, axis=0), m.entropy(p), rtol=1e-12)


def test_identical_members_have_zero_epistemic():
    rng = np.random.default_rng(1)
    p = rng.dirichlet(np.ones(5), size=30)  # (30, 5)
    probs = np.repeat(p[None], 8, axis=0)  # (8, 30, 5): every member identical
    total, alea, epi = m.uncertainty_decomposition(probs)
    assert total.shape == alea.shape == epi.shape == (30,)
    assert np.all(epi >= 0.0), "clip the mutual information at 0 (round-off can make it -1e-16)"
    np.testing.assert_allclose(epi, 0.0, atol=1e-12)
    np.testing.assert_allclose(alea, total, rtol=1e-10)


def test_confident_disagreement_is_epistemic():
    C = 4
    probs = np.eye(C)[:, None, :]  # (S=4, N=1, C=4): member s is one-hot on class s
    total, alea, epi = m.uncertainty_decomposition(probs)
    np.testing.assert_allclose(total, [math.log(C)], rtol=1e-10)
    np.testing.assert_allclose(alea, [0.0], atol=1e-10)
    np.testing.assert_allclose(epi, [math.log(C)], rtol=1e-10)


def test_agreed_uniform_is_aleatoric():
    probs = np.full((6, 3, 5), 0.2)
    total, alea, epi = m.uncertainty_decomposition(probs)
    np.testing.assert_allclose(alea, math.log(5), rtol=1e-10)
    np.testing.assert_allclose(total, math.log(5), rtol=1e-10)
    np.testing.assert_allclose(epi, 0.0, atol=1e-12)


def test_soft_disagreement_ranks_above_agreement():
    confident = np.full((3, 1, 3), 0.01)
    for s in range(3):
        confident[s, 0, s] = 0.98  # confident members, each on a different class
    noisy = np.full((3, 1, 3), 1 / 3)  # agreeing, maximally uncertain members
    _, a1, e1 = m.uncertainty_decomposition(confident)
    _, a2, e2 = m.uncertainty_decomposition(noisy)
    assert e1[0] > 0.8 * math.log(3) and a1[0] < 0.2, f"disagreement: epistemic {e1[0]:.3f}, aleatoric {a1[0]:.3f}"
    assert e2[0] < 1e-9 < a2[0]


def test_random_matches_loop_and_bounds():
    rng = np.random.default_rng(2)
    S, N, C = 7, 40, 6
    probs = rng.dirichlet(np.ones(C), size=(S, N))  # (S, N, C)
    total, alea, epi = m.uncertainty_decomposition(probs)
    for n in range(N):
        t = brute_entropy(probs[:, n].mean(0))
        a = np.mean([brute_entropy(probs[s, n]) for s in range(S)])
        np.testing.assert_allclose([total[n], alea[n], epi[n]], [t, a, max(t - a, 0.0)], rtol=1e-8, atol=1e-12)
    assert np.all(epi >= 0) and np.all(total <= math.log(C) + 1e-12)
    assert np.all(epi <= math.log(S) + 1e-12), "mutual information is at most log S"
