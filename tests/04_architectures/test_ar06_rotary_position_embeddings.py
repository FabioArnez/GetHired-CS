import math

import pytest
import torch

from gymlib.loader import load_for

m = load_for(__file__)


def rand(*shape, seed=0):
    return torch.randn(*shape, generator=torch.Generator().manual_seed(seed))


def complex_reference(x, base=10000.0):
    """RoPE as complex multiplication, rotate-half pairing: z_i = x[i] + j x[i + Dh/2], times e^{j m theta_i}."""
    T, Dh = x.shape[-2], x.shape[-1]
    half = Dh // 2
    z = torch.complex(x[..., :half].double(), x[..., half:].double())  # (..., T, Dh/2)
    theta = base ** (-2.0 * torch.arange(half, dtype=torch.float64) / Dh)
    angles = torch.arange(T, dtype=torch.float64)[:, None] * theta[None, :]  # (T, Dh/2)
    rotated = z * torch.polar(torch.ones_like(angles), angles)
    return torch.cat([rotated.real, rotated.imag], dim=-1).to(x.dtype)


def rope(x, base=10000.0):
    cos, sin = m.rope_cos_sin(x.shape[-2], x.shape[-1], base=base)
    return m.apply_rope(x, cos, sin)


def test_docstring_examples():
    cos, sin = m.rope_cos_sin(3, 4)
    torch.testing.assert_close(cos[:, 0], torch.tensor([1.0, math.cos(1.0), math.cos(2.0)]))
    torch.testing.assert_close(cos[:, 1], torch.tensor([1.0, math.cos(0.01), math.cos(0.02)]))
    torch.testing.assert_close(m.rotate_half(torch.tensor([1.0, 2.0, 3.0, 4.0])), torch.tensor([-3.0, -4.0, 1.0, 2.0]))
    x = rand(1, 2, 3, 4)
    torch.testing.assert_close(m.apply_rope(x, cos, sin)[..., 0, :], x[..., 0, :], msg="position 0 must not be rotated")


@pytest.mark.parametrize("T,Dh,base", [(5, 8, 10000.0), (7, 16, 10000.0), (4, 6, 500000.0)])
def test_cos_sin_tables(T, Dh, base):
    cos, sin = m.rope_cos_sin(T, Dh, base=base)
    assert cos.shape == (T, Dh) and sin.shape == (T, Dh), f"tables must be (T, Dh) = ({T}, {Dh})"
    want_cos = torch.tensor([[math.cos(t * base ** (-2 * (c % (Dh // 2)) / Dh)) for c in range(Dh)] for t in range(T)])
    want_sin = torch.tensor([[math.sin(t * base ** (-2 * (c % (Dh // 2)) / Dh)) for c in range(Dh)] for t in range(T)])
    torch.testing.assert_close(cos, want_cos, atol=1e-6, rtol=1e-5, msg="cos[m, c] must be cos(m * theta_(c mod Dh/2))")
    torch.testing.assert_close(sin, want_sin, atol=1e-6, rtol=1e-5, msg="sin[m, c] must be sin(m * theta_(c mod Dh/2))")


def test_rotate_half():
    x = rand(2, 3, 8, seed=1)
    want = torch.cat([-x[..., 4:], x[..., :4]], dim=-1)
    torch.testing.assert_close(m.rotate_half(x), want)
    torch.testing.assert_close(m.rotate_half(m.rotate_half(x)), -x, msg="rotating by 90 degrees twice must give -x")


@pytest.mark.parametrize("shape", [(2, 3, 6, 8), (1, 1, 10, 16), (3, 2, 1, 4)])
def test_matches_complex_multiplication_reference(shape):
    x = rand(*shape, seed=2)
    out = rope(x)
    assert out.shape == x.shape
    torch.testing.assert_close(out, complex_reference(x), atol=1e-5, rtol=1e-5,
                               msg="mismatch with complex RoPE using pairs (i, i + Dh/2): interleaved pairing?")


def test_other_base():
    x = rand(2, 2, 5, 8, seed=3)
    torch.testing.assert_close(rope(x, base=500000.0), complex_reference(x, base=500000.0), atol=1e-5, rtol=1e-5)


def test_preserves_norms():
    x = rand(2, 4, 9, 16, seed=4)
    torch.testing.assert_close(rope(x).norm(dim=-1), x.norm(dim=-1), atol=1e-5, rtol=1e-5,
                               msg="RoPE is a rotation: it must preserve each vector's norm")


def test_scores_depend_only_on_relative_position():
    T, Dh = 12, 16
    q, k = rand(Dh, seed=5), rand(Dh, seed=6)
    Q = rope(q.expand(1, 1, T, Dh).clone())  # the same q placed at every position m
    K = rope(k.expand(1, 1, T, Dh).clone())
    S = (Q @ K.transpose(-2, -1))[0, 0]  # S[m, n] = <R_m q, R_n k>
    for m_ in range(T - 1):
        for n_ in range(T - 1):
            assert abs(S[m_, n_] - S[m_ + 1, n_ + 1]) < 1e-4, (
                f"<R_m q, R_n k> must depend only on m - n: S[{m_},{n_}]={S[m_, n_]:.5f} "
                f"but S[{m_ + 1},{n_ + 1}]={S[m_ + 1, n_ + 1]:.5f}"
            )
    assert not torch.allclose(S[0, 0], S[0, 5]), "scores must change with the offset m - n"


def test_keeps_dtype():
    x = rand(1, 2, 4, 8, seed=7).to(torch.bfloat16)
    assert rope(x).dtype == torch.bfloat16, "apply_rope must return the dtype of x (no silent upcast)"


def test_odd_head_dim_raises():
    with pytest.raises(ValueError):
        m.rope_cos_sin(4, 7)
