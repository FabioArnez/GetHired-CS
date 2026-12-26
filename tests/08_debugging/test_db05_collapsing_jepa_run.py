import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def gen(seed):
    return torch.Generator().manual_seed(seed)


def reference_sigreg(proj, generator, knots=17, num_proj=256):
    """Epps-Pulley statistic on random unit directions, written from the definition."""
    T, B, D = proj.shape
    A = torch.randn(D, num_proj, generator=generator)
    A = A / torch.linalg.vector_norm(A, dim=0, keepdim=True)
    u = torch.linspace(0, 3, knots)
    du = 3 / (knots - 1)
    w = torch.full((knots,), 2 * du)
    w[0] = w[-1] = du
    w = w * torch.exp(-(u**2) / 2)
    x = torch.einsum("tbd,dm->tbm", proj, A)
    arg = x[..., None] * u  # (T, B, M, K)
    ecf = torch.complex(arg.cos().mean(dim=1), arg.sin().mean(dim=1))  # mean over the batch
    err = (ecf - torch.exp(-(u**2) / 2)).abs() ** 2  # (T, M, K)
    return (B * (err * w).sum(-1)).mean()


def reference_loss(encoder, predictor, obs, actions, lam, generator, num_proj=256):
    a = torch.where(torch.isnan(actions), torch.zeros_like(actions), actions)
    emb = encoder(obs)
    pred = predictor(emb[:, :-1], a[:, :-1])
    pred_loss = ((pred - emb[:, 1:]) ** 2).mean()
    sig = reference_sigreg(emb.transpose(0, 1), generator, num_proj=num_proj)
    return pred_loss + lam * sig, pred_loss, sig


def toy_batch(B=16, T=6, obs_dim=5, act_dim=2, seed=0):
    g = gen(seed)
    return torch.randn(B, T, obs_dim, generator=g), torch.randn(B, T, act_dim, generator=g)


def models(obs_dim=5, act_dim=2, D=8, seed=0):
    torch.manual_seed(seed)
    return m.Encoder(obs_dim, D), m.Predictor(D, act_dim)


# ---------------------------------------------------------------- SIGReg


def test_sigreg_matches_reference():
    for T, B, D, M in [(3, 32, 8, 64), (2, 20, 5, 256)]:
        x = torch.randn(T, B, D, generator=gen(1)) * 1.5 + 0.3
        got = m.SIGReg(num_proj=M)(x, generator=gen(7))
        want = reference_sigreg(x, gen(7), num_proj=M)
        torch.testing.assert_close(got, want, rtol=1e-4, atol=1e-5, msg=f"SIGReg on (T, B, D) = {(T, B, D)}")


def test_sigreg_is_order_one_on_gaussian_embeddings():
    x = torch.randn(8, 64, 16, generator=gen(2))  # exactly the target distribution
    val = m.SIGReg()(x, generator=gen(3)).item()
    assert val < 3.0, f"SIGReg on i.i.d. N(0, I) embeddings = {val:.2f}; expected O(1) (about 1)"


def test_sigreg_detects_collapse_across_the_batch():
    T, B, D = 8, 64, 16
    healthy = torch.randn(T, B, D, generator=gen(4))
    collapsed = torch.randn(T, 1, D, generator=gen(5)).expand(T, B, D)  # same vector for every sample
    sr = m.SIGReg()
    h, c = sr(healthy, generator=gen(6)).item(), sr(collapsed, generator=gen(6)).item()
    assert c > B / 4 and c > 20 * h, (
        f"SIGReg must react to collapse: healthy {h:.2f}, collapsed {c:.2f} (expected about B = {B} and "
        f"far above the healthy value)"
    )


def test_sigreg_detects_wrong_scale():
    x = 3.0 * torch.randn(4, 128, 8, generator=gen(8))
    val = m.SIGReg()(x, generator=gen(9)).item()
    assert val > 10.0, f"SIGReg on N(0, 9 I) embeddings = {val:.2f}; expected large"


# ---------------------------------------------------------------- the training step


def test_lewm_loss_matches_reference():
    enc, pred = models()
    obs, actions = toy_batch()
    loss, pred_loss, sig = m.lewm_loss(enc, pred, m.SIGReg(), obs, actions, lam=0.1, generator=gen(11))
    want = reference_loss(enc, pred, obs, actions, 0.1, gen(11))
    for got, w, name in zip((loss, pred_loss, sig), want, ("loss", "pred_loss", "sigreg_loss")):
        torch.testing.assert_close(
            got, w, rtol=1e-4, atol=1e-5, msg=f"{name}: got {got.item():.5f}, expected {w.item():.5f}"
        )
    torch.testing.assert_close(loss, pred_loss + 0.1 * sig, msg="loss must be pred_loss + lam * sigreg_loss")


def test_nan_actions_are_treated_as_zero():
    enc, pred = models()
    obs, actions = toy_batch()
    with_nan = actions.clone()
    with_nan[0, 1] = float("nan")
    with_nan[3, 2, 1] = float("nan")
    zeroed = torch.nan_to_num(with_nan, nan=0.0)
    loss, _, _ = m.lewm_loss(enc, pred, m.SIGReg(), obs, with_nan, lam=0.1, generator=gen(12))
    assert torch.isfinite(loss), f"loss is {loss.item()} when the batch contains NaN actions"
    want, _, _ = m.lewm_loss(enc, pred, m.SIGReg(), obs, zeroed, lam=0.1, generator=gen(12))
    torch.testing.assert_close(loss, want, msg="a NaN action must behave exactly like a zero action")
    loss.backward()
    for name, p in list(enc.named_parameters()) + list(pred.named_parameters()):
        assert p.grad is not None and torch.isfinite(p.grad).all(), f"non-finite gradient for {name}"


def test_each_prediction_uses_the_action_taken_in_the_current_state():
    # a_t (taken in state t) conditions the prediction of emb_{t+1}. The last action a_{T-1} leads
    # outside the window, so it must not influence the loss; the first action a_0 must.
    enc, pred = models()
    obs, actions = toy_batch()
    base, _, _ = m.lewm_loss(enc, pred, m.SIGReg(), obs, actions, lam=0.1, generator=gen(13))
    last = actions.clone()
    last[:, -1] += 5.0
    first = actions.clone()
    first[:, 0] += 5.0
    l_last, _, _ = m.lewm_loss(enc, pred, m.SIGReg(), obs, last, lam=0.1, generator=gen(13))
    l_first, _, _ = m.lewm_loss(enc, pred, m.SIGReg(), obs, first, lam=0.1, generator=gen(13))
    torch.testing.assert_close(l_last, base, msg="changing the LAST action must not change the loss")
    assert not torch.isclose(l_first, base), "changing the FIRST action must change the loss"


def test_gradients_reach_encoder_and_predictor():
    enc, pred = models()
    obs, actions = toy_batch()
    loss, _, _ = m.lewm_loss(enc, pred, m.SIGReg(), obs, actions, lam=0.1, generator=gen(14))
    loss.backward()
    for name, p in list(enc.named_parameters()) + list(pred.named_parameters()):
        assert p.grad is not None and p.grad.abs().sum() > 0, f"{name} gets no gradient"


def test_short_training_run_does_not_collapse():
    B, T, obs_dim, act_dim, D = 64, 8, 8, 2, 16
    g = gen(0)
    W = torch.randn(act_dim, obs_dim, generator=g)

    def batch(seed):
        g = gen(seed)
        s = torch.randn(B, obs_dim, generator=g)
        a = torch.randn(B, T, act_dim, generator=g)
        states = [s]
        for t in range(T - 1):
            s = s + 0.5 * a[:, t] @ W + 0.05 * torch.randn(B, obs_dim, generator=g)
            states.append(s)
        return torch.stack(states, dim=1), a

    enc, pred = models(obs_dim, act_dim, D)
    sr = m.SIGReg(num_proj=64)
    opt = torch.optim.Adam(list(enc.parameters()) + list(pred.parameters()), lr=1e-2)
    g = gen(1)
    for step in range(40):
        obs, actions = batch(step)
        loss, _, _ = m.lewm_loss(enc, pred, sr, obs, actions, lam=0.1, generator=g)
        opt.zero_grad()
        loss.backward()
        opt.step()
    with torch.no_grad():
        std = enc(batch(10_000)[0]).std(dim=0).mean().item()
    assert math.isfinite(std) and std > 0.5, (
        f"per-dimension std of the embeddings across the batch = {std:.3f} after 40 steps; "
        f"SIGReg should keep it near 1 (collapse drives it to 0)"
    )
