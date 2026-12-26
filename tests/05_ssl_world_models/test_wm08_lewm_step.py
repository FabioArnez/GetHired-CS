import copy

import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)

OBS, D, A = 5, 4, 2


class ToyPredictor(nn.Module):
    """Per-time-step residual predictor: z_{t+n} ~ z_t + Linear([z_t, a_t])."""

    def __init__(self):
        super().__init__()
        self.lin = nn.Linear(D + A, D)
        self.seen = None

    def forward(self, ctx, act):
        self.seen = (ctx.detach().clone(), act.detach().clone())
        return ctx + self.lin(torch.cat([ctx, act], dim=-1))


class SpySigReg:
    """Deterministic stand-in for SIGReg that records its input."""

    def __init__(self):
        self.seen = None

    def __call__(self, proj):
        self.seen = proj.detach().clone()
        return proj.pow(2).mean() + proj.mean(dim=1).pow(2).sum()


def make(seed=0, B=6, history=3, n_preds=1):
    torch.manual_seed(seed)
    enc = nn.Sequential(nn.Linear(OBS, 16), nn.Tanh(), nn.Linear(16, D))
    pred = ToyPredictor()
    g = torch.Generator().manual_seed(seed)
    T = history + n_preds
    frames = torch.randn(B, T, OBS, generator=g)
    actions = torch.randn(B, T, A, generator=g)
    return enc, pred, frames, actions


def reference(enc, pred, frames, actions, history, n_preds, lam, sig_fn, detach_target=False):
    actions = torch.where(torch.isnan(actions), torch.zeros_like(actions), actions)
    emb = enc(frames)
    tgt = emb[:, n_preds:]
    if detach_target:
        tgt = tgt.detach()
    p = pred(emb[:, :history], actions[:, :history])
    pl = ((p - tgt) ** 2).mean()
    s = sig_fn(emb.transpose(0, 1))
    return pl + lam * s, pl, s


def test_values_and_loss_composition():
    for history, n_preds in [(3, 1), (3, 2), (2, 2)]:
        enc, pred, frames, actions = make(1, history=history, n_preds=n_preds)
        out = m.lewm_loss(enc, pred, frames, actions, history, n_preds, lam=0.3, sigreg_fn=SpySigReg())
        assert isinstance(out, tuple) and len(out) == 3, "return (total, pred_loss, sigreg_term)"
        total, pl, s = out
        assert total.shape == () and pl.shape == () and s.shape == ()
        want = reference(enc, pred, frames, actions, history, n_preds, 0.3, SpySigReg())
        for name, a, b in zip(["total", "pred_loss", "sigreg_term"], (total, pl, s), want):
            torch.testing.assert_close(a, b, msg=f"history={history}, n_preds={n_preds}: wrong {name} "
                                               "(ctx = emb[:, :history], tgt = emb[:, n_preds:])")


def test_sigreg_gets_time_major_embeddings():
    enc, pred, frames, actions = make(2, B=7, history=3, n_preds=1)
    spy = SpySigReg()
    m.lewm_loss(enc, pred, frames, actions, 3, 1, sigreg_fn=spy)
    assert spy.seen is not None, "call sigreg_fn"
    assert spy.seen.shape == (4, 7, D), f"SIGReg must receive (T, B, D) = (4, 7, {D}), got {tuple(spy.seen.shape)}"
    torch.testing.assert_close(spy.seen, enc(frames).transpose(0, 1).detach(),
                               msg="SIGReg must see ALL T embeddings: emb.transpose(0, 1)")


def test_predictor_inputs():
    enc, pred, frames, actions = make(3, history=3, n_preds=2)
    m.lewm_loss(enc, pred, frames, actions, 3, 2, sigreg_fn=SpySigReg())
    ctx, act = pred.seen
    torch.testing.assert_close(ctx, enc(frames)[:, :3].detach(), msg="predictor context must be emb[:, :history]")
    torch.testing.assert_close(act, actions[:, :3], msg="predictor actions must be actions[:, :history]")


def test_lambda_zero_is_prediction_loss():
    enc, pred, frames, actions = make(4)
    total, pl, _ = m.lewm_loss(enc, pred, frames, actions, 3, 1, lam=0.0, sigreg_fn=SpySigReg())
    torch.testing.assert_close(total, pl)


def test_nan_actions_are_zeroed_without_touching_the_input():
    enc, pred, frames, actions = make(5)
    actions[0, 1, 0] = float("nan")
    actions[3, 0, :] = float("nan")
    actions[2, 3, 1] = float("nan")  # last step: not used by the predictor, still must not break anything
    original = actions.clone()
    total, pl, _ = m.lewm_loss(enc, pred, frames, actions, 3, 1, sigreg_fn=SpySigReg())
    assert torch.isfinite(total), "NaN actions must be replaced by 0 before use"
    assert torch.equal(torch.isnan(actions), torch.isnan(original)), "do not modify the caller's actions in place"
    clean = torch.nan_to_num(original, nan=0.0)
    torch.testing.assert_close(pl, m.lewm_loss(enc, pred, frames, clean, 3, 1, sigreg_fn=SpySigReg())[1])


def encoder_grads(enc, loss):
    enc.zero_grad()
    loss.backward()
    return torch.cat([p.grad.flatten() for p in enc.parameters()])


def test_prediction_gradient_flows_through_context_and_target():
    enc, pred, frames, actions = make(6)
    got = encoder_grads(enc, m.lewm_loss(enc, pred, frames, actions, 3, 1, lam=0.0, sigreg_fn=SpySigReg())[0])
    e2, p2 = copy.deepcopy(enc), copy.deepcopy(pred)
    want = encoder_grads(e2, reference(e2, p2, frames, actions, 3, 1, 0.0, SpySigReg())[0])
    e3, p3 = copy.deepcopy(enc), copy.deepcopy(pred)
    detached = encoder_grads(e3, reference(e3, p3, frames, actions, 3, 1, 0.0, SpySigReg(), detach_target=True)[0])
    assert not torch.allclose(want, detached), "sanity: detaching the target must change the gradient"
    assert not torch.allclose(got, detached, atol=1e-6), (
        "your encoder gradient equals the DETACHED-target gradient: LeWM does not stop gradients on tgt"
    )
    torch.testing.assert_close(got, want, msg="encoder gradient must include the paths through ctx AND tgt")


def run_training(lam, steps=80):
    torch.manual_seed(0)
    enc = nn.Sequential(nn.Linear(OBS, 32), nn.Tanh(), nn.Linear(32, D))
    pred = ToyPredictor()
    opt = torch.optim.Adam(list(enc.parameters()) + list(pred.parameters()), lr=2e-2)
    g = torch.Generator().manual_seed(0)
    mix = torch.randn(OBS, A, generator=g) * 0.5
    for _ in range(steps):
        x = [torch.randn(32, OBS, generator=g)]
        a = torch.randn(32, 4, A, generator=g)
        for t in range(3):
            x.append(x[-1] + a[:, t] @ mix.T)  # known linear dynamics in observation space
        frames = torch.stack(x, dim=1)
        total, _, _ = m.lewm_loss(enc, pred, frames, a, 3, 1, lam=lam,
                                  sigreg_fn=lambda p: m.sigreg(p, num_proj=64))  # the given SIGReg
        opt.zero_grad()
        total.backward()
        opt.step()
    with torch.no_grad():
        return enc(frames).std(dim=0).mean().item()


def test_sigreg_prevents_collapse_that_happens_without_it():
    std_without = run_training(lam=0.0)
    std_with = run_training(lam=0.09)
    # initial per-dimension std is about 0.2
    assert std_without < 0.15, f"sanity: with lam = 0 and no stop-gradient the embeddings shrink (std {std_without:.3f})"
    assert std_with > 0.5, f"with SIGReg (lam = 0.09) the embeddings should spread towards std 1, got {std_with:.3f}"
