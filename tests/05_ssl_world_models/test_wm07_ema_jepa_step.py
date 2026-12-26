import copy

import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

B, N, D_IN, DIM, NC, NT = 4, 12, 6, 16, 7, 5


def setup(seed=0, freeze_target=True, lr=0.1):
    torch.manual_seed(seed)
    enc = m.TokenEncoder(D_IN, DIM, N)
    pred = m.TokenPredictor(DIM, N)
    tgt = copy.deepcopy(enc)
    if freeze_target:
        tgt.requires_grad_(False)
    opt = torch.optim.SGD(list(enc.parameters()) + list(pred.parameters()), lr=lr)
    g = torch.Generator().manual_seed(seed)
    batch = torch.randn(B, N, D_IN, generator=g)
    perm = torch.argsort(torch.rand(B, N, generator=g), dim=1)
    ctx_idx, tgt_idx = perm[:, :NC], perm[:, NC : NC + NT]
    # make the target encoder differ from the online one, as it would mid-training
    with torch.no_grad():
        for p in tgt.parameters():
            p.add_(0.05 * torch.randn(p.shape, generator=g))
    return enc, tgt, pred, opt, batch, ctx_idx, tgt_idx


def expected_loss(enc, tgt, pred, batch, ctx_idx, tgt_idx):
    enc, tgt, pred = copy.deepcopy(enc), copy.deepcopy(tgt), copy.deepcopy(pred)
    ctx_tokens = torch.stack([batch[b, ctx_idx[b]] for b in range(B)])
    z = enc(ctx_tokens, ctx_idx)
    p = pred(z, ctx_idx, tgt_idx)
    with torch.no_grad():
        h = tgt(batch, torch.arange(N).repeat(B, 1))
        h = F.layer_norm(h, (DIM,))
        h = torch.stack([h[b, tgt_idx[b]] for b in range(B)])
    loss = (p - h).abs().mean()
    loss.backward()
    return loss.item(), {n: q.grad.clone() for n, q in enc.named_parameters()}


def test_loss_value_matches_reference():
    enc, tgt, pred, opt, batch, ctx_idx, tgt_idx = setup()
    want, _ = expected_loss(enc, tgt, pred, batch, ctx_idx, tgt_idx)
    got = m.train_step(batch, enc, tgt, pred, opt, 0.99, ctx_idx, tgt_idx)
    assert isinstance(got, float), "return loss.item() (a Python float)"
    assert abs(got - want) < 1e-5, (
        f"loss {got:.6f}, expected {want:.6f}: context tokens -> encoder -> predictor at target positions; "
        "targets = layer_norm(target_encoder(ALL tokens)) gathered at target_idx; L1 (mean absolute error)"
    )


def test_ema_is_applied_after_the_optimizer_step():
    enc, tgt, pred, opt, batch, ctx_idx, tgt_idx = setup(1)
    mom = 0.9
    t0 = [p.clone() for p in tgt.parameters()]
    o0 = [p.clone() for p in enc.parameters()]
    m.train_step(batch, enc, tgt, pred, opt, mom, ctx_idx, tgt_idx)
    o1 = [p.detach().clone() for p in enc.parameters()]
    assert any(not torch.equal(a, b) for a, b in zip(o0, o1)), "the online encoder must be updated by optimizer.step()"
    for (name, _), a, b, t in zip(enc.named_parameters(), t0, o1, tgt.parameters()):
        torch.testing.assert_close(
            t, mom * a + (1 - mom) * b, atol=1e-6, rtol=1e-5,
            msg=f"{name}: target must equal m * target_before + (1 - m) * encoder_AFTER_step",
        )


def test_momentum_one_freezes_target():
    enc, tgt, pred, opt, batch, ctx_idx, tgt_idx = setup(2)
    t0 = [p.clone() for p in tgt.parameters()]
    m.train_step(batch, enc, tgt, pred, opt, 1.0, ctx_idx, tgt_idx)
    assert all(torch.equal(a, b) for a, b in zip(t0, tgt.parameters())), "momentum 1.0 leaves the target unchanged"


def test_gradients_online_only_and_not_accumulated():
    enc, tgt, pred, opt, batch, ctx_idx, tgt_idx = setup(3, freeze_target=False)
    m.train_step(batch, enc, tgt, pred, opt, 0.99, ctx_idx, tgt_idx)
    for n, p in tgt.named_parameters():
        assert p.grad is None, f"target_encoder.{n} received a gradient: compute the targets under torch.no_grad()"
    for n, p in list(enc.named_parameters()) + list(pred.named_parameters()):
        assert p.grad is not None, f"{n} has no gradient after the step (order: zero_grad, backward, step)"
    # second step: gradients must be those of the second loss only (zero_grad before backward)
    _, want = expected_loss(enc, tgt, pred, batch, ctx_idx, tgt_idx)
    m.train_step(batch, enc, tgt, pred, opt, 0.99, ctx_idx, tgt_idx)
    for n, p in enc.named_parameters():
        torch.testing.assert_close(p.grad, want[n], atol=1e-6, rtol=1e-4,
                                   msg=f"encoder.{n}: gradient accumulated across steps? call optimizer.zero_grad()")


def test_loss_decreases_on_toy_data():
    enc, tgt, pred, opt, batch, ctx_idx, tgt_idx = setup(4, lr=0.1)
    losses = [m.train_step(batch, enc, tgt, pred, opt, 0.99, ctx_idx, tgt_idx) for _ in range(60)]
    assert all(torch.isfinite(torch.tensor(losses))), "loss must stay finite"
    assert sum(losses[-5:]) / 5 < 0.8 * losses[0], f"loss should drop on a fixed batch: {losses[0]:.3f} -> {losses[-1]:.3f}"
