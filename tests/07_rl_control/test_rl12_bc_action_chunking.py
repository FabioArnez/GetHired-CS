import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference_chunks(actions, dones, H):
    """Plain loop: walk forward from t until the horizon, the data, or the episode runs out."""
    T, A = actions.shape
    chunks, mask = torch.zeros(T, H, A, dtype=actions.dtype), torch.zeros(T, H, dtype=torch.bool)
    for t in range(T):
        for k in range(H):
            s = t + k
            if s >= T:
                break
            chunks[t, k], mask[t, k] = actions[s], True
            if dones[s]:  # s is the last step of the episode: nothing after it belongs to t's episode
                break
    return chunks, mask


def reference_ensemble(chunks, k):
    T, H, A = chunks.shape
    out = torch.zeros(T, A, dtype=chunks.dtype)
    for t in range(T):
        props = [chunks[s, t - s] for s in range(max(0, t - H + 1), t + 1)]  # oldest first
        w = [math.exp(-k * i) for i in range(len(props))]
        out[t] = sum(wi * p for wi, p in zip(w, props)) / sum(w)
    return out


def test_docstring_example_chunks():
    actions = torch.arange(5.0)[:, None]
    dones = torch.tensor([False, False, True, False, True])
    chunks, mask = m.make_action_chunks(actions, dones, 3)
    assert chunks.shape == (5, 3, 1) and mask.shape == (5, 3), f"got {tuple(chunks.shape)}, {tuple(mask.shape)}"
    want = [[0, 1, 2], [1, 2, 0], [2, 0, 0], [3, 4, 0], [4, 0, 0]]
    assert chunks[:, :, 0].tolist() == want, f"chunks {chunks[:, :, 0].tolist()} != {want}"
    T, F = True, False
    want_mask = [[T, T, T], [T, T, F], [T, F, F], [T, T, F], [T, F, F]]
    assert mask.tolist() == want_mask, f"mask {mask.tolist()} != {want_mask} (chunks must not cross dones)"
    assert mask.dtype == torch.bool


def test_chunks_match_loop_reference():
    g = torch.Generator().manual_seed(0)
    for T, H, A in ((1, 1, 2), (7, 1, 3), (20, 4, 2), (33, 8, 3)):
        actions = torch.randn(T, A, generator=g)
        dones = torch.rand(T, generator=g) < 0.2
        got_c, got_m = m.make_action_chunks(actions, dones, H)
        want_c, want_m = reference_chunks(actions, dones, H)
        assert torch.equal(got_m, want_m), f"mask differs for T={T}, H={H}, dones={dones.int().tolist()}"
        torch.testing.assert_close(got_c, want_c, msg=f"chunks differ for T={T}, H={H} (padding must be 0)")


def test_horizon_one_is_plain_bc_and_long_horizon_is_padded():
    actions = torch.randn(6, 2)
    dones = torch.tensor([False, True, False, False, False, True])
    c, mk = m.make_action_chunks(actions, dones, 1)
    torch.testing.assert_close(c[:, 0], actions)
    assert mk.all(), "horizon 1: every step is its own valid chunk"
    c, mk = m.make_action_chunks(actions, dones, 10)  # longer than any episode
    assert mk.sum(1).tolist() == [2, 1, 4, 3, 2, 1], f"valid lengths per step: {mk.sum(1).tolist()}"


def test_masked_l1_loss():
    g = torch.Generator().manual_seed(1)
    pred, target = torch.randn(5, 4, 3, generator=g), torch.randn(5, 4, 3, generator=g)
    mask = torch.rand(5, 4, generator=g) < 0.6
    want = (pred - target).abs()[mask].mean()  # mean over valid (step, dim) entries
    torch.testing.assert_close(m.masked_l1_loss(pred, target, mask), want)
    torch.testing.assert_close(m.masked_l1_loss(pred, target, torch.ones(5, 4, dtype=torch.bool)),
                               (pred - target).abs().mean(), msg="all valid: plain L1")
    got = m.masked_l1_loss(pred, target, torch.zeros(5, 4, dtype=torch.bool))
    assert torch.isfinite(got) and got.item() == 0.0, f"no valid entry must give 0, got {got}"


def test_padding_gets_no_gradient():
    pred = torch.randn(3, 4, 2, requires_grad=True)
    target = torch.randn(3, 4, 2)
    mask = torch.tensor([[True, True, False, False], [True, False, False, False], [True, True, True, True]])
    m.masked_l1_loss(pred, target, mask).backward()
    assert torch.all(pred.grad[~mask] == 0), "padded entries must not receive gradient"
    assert torch.all(pred.grad[mask] != 0)


def test_temporal_ensemble_hand_made():
    chunks = torch.tensor([[[1.0], [2.0]], [[3.0], [4.0]]])
    got = m.temporal_ensemble(chunks, k=0.0)
    torch.testing.assert_close(got, torch.tensor([[1.0], [2.5]]), msg="t=0: only chunk 0; t=1: mean(2, 3)")
    # H = 3, k = log 2: weights 1, 1/2, 1/4 from the oldest to the newest proposal
    chunks = torch.tensor([[[10.0], [20.0], [30.0]], [[11.0], [21.0], [31.0]], [[12.0], [22.0], [32.0]]])
    got = m.temporal_ensemble(chunks, k=math.log(2.0))
    want_t2 = (1 * 30.0 + 0.5 * 21.0 + 0.25 * 12.0) / 1.75  # proposals for t=2 from chunks 0, 1, 2
    want_t1 = (1 * 20.0 + 0.5 * 11.0) / 1.5
    torch.testing.assert_close(got[:, 0], torch.tensor([10.0, want_t1, want_t2]),
                               msg="w_i = exp(-k i) with i = 0 for the OLDEST contributing chunk")


def test_temporal_ensemble_matches_reference():
    g = torch.Generator().manual_seed(2)
    chunks = torch.randn(12, 4, 3, generator=g)
    for k in (0.0, 0.01, 0.5, 3.0):
        torch.testing.assert_close(m.temporal_ensemble(chunks, k), reference_ensemble(chunks, k), msg=f"k={k}")
    consistent = torch.randn(15, 3, generator=g)  # if all chunks agree, ensembling returns that trajectory
    chunks = torch.stack([torch.stack([consistent[min(t + j, 14)] for j in range(5)]) for t in range(15)])
    torch.testing.assert_close(m.temporal_ensemble(chunks, 0.2), consistent)


def test_policy_fits_the_expert():
    obs, actions, dones = m.make_expert_data(n_episodes=20, ep_len=12, gain=0.3, seed=0)
    H = 5
    policy = m.fit_chunk_policy(obs, actions, dones, horizon=H, steps=300, lr=1e-2, seed=0)
    assert isinstance(policy, m.ChunkPolicy)
    chunks, mask = m.make_action_chunks(actions, dones, H)
    with torch.no_grad():
        loss = m.masked_l1_loss(policy(obs), chunks, mask).item()
        baseline = m.masked_l1_loss(torch.zeros_like(chunks), chunks, mask).item()
        assert loss < 0.25 * baseline, f"training L1 {loss:.4f} vs {baseline:.4f} for predicting zeros"
        # the expert's future actions are a_{t+k} = -0.3 * 0.7^k * s_t: check on unseen states
        s = torch.tensor([[0.5, -0.4], [-0.8, 0.2]])
        want = torch.stack([-0.3 * 0.7**k * s for k in range(H)], dim=1)
        err = (policy(s) - want).abs().max().item()
        assert err < 0.08, f"predicted chunks deviate from the expert's by {err:.3f} on unseen states"
