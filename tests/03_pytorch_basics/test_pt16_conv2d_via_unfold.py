import pytest
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def test_docstring_examples():
    x = torch.arange(16.0).view(1, 1, 4, 4)
    w = torch.ones(1, 1, 2, 2)
    want = torch.tensor([[[[10.0, 14.0, 18.0], [26.0, 30.0, 34.0], [42.0, 46.0, 50.0]]]])
    torch.testing.assert_close(m.conv2d(x, w), want, msg="2x2 box sums")
    torch.testing.assert_close(m.conv2d(x, w, stride=2), torch.tensor([[[[10.0, 18.0], [42.0, 50.0]]]]))
    got = m.conv2d(torch.randn(2, 3, 32, 32), torch.randn(8, 3, 3, 3), padding=1)
    assert got.shape == (2, 8, 32, 32), f"expected (2, 8, 32, 32), got {tuple(got.shape)}"


CASES = [
    # (B, C_in, H, W, C_out, kernel, stride, padding, bias)
    (2, 3, 7, 9, 4, (3, 3), 1, 0, True),
    (2, 3, 8, 8, 5, (3, 3), 2, 1, True),
    (1, 2, 9, 6, 3, (2, 3), (2, 1), (1, 0), False),
    (3, 4, 5, 5, 6, (1, 1), 1, 0, True),
    (1, 2, 5, 7, 2, (5, 7), 1, 0, True),  # kernel covers the whole image: 1x1 output
    (2, 1, 6, 6, 2, (3, 3), 3, 2, False),
]


@pytest.mark.parametrize("B,C_in,H,W,C_out,k,stride,padding,use_bias", CASES)
def test_matches_f_conv2d(B, C_in, H, W, C_out, k, stride, padding, use_bias):
    g = torch.Generator().manual_seed(0)
    x = torch.randn(B, C_in, H, W, generator=g)
    w = torch.randn(C_out, C_in, *k, generator=g)
    b = torch.randn(C_out, generator=g) if use_bias else None
    got = m.conv2d(x, w, b, stride=stride, padding=padding)
    want = F.conv2d(x, w, b, stride=stride, padding=padding)
    assert got.shape == want.shape, f"output shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    torch.testing.assert_close(got, want, atol=1e-5, rtol=1e-5)


def test_gradients_match_via_gradcheck():
    g = torch.Generator().manual_seed(1)
    x = torch.randn(1, 2, 5, 4, generator=g, dtype=torch.float64, requires_grad=True)
    w = torch.randn(3, 2, 2, 3, generator=g, dtype=torch.float64, requires_grad=True)
    b = torch.randn(3, generator=g, dtype=torch.float64, requires_grad=True)
    assert torch.autograd.gradcheck(lambda x, w, b: m.conv2d(x, w, b, stride=(2, 1), padding=1), (x, w, b))
    out = m.conv2d(x, w, b, stride=(2, 1), padding=1)
    ref = F.conv2d(x, w, b, stride=(2, 1), padding=1)
    gw_got, = torch.autograd.grad(out.sum(), w)
    gw_ref, = torch.autograd.grad(ref.sum(), w)
    torch.testing.assert_close(gw_got, gw_ref)


@pytest.mark.parametrize("C_in,C_out,groups", [(4, 6, 2), (4, 8, 4), (6, 6, 3), (3, 3, 3)])
def test_groups_match_f_conv2d(C_in, C_out, groups):
    g = torch.Generator().manual_seed(2)
    x = torch.randn(2, C_in, 6, 7, generator=g)
    w = torch.randn(C_out, C_in // groups, 3, 3, generator=g)
    b = torch.randn(C_out, generator=g)
    got = m.conv2d(x, w, b, stride=1, padding=1, groups=groups)
    want = F.conv2d(x, w, b, stride=1, padding=1, groups=groups)
    assert got.shape == want.shape, f"groups={groups}: shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    torch.testing.assert_close(got, want, atol=1e-5, rtol=1e-5, msg=f"groups={groups} (C_in={C_in}, C_out={C_out})")
