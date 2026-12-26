import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def test_epsilon_greedy_breaks_ties_at_random():
    rng = np.random.default_rng(0)
    q = np.array([0.0, 5.0, 5.0, 1.0])
    picks = np.array([m.epsilon_greedy(q, 0.0, rng) for _ in range(400)])
    assert set(picks.tolist()) <= {1, 2}, f"epsilon = 0 must pick a maximiser (1 or 2), got {set(picks.tolist())}"
    frac = np.mean(picks == 1)
    assert 0.35 < frac < 0.65, f"ties must be broken uniformly at random; action 1 chosen {frac:.0%} of the time"


def test_epsilon_greedy_exploration_rates():
    rng = np.random.default_rng(1)
    q = np.array([0.0, 0.0, 3.0, 0.0])
    picks = np.array([m.epsilon_greedy(q, 1.0, rng) for _ in range(4000)])
    freqs = np.bincount(picks, minlength=4) / len(picks)
    np.testing.assert_allclose(freqs, 0.25, atol=0.04, err_msg="epsilon = 1 must be uniform over the 4 actions")
    picks = np.array([m.epsilon_greedy(q, 0.2, rng) for _ in range(4000)])
    greedy = np.mean(picks == 2)
    # greedy with prob 1 - eps, plus eps / A when exploration happens to pick it: 0.8 + 0.05 = 0.85
    assert abs(greedy - 0.85) < 0.03, f"epsilon = 0.2, 4 actions: expected the greedy action ~85%, got {greedy:.1%}"


def test_q_update_terminal_and_nonterminal():
    Q = np.zeros((2, 2))
    td = m.q_update(Q, 0, 1, r=-1.0, s_next=1, done=True, alpha=0.5, gamma=0.9)
    assert np.isclose(td, -1.0), f"TD error for a terminal step with r = -1 and Q = 0 is -1, got {td}"
    np.testing.assert_allclose(Q, [[0.0, -0.5], [0.0, 0.0]], err_msg="Q must be updated in place")

    Q = np.array([[1.0, 2.0], [4.0, 10.0]])
    td = m.q_update(Q, 0, 0, r=1.0, s_next=1, done=False, alpha=0.1, gamma=0.5)
    # target = 1 + 0.5 * max(4, 10) = 6, td = 6 - 1 = 5, Q[0, 0] = 1 + 0.1 * 5 = 1.5
    assert np.isclose(td, 5.0), f"expected TD error 5.0 (target uses max_a' Q[s_next, a']), got {td}"
    np.testing.assert_allclose(Q, [[1.5, 2.0], [4.0, 10.0]])

    Q = np.array([[1.0, 2.0], [4.0, 10.0]])
    m.q_update(Q, 0, 0, r=1.0, s_next=1, done=True, alpha=0.1, gamma=0.5)
    np.testing.assert_allclose(Q[0, 0], 1.0, err_msg="done=True: no bootstrap, target = r = 1, so Q stays 1.0")


def test_learns_the_optimal_path_along_the_cliff():
    for (rows, cols), seed in (((4, 6), 0), ((3, 5), 1), ((4, 8), 2)):
        env = m.CliffWorld(rows, cols)
        Q = m.q_learning(env, n_episodes=300, alpha=0.5, gamma=1.0, epsilon=0.1, rng=np.random.default_rng(seed))
        assert Q.shape == (env.n_states, env.n_actions), f"Q must be (n_states, n_actions), got {Q.shape}"
        path = m.greedy_path(env, Q)
        assert path[-1] == env.goal, f"{rows}x{cols}: the greedy policy does not reach the goal: {path}"
        assert not set(path) & env.cliff, f"{rows}x{cols}: the greedy path falls off the cliff: {path}"
        assert len(path) - 1 == cols + 1, (
            f"{rows}x{cols}: optimal path is up, right x {cols - 1}, down ({cols + 1} moves); got {len(path) - 1}: {path}"
        )
        np.testing.assert_allclose(Q[env.start].max(), -(cols + 1), atol=0.1,
                                   err_msg="max_a Q(start, a) should reach the optimal return")


def test_terminal_states_are_never_updated():
    env = m.CliffWorld(4, 6)
    Q = m.q_learning(env, n_episodes=100, alpha=0.5, gamma=1.0, epsilon=0.2, rng=np.random.default_rng(3))
    terminal = sorted(env.cliff | {env.goal})
    assert np.all(Q[terminal] == 0.0), "the episode must stop at done: cliff/goal states should never be updated"


def test_seeded_runs_are_reproducible():
    Q1 = m.q_learning(m.CliffWorld(4, 6), 50, 0.5, 1.0, 0.1, np.random.default_rng(7))
    Q2 = m.q_learning(m.CliffWorld(4, 6), 50, 0.5, 1.0, 0.1, np.random.default_rng(7))
    np.testing.assert_array_equal(Q1, Q2, err_msg="use only the given rng for randomness")


class EndlessLoop:
    """One state, one action, reward 1 forever: only the time limit ends an episode."""

    n_states, n_actions = 1, 1

    def reset(self):
        self.t = 0
        return 0

    def step(self, action):
        self.t += 1
        assert self.t <= 1000, "episode never stopped: respect max_steps"
        return 0, 1.0, False


def test_time_limit_is_not_terminal():
    Q = m.q_learning(EndlessLoop(), n_episodes=200, alpha=0.5, gamma=0.5, epsilon=0.0,
                     rng=np.random.default_rng(0), max_steps=5)
    # true value 1 / (1 - 0.5) = 2; treating the time-limit cut as terminal would pull it below 2
    np.testing.assert_allclose(Q[0, 0], 2.0, atol=1e-6,
                               err_msg="a max_steps cut must still bootstrap (it is not a terminal state)")
