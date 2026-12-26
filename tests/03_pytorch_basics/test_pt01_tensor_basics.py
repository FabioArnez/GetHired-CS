import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def test_shares_storage_for_views():
    x = torch.arange(12.0).view(3, 4)
    views = {
        "x itself": x,
        "x.view(4, 3)": x.view(4, 3),
        "x.t()": x.t(),
        "x[1:] (offset slice)": x[1:],
        "x[:, 2] (strided column)": x[:, 2],
        "x.unsqueeze(0).expand(2, 3, 4)": x.unsqueeze(0).expand(2, 3, 4),
        "x.reshape(-1) (contiguous: a view)": x.reshape(-1),
    }
    for name, v in views.items():
        assert m.shares_storage(x, v) is True, f"{name} is a view of x: expected True"
        assert m.shares_storage(v, x) is True, f"shares_storage must be symmetric ({name})"


def test_shares_storage_false_for_copies():
    x = torch.arange(12.0).view(3, 4)
    copies = {
        "x.clone()": x.clone(),
        "x.t().contiguous()": x.t().contiguous(),
        "x.t().reshape(-1) (non-contiguous: a copy)": x.t().reshape(-1),
        "x.double()": x.double(),
        "an unrelated tensor": torch.arange(12.0),
    }
    for name, c in copies.items():
        assert m.shares_storage(x, c) is False, f"{name} is a copy: expected False"


def test_flatten_transposed_example():
    x = torch.arange(6).view(2, 3)
    got = m.flatten_transposed(x)
    assert torch.equal(got, torch.tensor([0, 3, 1, 4, 2, 5])), f"got {got.tolist()}, expected [0, 3, 1, 4, 2, 5]"


def test_flatten_transposed_random_against_loop():
    x = torch.randn(4, 7)
    before = x.clone()
    got = m.flatten_transposed(x)
    want = torch.tensor([x[i, j].item() for j in range(7) for i in range(4)])
    assert got.shape == (28,), f"expected shape (28,), got {tuple(got.shape)}"
    torch.testing.assert_close(got, want)
    assert torch.equal(x, before), "flatten_transposed must not modify its input"


def test_flatten_transposed_on_non_contiguous_input():
    y = torch.randn(5, 3)
    x = y.t()  # (3, 5), itself non-contiguous
    want = torch.cat([x[:, j] for j in range(5)])
    torch.testing.assert_close(m.flatten_transposed(x), want)


def test_to_float32_contiguous_converts():
    ints = torch.arange(6).view(2, 3)
    out = m.to_float32_contiguous(ints)
    assert out.dtype == torch.float32, f"expected float32, got {out.dtype}"
    assert torch.equal(out, ints.float())

    dbl_t = torch.randn(3, 4, dtype=torch.float64).t()
    out = m.to_float32_contiguous(dbl_t)
    assert out.dtype == torch.float32 and out.is_contiguous(), "expected a contiguous float32 tensor"
    assert out.shape == (4, 3), "the shape must not change"
    torch.testing.assert_close(out, dbl_t.float())
    assert out.device == dbl_t.device

    flags = torch.tensor([True, False, True])
    assert torch.equal(m.to_float32_contiguous(flags), torch.tensor([1.0, 0.0, 1.0]))


def test_to_float32_contiguous_non_contiguous_float32():
    x = torch.randn(3, 4).t()
    out = m.to_float32_contiguous(x)
    assert out.is_contiguous(), "a transposed float32 tensor must be made contiguous"
    torch.testing.assert_close(out, x)


def test_to_float32_contiguous_no_copy_when_already_fine():
    x = torch.randn(3, 4)
    out = m.to_float32_contiguous(x)
    assert out.data_ptr() == x.data_ptr(), "x was already float32 and contiguous: return it without copying"


def test_count_parameters_basic_and_trainable():
    model = nn.Sequential(nn.Linear(3, 4), nn.ReLU(), nn.Linear(4, 2))
    assert m.count_parameters(nn.Linear(3, 4)) == 16
    assert m.count_parameters(model) == 16 + 10
    model[0].weight.requires_grad_(False)
    assert m.count_parameters(model) == 26, "frozen parameters still count when trainable_only=False"
    assert m.count_parameters(model, trainable_only=True) == 26 - 12


def test_count_parameters_ignores_buffers_and_counts_tied_weights_once():
    bn = nn.BatchNorm1d(5)  # 10 parameters, 3 buffers (running_mean, running_var, num_batches_tracked)
    assert m.count_parameters(bn) == 10, "buffers are not parameters"

    class Tied(nn.Module):
        def __init__(self):
            super().__init__()
            self.embed = nn.Embedding(10, 4)
            self.head = nn.Linear(4, 10, bias=False)
            self.head.weight = self.embed.weight  # weight tying, as in GPT-2

    got = m.count_parameters(Tied())
    assert got == 40, f"a tied weight must count once: expected 40, got {got}"
