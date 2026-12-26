import math

import pytest
import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def reference_multiplier(step, warmup, total, floor):
    if step < warmup:
        return step / warmup
    progress = min((step - warmup) / (total - warmup), 1.0)
    return floor + (1 - floor) * 0.5 * (1 + math.cos(math.pi * progress))


def test_warmup_cosine_docstring_examples():
    cases = {0: 0.0, 5: 0.5, 10: 1.0, 60: 0.55, 110: 0.1, 500: 0.1}
    for step, want in cases.items():
        got = m.warmup_cosine(step, 10, 110, 0.1)
        assert abs(got - want) < 1e-12, f"warmup_cosine({step}, 10, 110, 0.1) = {got}, expected {want}"


@pytest.mark.parametrize("warmup,total,floor", [(10, 110, 0.0), (7, 50, 0.2), (0, 30, 0.0), (1, 5, 0.5)])
def test_warmup_cosine_all_steps(warmup, total, floor):
    for step in range(total + 20):
        got = m.warmup_cosine(step, warmup, total, floor)
        want = reference_multiplier(step, warmup, total, floor)
        assert abs(got - want) < 1e-12, f"step {step} (warmup={warmup}, total={total}, min_ratio={floor}): {got} != {want}"


def test_warmup_cosine_shape():
    values = [m.warmup_cosine(s, 20, 200) for s in range(201)]
    assert values[:21] == sorted(values[:21]), "warm-up must increase"
    assert values[20:] == sorted(values[20:], reverse=True), "cosine phase must decrease"
    assert values[0] == 0.0 and values[20] == 1.0 and abs(values[-1]) < 1e-12


def test_scheduler_drives_every_param_group():
    a, b = nn.Parameter(torch.zeros(1)), nn.Parameter(torch.zeros(1))
    opt = torch.optim.SGD([{"params": [a], "lr": 0.1}, {"params": [b], "lr": 1.0}], lr=0.5)
    sched = m.make_warmup_cosine_scheduler(opt, warmup_steps=4, total_steps=20, min_ratio=0.1)
    for k in range(25):
        f = reference_multiplier(k, 4, 20, 0.1)
        lrs = [g["lr"] for g in opt.param_groups]
        assert abs(lrs[0] - 0.1 * f) < 1e-12 and abs(lrs[1] - 1.0 * f) < 1e-12, (
            f"after {k} scheduler steps: lrs {lrs}, expected {[0.1 * f, 1.0 * f]}"
        )
        opt.step()
        sched.step()


def make_model_with_grads(scale):
    torch.manual_seed(0)
    model = nn.Sequential(nn.Linear(4, 6), nn.ReLU(), nn.Linear(6, 3), nn.Linear(3, 3))
    for p in model.parameters():
        p.grad = torch.randn_like(p) * scale
    model[3].bias.grad = None  # a parameter without a gradient
    return model


@pytest.mark.parametrize("norm_type", [2.0, 1.0, float("inf")])
@pytest.mark.parametrize("max_norm", [0.5, 1e6])
def test_clip_matches_torch(norm_type, max_norm):
    model = make_model_with_grads(scale=1.0)
    ref = make_model_with_grads(scale=1.0)  # identical copy (deepcopy does not copy .grad)
    got = m.clip_grad_norm(model.parameters(), max_norm, norm_type=norm_type)  # a generator!
    want = torch.nn.utils.clip_grad_norm_(ref.parameters(), max_norm, norm_type=norm_type)
    assert torch.is_tensor(got) and got.dim() == 0, "return the total norm as a 0-dim tensor"
    torch.testing.assert_close(got, want, msg=f"total norm (norm_type={norm_type})")
    for (name, p), q in zip(model.named_parameters(), ref.parameters()):
        if q.grad is None:
            assert p.grad is None, f"{name}: a missing gradient must stay None"
            continue
        torch.testing.assert_close(p.grad, q.grad, msg=f"{name}.grad after clipping (max_norm={max_norm})")


def test_clip_example_and_direction():
    a, b = nn.Parameter(torch.zeros(2)), nn.Parameter(torch.zeros(2))
    a.grad, b.grad = torch.tensor([3.0, 0.0]), torch.tensor([0.0, 4.0])
    total = m.clip_grad_norm([a, b], 1.0)
    torch.testing.assert_close(total, torch.tensor(5.0), msg="the norm is GLOBAL: sqrt(3^2 + 4^2) = 5")
    torch.testing.assert_close(a.grad, torch.tensor([0.6, 0.0]), atol=1e-5, rtol=0)
    torch.testing.assert_close(b.grad, torch.tensor([0.0, 0.8]), atol=1e-5, rtol=0)


def test_clip_does_not_touch_small_gradients():
    model = make_model_with_grads(scale=1e-3)
    before = [None if p.grad is None else p.grad.clone() for p in model.parameters()]
    m.clip_grad_norm(model.parameters(), 1.0)
    for p, g in zip(model.parameters(), before):
        if g is not None:
            assert torch.equal(p.grad, g), "gradients below max_norm must be left exactly unchanged"


def test_clip_single_tensor_and_no_grads():
    p = nn.Parameter(torch.zeros(3))
    p.grad = torch.tensor([0.0, 6.0, 8.0])
    torch.testing.assert_close(m.clip_grad_norm(p, 5.0), torch.tensor(10.0))
    torch.testing.assert_close(p.grad, torch.tensor([0.0, 3.0, 4.0]), atol=1e-5, rtol=0)
    q = nn.Parameter(torch.zeros(3))
    torch.testing.assert_close(m.clip_grad_norm([q], 1.0), torch.tensor(0.0), msg="no gradients: total norm 0")
