import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)

IN, OUT = 12, 10


def make(r=4, alpha=8.0, bias=True):
    torch.manual_seed(0)
    base = nn.Linear(IN, OUT, bias=bias)
    return base, m.LoRALinear(base, r, alpha)


def randomize_B(layer, seed=1):
    with torch.no_grad():
        layer.lora_B.copy_(torch.randn(layer.lora_B.shape, generator=torch.Generator().manual_seed(seed)))


def trainable(module):
    return {name for name, p in module.named_parameters() if p.requires_grad}


# ----------------------------------------------------------------------------- LoRALinear


def test_shapes_init_and_scaling():
    base, layer = make(r=4, alpha=8.0)
    assert layer.base is base, "keep the given base layer as self.base"
    assert layer.lora_A.shape == (4, IN), f"lora_A must be (r, in) = (4, {IN}), got {tuple(layer.lora_A.shape)}"
    assert layer.lora_B.shape == (OUT, 4), f"lora_B must be (out, r) = ({OUT}, 4), got {tuple(layer.lora_B.shape)}"
    assert torch.count_nonzero(layer.lora_B) == 0, "lora_B must start at zero"
    assert torch.count_nonzero(layer.lora_A) > 0, "lora_A must be randomly initialized (not zeros)"
    assert layer.scaling == pytest.approx(2.0), "scaling = alpha / r"
    assert layer.merged is False
    assert m.LoRALinear(nn.Linear(3, 3), r=8, alpha=4).scaling == pytest.approx(0.5)


def test_output_equals_base_at_init():
    base, layer = make()
    x = torch.randn(5, IN)
    torch.testing.assert_close(layer(x), base(x), atol=0, rtol=0)


def test_only_lora_parameters_are_trainable():
    base, layer = make(r=3)
    assert trainable(layer) == {"lora_A", "lora_B"}, f"trainable parameters: {trainable(layer)}"
    assert not base.weight.requires_grad and not base.bias.requires_grad, "base weight and bias must be frozen"
    n_train = sum(p.numel() for p in layer.parameters() if p.requires_grad)
    n_base = IN * OUT + OUT
    assert n_train == 3 * (IN + OUT), f"{n_train} trainable parameters, expected r * (in + out) = {3 * (IN + OUT)}"
    assert n_train < n_base


@pytest.mark.parametrize("r, alpha", [(1, 1.0), (4, 8.0), (6, 3.0)])
def test_forward_formula(r, alpha):
    base, layer = make(r=r, alpha=alpha)
    randomize_B(layer)
    x = torch.randn(2, 3, IN)  # extra leading dims
    delta = (alpha / r) * layer.lora_B @ layer.lora_A  # (out, in)
    want = F.linear(x, base.weight + delta, base.bias)
    got = layer(x)
    assert got.shape == (2, 3, OUT)
    torch.testing.assert_close(got, want, atol=1e-5, rtol=1e-5)


def test_gradients_at_init_only_reach_B():
    base, layer = make()
    layer(torch.randn(8, IN)).pow(2).sum().backward()
    assert base.weight.grad is None and base.bias.grad is None, "frozen base parameters must not get gradients"
    assert layer.lora_B.grad is not None and layer.lora_B.grad.abs().sum() > 0, "lora_B must receive a gradient"
    assert layer.lora_A.grad is not None
    torch.testing.assert_close(
        layer.lora_A.grad, torch.zeros_like(layer.lora_A),
        msg="at init dL/dA = scaling * B^T (...) = 0 because B = 0: only B moves at the first step",
    )


def test_merge_and_unmerge_keep_outputs():
    base, layer = make(r=4, alpha=8.0)
    randomize_B(layer)
    W0 = base.weight.detach().clone()
    x = torch.randn(6, IN)
    y = layer(x).detach()

    layer.merge()
    assert layer.merged is True
    torch.testing.assert_close(base.weight, W0 + 2.0 * layer.lora_B @ layer.lora_A, atol=1e-6, rtol=1e-6)
    torch.testing.assert_close(layer(x), y, atol=1e-5, rtol=1e-5, msg="merged output changed (branch added twice?)")
    layer.merge()  # second call is a no-op
    torch.testing.assert_close(layer(x), y, atol=1e-5, rtol=1e-5, msg="calling merge() twice changed the output")
    assert not base.weight.requires_grad, "merge must not unfreeze the base weight"

    layer.unmerge()
    assert layer.merged is False
    torch.testing.assert_close(base.weight, W0, atol=1e-6, rtol=1e-6, msg="unmerge must restore the base weight")
    torch.testing.assert_close(layer(x), y, atol=1e-5, rtol=1e-5)
    layer.unmerge()  # no-op
    torch.testing.assert_close(base.weight, W0, atol=1e-6, rtol=1e-6)


def test_lora_learns_a_low_rank_update():
    torch.manual_seed(0)
    base = nn.Linear(16, 12)
    g = torch.Generator().manual_seed(0)
    target_W = base.weight.detach() + 0.5 * torch.randn(12, 2, generator=g) @ torch.randn(2, 16, generator=g)
    x = torch.randn(128, 16, generator=g)
    y = F.linear(x, target_W, base.bias.detach())
    layer = m.LoRALinear(base, r=2, alpha=2.0)
    opt = torch.optim.Adam([layer.lora_A, layer.lora_B], lr=2e-2)
    first = F.mse_loss(layer(x), y).item()
    for _ in range(200):
        loss = F.mse_loss(layer(x), y)
        opt.zero_grad()
        loss.backward()
        opt.step()
    final = F.mse_loss(layer(x), y).item()
    assert final < 0.01 * first, f"a rank-2 LoRA should fit a rank-2 update: loss {first:.4f} -> {final:.4f}"


# ----------------------------------------------------------------------------- add_lora


def test_add_lora_replaces_nested_linears_and_freezes_the_rest():
    torch.manual_seed(0)
    model = nn.Sequential(
        nn.Linear(8, 16),
        nn.ReLU(),
        nn.Sequential(nn.LayerNorm(16), nn.Linear(16, 16), nn.Tanh()),
        nn.Linear(16, 4),
    )
    x = torch.randn(5, 8)
    y = model(x).detach()
    out = m.add_lora(model, r=2, alpha=4.0)
    assert out is model, "add_lora should modify the model in place and return it"
    loras = [mod for mod in model.modules() if isinstance(mod, m.LoRALinear)]
    assert len(loras) == 3, f"expected 3 LoRALinear modules (one nested), found {len(loras)}"
    assert isinstance(model[0], m.LoRALinear) and isinstance(model[2][1], m.LoRALinear)
    torch.testing.assert_close(model(x), y, atol=0, rtol=0, msg="adding LoRA must not change the model at init")
    names = trainable(model)
    assert names and all(n.endswith(("lora_A", "lora_B")) for n in names), f"trainable parameters: {sorted(names)}"
    assert not model[2][0].weight.requires_grad, "the LayerNorm must be frozen too"
    n_train = sum(p.numel() for p in model.parameters() if p.requires_grad)
    assert n_train == 2 * ((8 + 16) + (16 + 16) + (16 + 4))
