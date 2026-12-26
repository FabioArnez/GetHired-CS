import itertools

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)

MOVES = [(-1, 0), (0, 1), (1, 0), (0, -1)]  # up, right, down, left


def gridworld(rows, cols, goal):
    """Deterministic grid: -1 per move, bumping into a wall stays put, the goal is absorbing (reward 0)."""
    S = rows * cols
    P = np.zeros((S, 4, S))
    R = np.full((S, 4), -1.0)
    for r, c in itertools.product(range(rows), range(cols)):
        s = r * cols + c
        for a, (dr, dc) in enumerate(MOVES):
            if (r, c) == goal:
                P[s, a, s], R[s, a] = 1.0, 0.0
                continue
            nr, nc = min(max(r + dr, 0), rows - 1), min(max(c + dc, 0), cols - 1)
            P[s, a, nr * cols + nc] = 1.0
    return P, R


def random_mdp(rng, S, A):
    P = rng.dirichlet(np.ones(S), size=(S, A))
    R = rng.normal(size=(S, A))
    return P, R


def reference_eval(P, R, gamma, policy):
    S = P.shape[0]
    P_pi = np.array([P[s, policy[s]] for s in range(S)])
    R_pi = np.array([R[s, policy[s]] for s in range(S)])
    return np.linalg.solve(np.eye(S) - gamma * P_pi, R_pi)


def brute_force_optimum(P, R, gamma):
    """V* = element-wise max over ALL A^S deterministic policies (an optimal one dominates everywhere)."""
    S, A = R.shape
    return np.max([reference_eval(P, R, gamma, np.array(pi)) for pi in itertools.product(range(A), repeat=S)], axis=0)


def assert_greedy(P, R, gamma, V, policy, name):
    Q = R + gamma * np.einsum("sat,t->sa", P, V)
    taken = Q[np.arange(len(policy)), policy]
    assert np.all(taken >= Q.max(axis=1) - 1e-6), f"{name}: policy {policy} is not greedy w.r.t. its V"


def test_policy_evaluation_example():
    P = np.zeros((2, 1, 2))
    P[0, 0, 1] = P[1, 0, 1] = 1.0
    R = np.array([[1.0], [0.0]])
    np.testing.assert_allclose(m.policy_evaluation(P, R, 0.9, np.array([0, 0])), [1.0, 0.0], atol=1e-12)


def test_policy_evaluation_matches_linear_solve():
    rng = np.random.default_rng(0)
    P, R = random_mdp(rng, 6, 3)
    for _ in range(5):
        pi = rng.integers(0, 3, size=6)
        np.testing.assert_allclose(m.policy_evaluation(P, R, 0.9, pi), reference_eval(P, R, 0.9, pi), rtol=1e-10,
                                   err_msg=f"policy {pi}")


def test_gridworld_known_optimum():
    rows, cols, goal, gamma = 3, 4, (0, 3), 0.9
    P, R = gridworld(rows, cols, goal)
    dist = np.array([abs(r - goal[0]) + abs(c - goal[1]) for r in range(rows) for c in range(cols)])
    V_star = -(1 - gamma ** dist) / (1 - gamma)
    for name, fn in (("value_iteration", m.value_iteration), ("policy_iteration", m.policy_iteration)):
        V, pi = fn(P, R, gamma)
        np.testing.assert_allclose(V, V_star, atol=1e-6, err_msg=f"{name}: V* on a 3x4 grid, goal top-right")
        # following the greedy policy must reduce the distance to the goal by one at every step
        for s in range(rows * cols):
            if dist[s] == 0:
                continue
            nxt = int(P[s, pi[s]].argmax())
            assert dist[nxt] == dist[s] - 1, f"{name}: from state {s} action {pi[s]} does not move toward the goal"


def test_both_methods_agree_with_brute_force():
    rng = np.random.default_rng(1)
    for S, A in ((2, 2), (3, 2), (4, 3)):
        P, R = random_mdp(rng, S, A)
        V_bf = brute_force_optimum(P, R, 0.8)
        V_vi, pi_vi = m.value_iteration(P, R, 0.8)
        V_pi, pi_pi = m.policy_iteration(P, R, 0.8)
        np.testing.assert_allclose(V_vi, V_bf, atol=1e-7, err_msg=f"value_iteration, random MDP S={S}, A={A}")
        np.testing.assert_allclose(V_pi, V_bf, atol=1e-9, err_msg=f"policy_iteration, random MDP S={S}, A={A}")
        assert_greedy(P, R, 0.8, V_vi, pi_vi, "value_iteration")
        assert_greedy(P, R, 0.8, V_pi, pi_pi, "policy_iteration")


def test_returned_policies_achieve_the_returned_value():
    rng = np.random.default_rng(2)
    P, R = random_mdp(rng, 8, 4)
    for name, fn in (("value_iteration", m.value_iteration), ("policy_iteration", m.policy_iteration)):
        V, pi = fn(P, R, 0.95)
        assert pi.shape == (8,) and np.issubdtype(pi.dtype, np.integer), f"{name}: policy must be an int array (S,)"
        np.testing.assert_allclose(reference_eval(P, R, 0.95, pi), V, atol=1e-6,
                                   err_msg=f"{name}: evaluating the returned policy should give the returned V")
        Q = R + 0.95 * np.einsum("sat,t->sa", P, V)
        np.testing.assert_allclose(V, Q.max(axis=1), atol=1e-6, err_msg=f"{name}: V must satisfy V = max_a Q")


def test_ties_do_not_break_policy_iteration():
    # Every action is identical, so every policy is optimal: policy iteration must still stop.
    P = np.tile(np.eye(3)[:, None, :], (1, 2, 1))
    R = np.zeros((3, 2))
    V, pi = m.policy_iteration(P, R, 0.9)
    np.testing.assert_allclose(V, 0.0)
    assert pi.shape == (3,)
