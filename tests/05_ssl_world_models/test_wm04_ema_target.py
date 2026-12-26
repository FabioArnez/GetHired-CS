import math

import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def make_online(seed=0):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(4, 8), nn.BatchNorm1d(8), nn.ReLU(), nn.Linear(8, 3))


def perturb(module, seed):
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        for p in module.parameters():
            p.add_(torch.randn(p.shape, generator=g))


def test_make_target_is_an_independent_frozen_copy():
    online = make_online()
    target = m.make_target(online)
    assert target is not online
    for (n, p), q in zip(online.named_parameters(), target.parameters()):
        assert torch.equal(p, q), f"{n}: the target starts as an exact copy"
        assert q.data_ptr() != p.data_ptr(), f"{n}: target shares storage with online (use copy.deepcopy)"
        assert not q.requires_grad, f"{n}: target parameters must have requires_grad=False"
    assert all(p.requires_grad for p in online.parameters()), "do not freeze the online network"
    perturb(online, 1)
    assert not torch.equal(next(online.parameters()), next(target.parameters())), "copy, not alias"


def test_ema_formula_exact():
    online = make_online()
    target = m.make_target(online)
    perturb(online, 2)
    before = [p.clone() for p in target.parameters()]
    online_vals = [p.clone() for p in online.parameters()]
    m.ema_update(target, online, 0.9)
    for (n, _), t0, o, t1 in zip(online.named_parameters(), before, online_vals, target.parameters()):
        torch.testing.assert_close(t1, 0.9 * t0 + 0.1 * o, msg=f"{n}: expected 0.9 * target + 0.1 * online")
    for o, o0 in zip(online.parameters(), online_vals):
        assert torch.equal(o, o0), "ema_update must not modify the online network"


def test_momentum_one_and_zero():
    online = make_online()
    target = m.make_target(online)
    perturb(online, 3)
    before = [p.clone() for p in target.parameters()]
    m.ema_update(target, online, 1.0)
    for t0, t1 in zip(before, target.parameters()):
        assert torch.equal(t0, t1), "m = 1 must leave the target parameters unchanged"
    m.ema_update(target, online, 0.0)
    for o, t in zip(online.parameters(), target.parameters()):
        torch.testing.assert_close(t, o, msg="m = 0 must copy the online parameters")


def test_buffers_are_copied():
    online = make_online()
    target = m.make_target(online)
    online.train()
    online(torch.randn(16, 4) * 3 + 2)  # updates BatchNorm running stats of the online net only
    m.ema_update(target, online, 0.99)
    for (n, ob), tb in zip(online.named_buffers(), target.buffers()):
        assert torch.equal(ob, tb), f"buffer {n} must be copied from the online network"


def test_target_never_receives_gradients():
    online = make_online()
    target = m.make_target(online)
    x = torch.randn(8, 4)
    loss = (online(x) - target(x)).pow(2).mean()
    loss.backward()
    assert all(p.grad is not None for p in online.parameters())
    assert all(p.grad is None for p in target.parameters()), "target parameters must not get gradients"
    m.ema_update(target, online, 0.5)
    for p in target.parameters():
        assert not p.requires_grad and p.grad_fn is None and p.grad is None, (
            "after ema_update the target must still be a frozen leaf (run the update under torch.no_grad())"
        )


def test_momentum_schedule():
    assert abs(m.momentum_schedule(0, 100) - 0.996) < 1e-12
    assert abs(m.momentum_schedule(50, 100) - 0.998) < 1e-12
    assert abs(m.momentum_schedule(100, 100) - 1.0) < 1e-12
    want = 1.0 - 0.004 * (math.cos(math.pi * 0.25) + 1) / 2
    assert abs(m.momentum_schedule(25, 100) - want) < 1e-12, "cosine ramp: m1 - (m1 - m0) * (cos(pi s/S) + 1) / 2"
    assert abs(m.momentum_schedule(10, 40, m0=0.9, m1=0.99) - (0.99 - 0.09 * (math.cos(math.pi / 4) + 1) / 2)) < 1e-12
    values = [m.momentum_schedule(s, 30) for s in range(31)]
    assert all(a <= b for a, b in zip(values, values[1:])), "the schedule must be non-decreasing"
