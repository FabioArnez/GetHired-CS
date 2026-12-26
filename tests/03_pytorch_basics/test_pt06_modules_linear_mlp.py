import pytest
import torch
import torch.nn as nn
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


# ---------------------------------------------------------------- MyLinear


@pytest.mark.parametrize("fan_in,fan_out", [(5, 3), (1, 7), (64, 16)])
def test_mylinear_init_matches_nn_linear(fan_in, fan_out):
    torch.manual_seed(123)
    mine = m.MyLinear(fan_in, fan_out)
    torch.manual_seed(123)
    ref = nn.Linear(fan_in, fan_out)
    assert mine.weight.shape == (fan_out, fan_in), f"weight must be (out, in), got {tuple(mine.weight.shape)}"
    assert torch.equal(mine.weight, ref.weight), "weights differ from nn.Linear with the same seed (init or RNG order)"
    assert torch.equal(mine.bias, ref.bias), "biases differ from nn.Linear with the same seed"


def test_mylinear_reset_parameters_redraws():
    mine = m.MyLinear(6, 4)
    torch.manual_seed(7)
    mine.reset_parameters()
    ref = nn.Linear(6, 4)
    torch.manual_seed(7)
    ref.reset_parameters()
    assert torch.equal(mine.weight, ref.weight) and torch.equal(mine.bias, ref.bias)


def test_mylinear_registers_parameters():
    mine = m.MyLinear(5, 3)
    names = [n for n, _ in mine.named_parameters()]
    assert names == ["weight", "bias"], f"expected parameters ['weight', 'bias'], got {names}"
    assert all(isinstance(p, nn.Parameter) for p in mine.parameters())
    assert sorted(mine.state_dict()) == ["bias", "weight"]


def test_mylinear_without_bias():
    torch.manual_seed(0)
    mine = m.MyLinear(5, 3, bias=False)
    torch.manual_seed(0)
    ref = nn.Linear(5, 3, bias=False)
    assert mine.bias is None, "self.bias must exist and be None when bias=False"
    assert list(mine.state_dict()) == ["weight"], "no 'bias' entry in state_dict when bias=False"
    assert torch.equal(mine.weight, ref.weight)
    x = torch.randn(4, 5)
    torch.testing.assert_close(mine(x), ref(x))


def test_mylinear_forward_matches_nn_linear_with_leading_dims():
    ref = nn.Linear(5, 3)
    mine = m.MyLinear(5, 3)
    mine.load_state_dict(ref.state_dict())
    x = torch.randn(2, 4, 5)
    out = mine(x)
    assert out.shape == (2, 4, 3), f"(..., in) -> (..., out): expected (2, 4, 3), got {tuple(out.shape)}"
    torch.testing.assert_close(out, ref(x))
    out.sum().backward()
    assert mine.weight.grad is not None and mine.bias.grad is not None, "gradients must reach weight and bias"
    torch.testing.assert_close(mine.bias.grad, torch.full((3,), 8.0))


# ---------------------------------------------------------------- MLP


def linears(model):
    return [mod for mod in model.modules() if isinstance(mod, nn.Linear)]


def reference_forward(lins, act, x):
    for i, lin in enumerate(lins):
        x = F.linear(x, lin.weight, lin.bias)
        if i < len(lins) - 1:
            x = act(x)
    return x


def test_mlp_structure_and_registration():
    mlp = m.MLP([4, 16, 8, 3])
    lins = linears(mlp)
    shapes = [tuple(lin.weight.shape) for lin in lins]
    assert shapes == [(16, 4), (8, 16), (3, 8)], f"expected Linear weights [(16, 4), (8, 16), (3, 8)], got {shapes}"
    n_params = sum(p.numel() for p in mlp.parameters())
    assert n_params == (4 * 16 + 16) + (16 * 8 + 8) + (8 * 3 + 3), (
        "parameters are not all registered (a plain Python list of layers is invisible)"
    )
    assert sum(isinstance(mod, nn.ReLU) for mod in mlp.modules()) == 2, "one activation per hidden layer"


def test_mlp_forward_matches_reference():
    mlp = m.MLP([4, 16, 8, 3])
    x = torch.randn(5, 4)
    torch.testing.assert_close(mlp(x), reference_forward(linears(mlp), torch.relu, x))


def test_mlp_custom_activation_and_no_final_activation():
    mlp = m.MLP([3, 10, 2], activation=nn.Tanh)
    assert sum(isinstance(mod, nn.Tanh) for mod in mlp.modules()) == 1
    x = torch.randn(50, 3) * 3
    out = mlp(x)
    torch.testing.assert_close(out, reference_forward(linears(mlp), torch.tanh, x))
    assert out.abs().max() > 0 and (out < 0).any(), "the output layer must return raw (unbounded) logits"


def test_mlp_single_layer():
    mlp = m.MLP([6, 2])
    assert len(linears(mlp)) == 1
    assert not any(isinstance(mod, nn.ReLU) for mod in mlp.modules()), "no activation after the only (output) layer"


def test_mlp_dropout_train_vs_eval():
    mlp = m.MLP([8, 64, 64, 2], dropout=0.5)
    assert any(isinstance(mod, nn.Dropout) for mod in mlp.modules()), "expected nn.Dropout layers when dropout > 0"
    x = torch.randn(16, 8)
    mlp.train()
    assert not torch.equal(mlp(x), mlp(x)), "in train mode, dropout should make two forward passes differ"
    mlp.eval()
    torch.testing.assert_close(mlp(x), reference_forward(linears(mlp), torch.relu, x))


def test_mlp_moves_with_to():
    mlp = m.MLP([4, 8, 2]).double()
    out = mlp(torch.randn(3, 4, dtype=torch.float64))
    assert out.dtype == torch.float64, ".double() must convert every layer (are they registered?)"


# ---------------------------------------------------------------- Standardize (buffers)


def test_standardize_forward():
    mean, std = torch.tensor([1.0, -2.0, 0.5]), torch.tensor([2.0, 0.5, 1.0])
    mod = m.Standardize(mean, std, eps=0.0)
    x = torch.randn(4, 3)
    torch.testing.assert_close(mod(x), (x - mean) / std)


def test_standardize_uses_buffers():
    mod = m.Standardize(torch.zeros(3), torch.ones(3))
    assert sorted(mod.state_dict()) == ["mean", "std"], "mean and std must be buffers (saved in state_dict)"
    assert sorted(n for n, _ in mod.named_buffers()) == ["mean", "std"]
    assert list(mod.parameters()) == [], "buffers are not parameters (the optimiser must not see them)"

    mod = mod.double()
    assert mod.mean.dtype == torch.float64 and mod.std.dtype == torch.float64, ".double() must cast the buffers"

    other = m.Standardize(torch.full((3,), 5.0), torch.full((3,), 2.0))
    mod.load_state_dict(other.state_dict())
    torch.testing.assert_close(mod.mean, torch.full((3,), 5.0, dtype=torch.float64))


def test_standardize_copies_its_inputs():
    mean = torch.zeros(2)
    mod = m.Standardize(mean, torch.ones(2))
    mean += 100.0  # the caller later modifies their tensor
    torch.testing.assert_close(mod.mean, torch.zeros(2), msg="store a copy (clone) of mean, not a reference")
