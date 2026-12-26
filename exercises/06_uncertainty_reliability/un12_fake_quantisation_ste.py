"""un12 · Fake Quantisation, SQNR and the Straight-Through Estimator  (medium · 30 min)

Skills: affine quantisation, per-channel scales, detach tricks (PyTorch)     Similar: torch.fake_quantize_*
Why it matters: every deployed LLM or edge model (drones, robots) is quantised, and reliability
teams must know what quantisation does to accuracy, calibration and robustness. Interviews
check the scale/zero-point arithmetic, per-channel vs per-tensor, how to measure distortion (SQNR,
~6 dB per bit), and how quantisation-aware training back-propagates through round().

Problem
-------
PyTorch. Unsigned b-bit affine quantisation: integers q in [qmin, qmax] = [0, 2^b - 1] represent
x ~ (q - zero_point) * scale.

  * qparams(x, n_bits=8, dim=None) -> (scale, zero_point)
        Range from the data, extended to include 0 (so that 0.0 is exactly representable):
            lo = min(min(x), 0),  hi = max(max(x), 0)
            scale = (hi - lo) / (qmax - qmin), floored at torch.finfo(torch.float32).eps
            zero_point = clamp(qmin - round(lo / scale), qmin, qmax)     (integer-valued float tensor)
        dim=None: per-tensor, scale and zero_point are 0-d tensors.
        dim=d: per-channel along axis d: min/max over all OTHER axes, kept with keepdim so that the
        results broadcast against x (e.g. x (C_out, C_in), dim=0 -> shapes (C_out, 1)).
        Return them detached (they are statistics, not trainable).
        This matches torch.ao.quantization.MinMaxObserver / PerChannelMinMaxObserver for quint8.
  * quantize_dequantize(x, scale, zero_point, n_bits=8) -> x_q
        q = clamp(round(x / scale) + zero_point, qmin, qmax);  x_q = (q - zero_point) * scale.
  * sqnr_db(x, x_q) -> float
        10 * log10( sum x^2 / sum (x - x_q)^2 ), signal power over noise power, in dB (inf if equal).
  * fake_quant(x, scale, zero_point, n_bits=8) -> tensor
        Forward value: quantize_dequantize(x, ...). Backward: the clipped straight-through estimator,
        d out / d x = 1 where x is inside the representable range and 0 where it is clipped
        (gradient of round() treated as 1, gradient of the clamp kept). The basic STE is
        x + (x_q - x).detach(); make it clipped. scale and zero_point receive no gradient.

Examples
--------
    x = torch.tensor([-0.5, 0.0, 0.5, 1.5])
    scale, zp = qparams(x, n_bits=8)           -> 2/255 = 0.007843, 64.0   (0 - round(-0.5 / scale) = 0 - round(-63.75))
    quantize_dequantize(torch.tensor(0.0), scale, zp)  -> 0.0 exactly
    uniform data on [-1, 1]: sqnr_db ~ 20 log10(2^b - 1) ~ 6.02 b dB   (b = 8: ~48.1 dB)
    fake_quant with the range [-1, 1]: gradient 1 at x = 0.3, gradient 0 at x = 2.0

Shapes
------
    x (...) with dim=None -> scale, zero_point ();   x (C, K) with dim=0 -> (C, 1)

Aim for
-------
No loops over channels: amin/amax over a list of dims with keepdim=True.
"""

from __future__ import annotations

import torch


def qparams(x: torch.Tensor, n_bits: int = 8, dim: int | None = None) -> tuple[torch.Tensor, torch.Tensor]:
    # TODO: your code here
    raise NotImplementedError


def quantize_dequantize(
    x: torch.Tensor, scale: torch.Tensor, zero_point: torch.Tensor, n_bits: int = 8
) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def sqnr_db(x: torch.Tensor, x_q: torch.Tensor) -> float:
    # TODO: your code here
    raise NotImplementedError


def fake_quant(x: torch.Tensor, scale: torch.Tensor, zero_point: torch.Tensor, n_bits: int = 8) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
