import numpy as np
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

KEYS = {"obs", "actions", "rewards", "next_obs", "dones"}


def fill(buf, n, obs_dim=2, start=0):
    """Transition i: obs = [i, i, ...], next_obs = obs + 1, action = i % 3, reward = i, done = i % 2."""
    for i in range(start, start + n):
        buf.add(np.full(obs_dim, i, dtype=np.float32), i % 3, float(i), np.full(obs_dim, i + 1, dtype=np.float32), i % 2 == 1)


def test_buffer_is_preallocated():
    buf = m.ReplayBuffer(capacity=6, obs_dim=3)
    assert len(buf) == 0
    shapes = {"obs": (6, 3), "actions": (6,), "rewards": (6,), "next_obs": (6, 3), "dones": (6,)}
    for name, shape in shapes.items():
        arr = getattr(buf, name)
        assert isinstance(arr, np.ndarray) and arr.shape == shape, f"buf.{name} must be a preallocated array {shape}"
    assert buf.actions.dtype == np.int64 and buf.obs.dtype == np.float32
    before = buf.obs
    fill(buf, 10, obs_dim=3)
    assert buf.obs is before, "add must write into the preallocated arrays, not reallocate them"


def test_len_and_wrap_around_overwrites_oldest():
    buf = m.ReplayBuffer(capacity=5, obs_dim=2)
    fill(buf, 3)
    assert len(buf) == 3, f"after 3 adds len should be 3, got {len(buf)}"
    fill(buf, 5, start=3)  # transitions 3..7: 8 adds in total
    assert len(buf) == 5, f"len must be capped at capacity 5, got {len(buf)}"
    assert sorted(buf.rewards.tolist()) == [3.0, 4.0, 5.0, 6.0, 7.0], (
        f"after 8 adds into capacity 5 the stored transitions should be 3..7, got rewards {buf.rewards.tolist()}"
    )


def test_sample_rows_are_aligned_and_from_stored_transitions():
    buf = m.ReplayBuffer(capacity=5, obs_dim=2)
    fill(buf, 8)  # transitions 3..7 remain
    batch = buf.sample(256, np.random.default_rng(0))
    assert set(batch) == KEYS, f"sample must return keys {sorted(KEYS)}, got {sorted(batch)}"
    assert batch["obs"].shape == (256, 2) and batch["actions"].shape == (256,)
    r = batch["rewards"]
    assert set(r.tolist()) <= {3.0, 4.0, 5.0, 6.0, 7.0}, "sampled an overwritten or never-written slot"
    np.testing.assert_array_equal(batch["obs"][:, 0], r, err_msg="row i of obs and rewards must be one transition")
    np.testing.assert_array_equal(batch["next_obs"], batch["obs"] + 1)
    np.testing.assert_array_equal(batch["actions"], r.astype(np.int64) % 3)
    np.testing.assert_array_equal(batch["dones"], (r.astype(np.int64) % 2).astype(np.float32))


def test_sample_only_from_filled_part_uniformly():
    buf = m.ReplayBuffer(capacity=100, obs_dim=2)
    fill(buf, 4)
    r = buf.sample(4000, np.random.default_rng(1))["rewards"]
    assert set(r.tolist()) == {0.0, 1.0, 2.0, 3.0}, "sample from the 4 stored transitions only (not the empty zeros)"
    freqs = np.bincount(r.astype(int), minlength=4) / len(r)
    np.testing.assert_allclose(freqs, 0.25, atol=0.04, err_msg="sampling should be uniform over stored transitions")


def test_sample_is_reproducible_with_the_given_rng():
    buf = m.ReplayBuffer(capacity=50, obs_dim=2)
    fill(buf, 50)
    a = buf.sample(16, np.random.default_rng(3))["rewards"]
    b = buf.sample(16, np.random.default_rng(3))["rewards"]
    np.testing.assert_array_equal(a, b, err_msg="use the rng argument for sampling")


def test_td_targets_example():
    r, d = torch.tensor([0.0]), torch.tensor([0.0])
    online, target = torch.tensor([[1.0, 5.0]]), torch.tensor([[3.0, 2.0]])
    torch.testing.assert_close(m.td_targets(r, d, online, target, 1.0, double=False), torch.tensor([3.0]),
                               msg="plain DQN: max of the TARGET network")
    torch.testing.assert_close(m.td_targets(r, d, online, target, 1.0, double=True), torch.tensor([2.0]),
                               msg="double DQN: argmax of the ONLINE network (action 1), value from the target network")


def test_td_targets_match_loop_and_stop_at_terminals():
    g = torch.Generator().manual_seed(0)
    B, A, gamma = 32, 4, 0.9
    r = torch.randn(B, generator=g)
    d = (torch.rand(B, generator=g) < 0.3).float()
    online = torch.randn(B, A, generator=g, requires_grad=True)
    target = torch.randn(B, A, generator=g, requires_grad=True)
    for double in (False, True):
        y = m.td_targets(r, d, online, target, gamma, double=double)
        assert y.shape == (B,), f"targets must be (B,), got {tuple(y.shape)}"
        assert not y.requires_grad, "targets must not carry gradient (compute them under torch.no_grad())"
        for i in range(B):
            a = int(online[i].argmax()) if double else int(target[i].argmax())
            want = r[i] + (0.0 if d[i] else gamma * target[i, a].item())
            assert abs(y[i].item() - want) < 1e-5, f"double={double}, row {i} (done={bool(d[i])}): {y[i].item()} != {want}"


def test_huber_loss_matches_pytorch():
    g = torch.Generator().manual_seed(1)
    pred, target = torch.randn(50, generator=g) * 3, torch.randn(50, generator=g)
    for delta in (0.5, 1.0, 2.0):
        torch.testing.assert_close(m.huber_loss(pred, target, delta), F.huber_loss(pred, target, delta=delta),
                                   msg=f"delta={delta}")
    torch.testing.assert_close(m.huber_loss(torch.tensor([0.5, 3.0]), torch.zeros(2)), torch.tensor(1.3125))


def test_dqn_loss_gathers_taken_actions():
    g = torch.Generator().manual_seed(2)
    q = torch.randn(8, 3, generator=g, requires_grad=True)
    actions = torch.tensor([0, 2, 1, 1, 0, 2, 2, 0])
    y = torch.randn(8, generator=g, requires_grad=True)
    loss = m.dqn_loss(q, actions, y)
    q_taken = q[torch.arange(8), actions]
    torch.testing.assert_close(loss, F.huber_loss(q_taken, y.detach()))
    loss.backward()
    untouched = torch.ones(8, 3, dtype=torch.bool)
    untouched[torch.arange(8), actions] = False
    assert torch.all(q.grad[untouched] == 0), "only Q(s, a) of the taken actions may receive gradient"
    assert y.grad is None or torch.all(y.grad == 0), "targets are constants: detach them"
