import pytest
import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def randomize(module, seed=0):
    g = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        for p in module.parameters():
            p.copy_(torch.randn(p.shape, generator=g, dtype=p.dtype))
    return module


def compare_forward_backward(mine, ref, x, msg):
    x1 = x.clone().requires_grad_(True)
    x2 = x.clone().requires_grad_(True)
    y1, y2 = mine(x1), ref(x2)
    torch.testing.assert_close(y1, y2, msg=f"{msg}: output")
    w = torch.randn_like(y2)
    (y1 * w).sum().backward()
    (y2 * w).sum().backward()
    torch.testing.assert_close(x1.grad, x2.grad, msg=f"{msg}: gradient w.r.t. the input")
    for (name, p), q in zip(mine.named_parameters(), ref.parameters()):
        torch.testing.assert_close(p.grad, q.grad, msg=f"{msg}: gradient w.r.t. {name}")


# ---------------------------------------------------------------- LayerNorm


def test_layernorm_example_and_init():
    ln = m.MyLayerNorm(4)
    torch.testing.assert_close(ln.weight.detach(), torch.ones(4))
    torch.testing.assert_close(ln.bias.detach(), torch.zeros(4))
    got = ln(torch.tensor([[1.0, 2.0, 3.0, 4.0]]))
    torch.testing.assert_close(got, torch.tensor([[-1.3416, -0.4472, 0.4472, 1.3416]]), atol=1e-4, rtol=0)


@pytest.mark.parametrize("eps", [1e-5, 0.1])
def test_layernorm_matches_pytorch(eps):
    ref = randomize(nn.LayerNorm(8, eps=eps).double())
    mine = m.MyLayerNorm(8, eps=eps).double()
    mine.load_state_dict(ref.state_dict())  # same parameter names
    x = torch.randn(2, 3, 8, dtype=torch.float64) * 0.3 + 1.0
    compare_forward_backward(mine, ref, x, f"LayerNorm(eps={eps})")


def test_layernorm_without_affine():
    mine, ref = m.MyLayerNorm(6, elementwise_affine=False), nn.LayerNorm(6, elementwise_affine=False)
    assert list(mine.parameters()) == [], "elementwise_affine=False: no parameters"
    x = torch.randn(4, 6)
    torch.testing.assert_close(mine(x), ref(x))


# ---------------------------------------------------------------- RMSNorm


@pytest.mark.parametrize("dtype", [torch.float32, torch.float64])
@pytest.mark.parametrize("eps", [None, 1e-6, 0.5])
def test_rmsnorm_matches_pytorch(dtype, eps):
    ref = randomize(nn.RMSNorm(8, eps=eps).to(dtype))
    mine = m.MyRMSNorm(8, eps=eps).to(dtype)
    mine.load_state_dict(ref.state_dict())
    x = torch.randn(3, 5, 8, dtype=dtype) * 1e-3  # tiny inputs: eps matters
    compare_forward_backward(mine, ref, x, f"RMSNorm(eps={eps}, {dtype})")


def test_rmsnorm_has_no_bias_and_no_centering():
    mine = m.MyRMSNorm(4)
    assert [n for n, _ in mine.named_parameters()] == ["weight"], "RMSNorm has a weight and no bias"
    x = torch.full((1, 4), 3.0)
    torch.testing.assert_close(mine(x), torch.ones(1, 4), msg="no mean subtraction: a constant row maps to ones")
    assert list(m.MyRMSNorm(4, elementwise_affine=False).parameters()) == []


# ---------------------------------------------------------------- BatchNorm1d


def test_batchnorm_registration():
    bn = m.MyBatchNorm1d(3)
    assert sorted(bn.state_dict()) == sorted(nn.BatchNorm1d(3).state_dict()), f"state_dict keys: {sorted(bn.state_dict())}"
    assert sorted(n for n, _ in bn.named_parameters()) == ["bias", "weight"], "running stats are buffers, not parameters"
    assert bn.num_batches_tracked.dtype == torch.int64
    torch.testing.assert_close(bn.running_var, torch.ones(3))
    torch.testing.assert_close(bn.running_mean, torch.zeros(3))


@pytest.mark.parametrize("shape", [(16, 4), (6, 4, 5)])
@pytest.mark.parametrize("momentum", [0.1, 0.3])
def test_batchnorm_training_and_running_stats(shape, momentum):
    ref = randomize(nn.BatchNorm1d(4, momentum=momentum).double())
    mine = m.MyBatchNorm1d(4, momentum=momentum).double()
    mine.load_state_dict(ref.state_dict())
    g = torch.Generator().manual_seed(1)
    for step in range(4):
        x = torch.randn(*shape, generator=g, dtype=torch.float64) * 2 + 3
        compare_forward_backward(mine, ref, x, f"train step {step}, input {shape}")
        torch.testing.assert_close(mine.running_mean, ref.running_mean, msg=f"running_mean after step {step}")
        torch.testing.assert_close(
            mine.running_var, ref.running_var, msg=f"running_var after step {step} (unbiased estimate: n / (n - 1))"
        )
        assert mine.num_batches_tracked.item() == step + 1
        for mod in (mine, ref):
            mod.zero_grad()
    assert not mine.running_mean.requires_grad and mine.running_mean.grad_fn is None, (
        "update the running statistics under torch.no_grad()"
    )


@pytest.mark.parametrize("shape", [(10, 4), (3, 4, 7)])
def test_batchnorm_eval_uses_running_stats(shape):
    ref = randomize(nn.BatchNorm1d(4).double())
    with torch.no_grad():
        ref.running_mean.copy_(torch.tensor([0.5, -1.0, 2.0, 0.0]))
        ref.running_var.copy_(torch.tensor([1.5, 0.2, 3.0, 1.0]))
    mine = m.MyBatchNorm1d(4).double()
    mine.load_state_dict(ref.state_dict())
    mine.eval()
    ref.eval()
    x = torch.randn(*shape, dtype=torch.float64)
    compare_forward_backward(mine, ref, x, f"eval mode, input {shape}")
    torch.testing.assert_close(mine.running_mean, ref.running_mean, msg="eval mode must not update running_mean")
    assert mine.num_batches_tracked.item() == 0, "eval mode must not count batches"
    single = mine(x[:1])  # batch of one is fine in eval mode
    torch.testing.assert_close(single, ref(x[:1]))
