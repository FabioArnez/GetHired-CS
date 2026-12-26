import math
import warnings

import pytest
import torch

from gymlib.loader import load_for

m = load_for(__file__)


def observers():
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")  # torch.ao.quantization may emit deprecation warnings
        from torch.ao.quantization import MinMaxObserver, PerChannelMinMaxObserver
    return MinMaxObserver, PerChannelMinMaxObserver


def test_docstring_example():
    x = torch.tensor([-0.5, 0.0, 0.5, 1.5])
    scale, zp = m.qparams(x, n_bits=8)
    assert scale.dim() == 0 and zp.dim() == 0, "per-tensor qparams are 0-d tensors"
    torch.testing.assert_close(scale, torch.tensor(2 / 255))
    assert zp.item() == 64.0
    assert m.quantize_dequantize(torch.tensor(0.0), scale, zp).item() == 0.0, "0.0 must be exactly representable"


def test_per_tensor_matches_minmax_observer():
    MinMaxObserver, _ = observers()
    x = torch.randn(1000, generator=torch.Generator().manual_seed(0)) * 3 + 0.5
    obs = MinMaxObserver(dtype=torch.quint8, qscheme=torch.per_tensor_affine)
    obs(x)
    ref_scale, ref_zp = obs.calculate_qparams()
    scale, zp = m.qparams(x, n_bits=8)
    torch.testing.assert_close(scale.reshape(1), ref_scale)
    assert zp.item() == ref_zp.item()


def test_per_channel_matches_observer_and_broadcasts():
    _, PerChannelMinMaxObserver = observers()
    g = torch.Generator().manual_seed(1)
    x = torch.randn(4, 64, generator=g) * torch.tensor([0.01, 0.1, 1.0, 10.0])[:, None] + 0.1
    obs = PerChannelMinMaxObserver(ch_axis=0, dtype=torch.quint8, qscheme=torch.per_channel_affine)
    obs(x)
    ref_scale, ref_zp = obs.calculate_qparams()
    scale, zp = m.qparams(x, n_bits=8, dim=0)
    assert scale.shape == (4, 1) and zp.shape == (4, 1), "keepdim=True so that the qparams broadcast against x"
    torch.testing.assert_close(scale.squeeze(1), ref_scale)
    assert torch.equal(zp.squeeze(1), ref_zp.float())
    x3 = torch.randn(2, 5, 3, generator=g)
    s3, z3 = m.qparams(x3, n_bits=4, dim=1)
    assert s3.shape == (1, 5, 1) and z3.shape == (1, 5, 1)


def test_quantize_dequantize_matches_torch_and_error_bound():
    g = torch.Generator().manual_seed(2)
    x = torch.randn(2000, generator=g)
    for bits in (4, 8):
        scale, zp = m.qparams(x, n_bits=bits)
        x_q = m.quantize_dequantize(x, scale, zp, n_bits=bits)
        ref = torch.fake_quantize_per_tensor_affine(x, scale.item(), int(zp.item()), 0, 2**bits - 1)
        torch.testing.assert_close(x_q, ref, atol=1e-6, rtol=0)
        assert (x - x_q).abs().max() <= scale / 2 + 1e-6, "rounding error must be at most scale / 2 inside the range"
        codes = x_q / scale + zp
        torch.testing.assert_close(codes, codes.round(), atol=1e-4, rtol=0)
        assert codes.min() >= -1e-4 and codes.max() <= 2**bits - 1 + 1e-4


def test_values_outside_the_range_are_clipped():
    scale, zp = m.qparams(torch.tensor([-1.0, 1.0]), n_bits=8)
    x_q = m.quantize_dequantize(torch.tensor([-5.0, 5.0]), scale, zp)
    lo, hi = (0 - zp) * scale, (255 - zp) * scale
    torch.testing.assert_close(x_q, torch.stack([lo, hi]))


def test_sqnr_about_six_db_per_bit_on_uniform_data():
    x = torch.rand(200000, generator=torch.Generator().manual_seed(3)) * 2 - 1
    values = []
    for bits in range(3, 9):
        scale, zp = m.qparams(x, n_bits=bits)
        s = m.sqnr_db(x, m.quantize_dequantize(x, scale, zp, bits))
        assert isinstance(s, float)
        assert abs(s - 20 * math.log10(2**bits - 1)) < 0.3, f"{bits} bits: SQNR {s:.2f} dB"
        values.append(s)
    steps = [b - a for a, b in zip(values, values[1:])]
    assert all(5.7 < d < 6.8 for d in steps), f"SQNR gain per extra bit: {steps}"


def test_sqnr_formula():
    x = torch.tensor([3.0, 4.0])
    assert m.sqnr_db(x, torch.tensor([3.0, 3.0])) == pytest.approx(10 * math.log10(25.0))
    assert m.sqnr_db(x, x.clone()) == math.inf


def test_per_channel_protects_small_channels():
    g = torch.Generator().manual_seed(4)
    ranges = torch.tensor([0.01, 0.1, 1.0, 10.0])
    w = (torch.rand(4, 512, generator=g) * 2 - 1) * ranges[:, None]
    s_t, z_t = m.qparams(w, n_bits=4)
    s_c, z_c = m.qparams(w, n_bits=4, dim=0)
    w_t, w_c = m.quantize_dequantize(w, s_t, z_t, 4), m.quantize_dequantize(w, s_c, z_c, 4)
    per_tensor = [m.sqnr_db(w[i], w_t[i]) for i in range(4)]
    per_channel = [m.sqnr_db(w[i], w_c[i]) for i in range(4)]
    assert all(c >= t - 0.5 for c, t in zip(per_channel, per_tensor))
    assert per_channel[0] > per_tensor[0] + 20, f"small channel: per-channel {per_channel[0]:.1f} dB vs {per_tensor[0]:.1f} dB"


def test_fake_quant_forward_and_clipped_ste_gradient():
    scale, zp = m.qparams(torch.tensor([-1.0, 1.0]), n_bits=8)
    x = torch.linspace(-3, 3, 61, requires_grad=True)
    out = m.fake_quant(x, scale, zp, n_bits=8)
    torch.testing.assert_close(out.detach(), m.quantize_dequantize(x.detach(), scale, zp, 8))
    out.sum().backward()
    assert x.grad is not None, "no gradient reached x: round() needs a straight-through estimator"
    inside, outside = x.detach().abs() <= 0.9, x.detach().abs() >= 1.2
    assert torch.all(x.grad[inside] == 1.0), "STE: gradient 1 inside the representable range"
    assert torch.all(x.grad[outside] == 0.0), "clipped STE: gradient 0 where the value is clipped"


def test_fake_quant_gradient_matches_torch_away_from_the_edges():
    g = torch.Generator().manual_seed(5)
    x_ref = (torch.randn(500, generator=g) * 2).requires_grad_(True)
    x = x_ref.detach().clone().requires_grad_(True)
    scale, zp = m.qparams(torch.tensor([-1.5, 2.0]), n_bits=6)
    upstream = torch.randn(500, generator=g)
    (m.fake_quant(x, scale, zp, 6) * upstream).sum().backward()
    ref = torch.fake_quantize_per_tensor_affine(x_ref, scale.item(), int(zp.item()), 0, 63)
    (ref * upstream).sum().backward()
    lo, hi = ((0 - zp) * scale).item(), ((63 - zp) * scale).item()
    away = ((x.detach() - lo).abs() > scale) & ((x.detach() - hi).abs() > scale)
    torch.testing.assert_close(x.grad[away], x_ref.grad[away])
