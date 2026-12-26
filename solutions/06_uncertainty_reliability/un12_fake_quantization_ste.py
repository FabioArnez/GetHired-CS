"""un12 · Fake Quantization, SQNR and the Straight-Through Estimator  (medium · 30 min)

Skills: affine quantization, per-channel scales, detach tricks (PyTorch)     Similar: torch.fake_quantize_*
Why it matters: every deployed LLM or edge model (drones, robots) is quantized, and reliability
teams must know what quantization does to accuracy, calibration and robustness. Interviews
check the scale/zero-point arithmetic, per-channel vs per-tensor, how to measure distortion (SQNR,
~6 dB per bit), and how quantization-aware training back-propagates through round().

Problem
-------
PyTorch. Unsigned b-bit affine quantization: integers q in [qmin, qmax] = [0, 2^b - 1] represent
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

# >>> HIDE
HINTS = [
    "Per-channel: dims = [d for d in range(x.dim()) if d != dim]; x.amin(dim=dims, keepdim=True) and "
    "x.amax(...). Per-tensor: x.min(), x.max(). Then clamp lo to <= 0 and hi to >= 0.",
    "scale = ((hi - lo) / (2**n_bits - 1)).clamp_min(torch.finfo(torch.float32).eps); "
    "zero_point = (qmin - torch.round(lo / scale)).clamp(qmin, qmax).",
    "fake_quant forward: x_q = quantize_dequantize(...). Gradient mask: inside = (x >= (qmin - zp) * scale) & "
    "(x <= (qmax - zp) * scale). A clamped copy of x has exactly that gradient.",
    "Clipped STE in one line: x_c = torch.clamp(x, lo, hi) (gradient 1 inside, 0 outside), then "
    "out = x_c + (x_q - x_c).detach(): the value is x_q, the gradient is the clamp's.",
]
# <<< HIDE


def qparams(x: torch.Tensor, n_bits: int = 8, dim: int | None = None) -> tuple[torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    qmin, qmax = 0, 2**n_bits - 1
    x = x.detach()
    if dim is None:
        lo, hi = x.min(), x.max()
    else:
        dims = [d for d in range(x.dim()) if d != dim % x.dim()]
        lo, hi = x.amin(dim=dims, keepdim=True), x.amax(dim=dims, keepdim=True)
    lo, hi = lo.clamp(max=0.0), hi.clamp(min=0.0)  # include 0: zero-padding / ReLU zeros stay exact
    scale = ((hi - lo) / (qmax - qmin)).clamp_min(torch.finfo(torch.float32).eps)  # constant tensor: no 0/0
    zero_point = (qmin - torch.round(lo / scale)).clamp(qmin, qmax)
    return scale, zero_point
    # <<< SOLUTION


def quantize_dequantize(
    x: torch.Tensor, scale: torch.Tensor, zero_point: torch.Tensor, n_bits: int = 8
) -> torch.Tensor:
    # >>> SOLUTION
    qmin, qmax = 0, 2**n_bits - 1
    q = torch.clamp(torch.round(x / scale) + zero_point, qmin, qmax)  # the integer code
    return (q - zero_point) * scale
    # <<< SOLUTION


def sqnr_db(x: torch.Tensor, x_q: torch.Tensor) -> float:
    # >>> SOLUTION
    signal = x.double().pow(2).sum()
    noise = (x.double() - x_q.double()).pow(2).sum()
    if noise == 0:
        return float("inf")
    return float(10.0 * torch.log10(signal / noise))
    # <<< SOLUTION


def fake_quant(x: torch.Tensor, scale: torch.Tensor, zero_point: torch.Tensor, n_bits: int = 8) -> torch.Tensor:
    # >>> SOLUTION
    qmin, qmax = 0, 2**n_bits - 1
    scale, zero_point = scale.detach(), zero_point.detach()
    lo, hi = (qmin - zero_point) * scale, (qmax - zero_point) * scale  # representable range
    x_c = torch.maximum(torch.minimum(x, hi), lo)  # gradient 1 inside [lo, hi], 0 where clipped
    x_q = quantize_dequantize(x, scale, zero_point, n_bits)
    return x_c + (x_q - x_c).detach()  # value: x_q; gradient: that of x_c (clipped STE)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(numel) for everything; per-channel adds a reduction over the other axes.
# * The ~6 dB/bit rule: uniform rounding noise with step D has variance D^2 / 12. For a full-range
#   uniform signal on [-A, A], D = 2A / (2^b - 1) and signal power A^2 / 3, so SQNR = (2^b - 1)^2, i.e.
#   20 log10(2^b - 1) ~ 6.02 b dB. For Gaussian-like data the range is set by outliers, so SQNR is lower
#   and falls further when a few outliers stretch the range (LLM activation outlier channels): hence
#   clipping/percentile observers, per-channel scales, SmoothQuant/rotation tricks (QuaRot, SpinQuant).
# * Per-channel vs per-tensor: with one scale, channels with a small range get a step as large as the
#   largest channel's and are quantized to a handful of levels, or to 0. Aggregate SQNR hides this: it is
#   dominated by the high-energy channels. Always look at per-channel (or per-direction, un13) SQNR.
#   Per-channel for weights is standard (the scale folds into the output channel); for activations,
#   per-token or per-group scales.
# * Asymmetric (zero_point) vs symmetric (zero_point = 0, signed ints): symmetric is cheaper in integer
#   matmuls (no cross terms), asymmetric uses the range better for one-sided data (post-ReLU).
# * STE: round() has zero gradient almost everywhere, so QAT pretends it is the identity on the forward
#   value. The clipped version zeroes gradients where the clamp is active, so weights/activations
#   beyond the range get no push to grow further. LSQ (Esser et al. 2020) also learns the scale, with its
#   own gradient; PyTorch's fake_quantize_* masks on the rounded integer, which lets gradients through
#   up to half a step beyond each edge of our clamp (an immaterial difference).
# * Pitfalls: computing qparams with gradient tracking (scale becomes a function of x and the STE is
#   wrong); forgetting to include 0 in the range; zero_point not rounded (then 0.0 is not exact);
#   using floor instead of round (a biased noise of mean D/2, which shows up as a shift, not only noise);
#   SQNR with the variance instead of the power of x (differs when x has a large mean: state it).
# * Reliability angle (follow-ups):
#     - "Does quantization hurt calibration?" Not necessarily: rounding noise acts like a structured
#       perturbation of the logits; several studies report small calibration changes, sometimes gains.
#       Measure ECE/NLL before and after (un01), and OoD/selective metrics, not only accuracy.
#     - "Where does the noise go?" Roughly isotropic noise swamps the low-variance directions of the
#       representation first: the spectral view of un13.
#     - "PTQ vs QAT?" PTQ: calibrate ranges on a few hundred samples, no training (GPTQ/AWQ for LLM
#       weights). QAT: fake-quant in the forward pass with STE, fine-tune; needed below ~4 bits.
# * Related: un13 (spectral SQNR), un01 (calibration after quantization), un07 (OoD scores under quantization).
# <<< HIDE
