import copy

import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def _model_and_data(seed=0):
    torch.manual_seed(seed)
    g = torch.Generator().manual_seed(seed)
    model = nn.Sequential(nn.Linear(4, 8), nn.ReLU(), nn.Linear(8, 3))
    x = torch.randn(16, 4, generator=g) * 3
    y = torch.randint(0, 3, (16,), generator=g)
    return model, x, y


def _reference_step(model, x, y, lr, max_norm):
    opt = torch.optim.SGD(model.parameters(), lr=lr)
    opt.zero_grad()
    F.cross_entropy(model(x), y).backward()
    nn.utils.clip_grad_norm_(model.parameters(), max_norm)
    opt.step()


def _assert_params_close(a, b, msg):
    for pa, pb in zip(a.parameters(), b.parameters()):
        torch.testing.assert_close(pa, pb, rtol=1e-4, atol=1e-6, msg=lambda s: f"{msg}\n{s}")


# ---- rms_norm ----------------------------------------------------------------------------------
def _ref_rms(x, w, eps=1e-6):
    xf = x.float()
    return (xf * torch.rsqrt(xf.pow(2).mean(-1, keepdim=True) + eps) * w).to(x.dtype)


@pytest.mark.parametrize("dtype", [torch.float16, torch.bfloat16])
@pytest.mark.parametrize("magnitude", [1.0, 300.0, 1e-4])
def test_rms_norm_matches_fp32_reference(dtype, magnitude):
    g = torch.Generator().manual_seed(1)
    x = (torch.randn(5, 32, generator=g) * magnitude).to(dtype)
    w = torch.rand(32, generator=g) + 0.5
    out = m.rms_norm(x, w)
    assert out.dtype == dtype, f"output dtype {out.dtype}, expected {dtype}"
    torch.testing.assert_close(out.float(), _ref_rms(x, w).float(), rtol=2e-2, atol=1e-3,
                               msg=lambda s: f"rms_norm on {dtype} input of scale {magnitude}: {s}")


def test_rms_norm_large_activations_are_not_zeroed():
    x = torch.full((2, 8), 400.0, dtype=torch.float16)
    out = m.rms_norm(x, torch.ones(8)).float()
    assert torch.isfinite(out).all() and (out.abs() > 0.5).all(), f"got {out[0]}, expected about 1.0"


def test_rms_norm_zero_row_is_zero_not_nan():
    x = torch.zeros(2, 8, dtype=torch.float16)
    out = m.rms_norm(x, torch.ones(8), eps=1e-8)
    assert torch.isfinite(out).all() and (out == 0).all(), f"all-zero row gave {out[0]}"


def test_rms_norm_respects_eps_value():
    x = torch.full((1, 4), 1e-3, dtype=torch.float16)
    out = m.rms_norm(x, torch.ones(4), eps=1e-4).float()
    want = _ref_rms(x, torch.ones(4), 1e-4).float()
    torch.testing.assert_close(out, want, rtol=2e-2, atol=1e-4)


# ---- train_step --------------------------------------------------------------------------------
@pytest.mark.parametrize("scale", [1.0, 1024.0, 65536.0])
@pytest.mark.parametrize("max_norm", [0.05, 1e6])   # clipping active / inactive
def test_step_matches_plain_fp32_training(scale, max_norm):
    model, x, y = _model_and_data()
    ref = copy.deepcopy(model)
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    loss, new_scale, stepped = m.train_step(model, opt, x, y, scale, max_norm)
    _reference_step(ref, x, y, 0.1, max_norm)
    assert stepped is True and new_scale == scale
    assert isinstance(loss, float)
    _assert_params_close(model, ref, f"scale={scale}, max_norm={max_norm}: parameters differ from plain training")


def test_reported_loss_is_unscaled():
    model, x, y = _model_and_data()
    want = F.cross_entropy(model(x), y).item()
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    loss, _, _ = m.train_step(model, opt, x, y, 4096.0)
    assert abs(loss - want) < 1e-5, f"loss {loss}, expected the unscaled {want}"


def test_clipping_uses_true_gradient_norm():
    model, x, y = _model_and_data()
    before = [p.detach().clone() for p in model.parameters()]
    opt = torch.optim.SGD(model.parameters(), lr=1.0)
    m.train_step(model, opt, x, y, 2.0**15, max_norm=0.5)
    delta = torch.sqrt(sum(((p - b) ** 2).sum() for p, b in zip(model.parameters(), before)))
    assert abs(delta.item() - 0.5) < 0.01, f"update norm {delta.item():.5f}, expected max_norm = 0.5 (lr=1)"


@pytest.mark.parametrize("kind", ["inf_input", "nan_input", "inf_scale"])
def test_bad_step_is_skipped(kind):
    model, x, y = _model_and_data()
    before = copy.deepcopy(model.state_dict())
    opt = torch.optim.SGD(model.parameters(), lr=0.1, momentum=0.9)
    scale = 1024.0
    if kind == "inf_input":
        x = x.clone(); x[0, 0] = float("inf")
    elif kind == "nan_input":
        x = x.clone(); x[3, 1] = float("nan")
    else:
        scale = float("inf")
    _, new_scale, stepped = m.train_step(model, opt, x, y, scale)
    assert stepped is False, "a non-finite gradient must skip the step (stepped=False)"
    if kind != "inf_scale":
        assert new_scale == 512.0, f"scale should be halved to 512.0, got {new_scale}"
    for k, v in model.state_dict().items():
        assert torch.equal(v, before[k]), f"parameter {k} changed on a skipped step"
    for p in model.parameters():
        assert p.grad is None or torch.isfinite(p.grad).all(), "non-finite gradients left behind"


def test_recovers_after_skipped_step():
    model, x, y = _model_and_data()
    ref = copy.deepcopy(model)
    opt = torch.optim.SGD(model.parameters(), lr=0.1)
    bad = x.clone(); bad[0, 0] = float("inf")
    _, s, stepped = m.train_step(model, opt, bad, y, 256.0)
    assert not stepped
    _, s2, stepped2 = m.train_step(model, opt, x, y, s)
    _reference_step(ref, x, y, 0.1, 1.0)
    assert stepped2 and s2 == s
    _assert_params_close(model, ref, "step after a skip differs from plain training")


def test_adam_state_not_poisoned():
    model, x, y = _model_and_data()
    opt = torch.optim.Adam(model.parameters(), lr=1e-2)
    bad = x.clone(); bad[0, 0] = float("inf")
    m.train_step(model, opt, bad, y, 128.0)
    m.train_step(model, opt, x, y, 128.0)
    assert all(torch.isfinite(p).all() for p in model.parameters()), "parameters contain nan/inf"


def test_full_run_recovers_and_learns():
    model, losses, scale, skipped = m.train(steps=60)
    assert skipped == 1, f"expected exactly one skipped step, got {skipped}"
    assert scale == 2.0**11, f"final scale {scale}, expected 2048.0"
    assert all(torch.isfinite(p).all() for p in model.parameters())
    assert losses[-1] < 0.5 * losses[0], f"loss {losses[0]:.3f} -> {losses[-1]:.3f}"
