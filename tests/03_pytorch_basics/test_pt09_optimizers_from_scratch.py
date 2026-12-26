import copy

import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

TOL = dict(rtol=1e-9, atol=1e-12)


def make_model():
    torch.manual_seed(0)
    return nn.Sequential(nn.Linear(3, 8), nn.Tanh(), nn.Linear(8, 2)).double()


def data():
    g = torch.Generator().manual_seed(1)
    return torch.randn(16, 3, generator=g, dtype=torch.float64), torch.randn(16, 2, generator=g, dtype=torch.float64)


def compare(make_mine, make_ref, steps=10, groups=None):
    """Run both optimisers on identical copies of a model; compare parameters after every step."""
    model = make_model()
    ref_model = copy.deepcopy(model)
    if groups is None:
        mine, ref = make_mine(model.parameters()), make_ref(ref_model.parameters())
    else:
        mine, ref = make_mine(groups(model)), make_ref(groups(ref_model))
    x, y = data()
    for step in range(steps):
        for mdl, opt in ((model, mine), (ref_model, ref)):
            opt.zero_grad()
            F.mse_loss(mdl(x), y).backward()
            opt.step()
        for (name, p), q in zip(model.named_parameters(), ref_model.parameters()):
            torch.testing.assert_close(p, q, **TOL, msg=f"after step {step + 1}: parameter {name} differs")


@pytest.mark.parametrize("momentum,wd", [(0.0, 0.0), (0.9, 0.0), (0.9, 0.05), (0.5, 0.1)])
def test_sgd_matches_torch(momentum, wd):
    compare(
        lambda ps: m.SGDMomentum(ps, lr=0.1, momentum=momentum, weight_decay=wd),
        lambda ps: torch.optim.SGD(ps, lr=0.1, momentum=momentum, weight_decay=wd),
    )


@pytest.mark.parametrize("lr,betas,wd", [(1e-3, (0.9, 0.999), 0.0), (1e-2, (0.8, 0.99), 0.0), (1e-2, (0.9, 0.999), 0.1)])
def test_adam_matches_torch(lr, betas, wd):
    compare(
        lambda ps: m.Adam(ps, lr=lr, betas=betas, weight_decay=wd),
        lambda ps: torch.optim.Adam(ps, lr=lr, betas=betas, weight_decay=wd),
    )


@pytest.mark.parametrize("lr,wd", [(1e-2, 0.1), (3e-2, 0.5), (1e-3, 0.0)])
def test_adamw_matches_torch(lr, wd):
    compare(
        lambda ps: m.AdamW(ps, lr=lr, weight_decay=wd),
        lambda ps: torch.optim.AdamW(ps, lr=lr, weight_decay=wd),
    )


def test_adamw_default_weight_decay():
    compare(lambda ps: m.AdamW(ps, lr=1e-2), lambda ps: torch.optim.AdamW(ps, lr=1e-2), steps=5)


def test_param_groups_have_their_own_hyperparameters():
    def groups(model):
        return [
            {"params": model[0].parameters(), "lr": 0.05, "weight_decay": 0.2},
            {"params": model[2].parameters()},  # uses the defaults
        ]

    compare(
        lambda gs: m.AdamW(gs, lr=1e-2, weight_decay=0.01),
        lambda gs: torch.optim.AdamW(gs, lr=1e-2, weight_decay=0.01),
        groups=groups,
    )
    compare(
        lambda gs: m.SGDMomentum(gs, lr=0.1, momentum=0.9),
        lambda gs: torch.optim.SGD(gs, lr=0.1, momentum=0.9),
        groups=groups,
    )


@pytest.mark.parametrize("cls", ["SGDMomentum", "Adam", "AdamW"])
def test_params_without_grad_are_skipped(cls):
    used = nn.Parameter(torch.ones(3))
    unused = nn.Parameter(torch.full((3,), 2.0))
    opt = getattr(m, cls)([used, unused], lr=0.1, weight_decay=0.1)
    (used * torch.tensor([1.0, 2.0, 3.0])).sum().backward()
    assert unused.grad is None
    opt.step()
    assert torch.equal(unused.detach(), torch.full((3,), 2.0)), "a parameter with grad None must not change (not even decay)"
    assert not torch.equal(used.detach(), torch.ones(3)), "the parameter with a gradient must be updated"


def test_closure_is_called_and_returned():
    model = make_model()
    x, y = data()
    opt = m.Adam(model.parameters(), lr=1e-2)
    calls = []

    def closure():
        opt.zero_grad()
        loss = F.mse_loss(model(x), y)
        loss.backward()
        calls.append(loss.item())
        return loss

    out = opt.step(closure)
    assert len(calls) == 1, "step(closure) must call the closure exactly once"
    assert out is not None, "step(closure) must return the closure's loss"
    got = out.detach().item() if torch.is_tensor(out) else float(out)
    assert abs(got - calls[0]) < 1e-12, "step(closure) must return the closure's loss"
    assert m.Adam(model.parameters()).step() is None, "without a closure, step() returns None"


def test_decoupled_vs_coupled_weight_decay_on_zero_gradient():
    p = nn.Parameter(torch.tensor([10.0, -0.01], dtype=torch.float64))
    p.grad = torch.zeros(2, dtype=torch.float64)
    m.AdamW([p], lr=0.1, weight_decay=0.5).step()
    torch.testing.assert_close(
        p.detach(), torch.tensor([9.5, -0.0095], dtype=torch.float64), msg="AdamW: p *= (1 - lr * wd)"
    )

    q = nn.Parameter(torch.tensor([10.0, -0.01], dtype=torch.float64))
    q.grad = torch.zeros(2, dtype=torch.float64)
    m.Adam([q], lr=0.1, weight_decay=0.5).step()
    # coupled L2: first step moves every weight by ~lr towards 0, whatever its size
    torch.testing.assert_close(q.detach(), torch.tensor([9.9, 0.09], dtype=torch.float64), rtol=1e-6, atol=1e-6)
