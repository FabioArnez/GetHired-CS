import numpy as np
import pytest
import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def calibrated_data(n=4000, c=10, scale=2.0, seed=0):
    """Logits z of a model that is calibrated by construction: labels are drawn from softmax(z)."""
    g = torch.Generator().manual_seed(seed)
    z = scale * torch.randn(n, c, generator=g, dtype=torch.float64)
    labels = torch.multinomial(z.softmax(dim=1), 1, generator=g).squeeze(1)
    return z, labels


def ece(logits, labels, n_bins=15):
    p = logits.softmax(dim=1)
    conf, pred = p.max(dim=1)
    correct = (pred == labels).double()
    edges = torch.linspace(0, 1, n_bins + 1, dtype=torch.float64)
    total = 0.0
    for lo, hi in zip(edges[:-1], edges[1:]):
        mask = (conf > lo) & (conf <= hi)
        if mask.any():
            total += mask.double().mean() * (correct[mask].mean() - conf[mask].mean()).abs()
    return float(total)


def nll(logits, labels, T):
    return F.cross_entropy(logits / T, labels).item()


@pytest.mark.parametrize("true_T", [2.0, 0.5])
def test_recovers_known_temperature(true_T):
    z, labels = calibrated_data(seed=1)
    T = m.fit_temperature(true_T * z, labels)
    assert isinstance(T, float), f"return a Python float, got {type(T)}"
    assert abs(T - true_T) / true_T < 0.1, f"logits scaled by {true_T} should give T close to {true_T}, got {T:.3f}"


def test_calibrated_model_gets_temperature_near_one():
    z, labels = calibrated_data(seed=2)
    T = m.fit_temperature(z, labels)
    assert abs(T - 1.0) < 0.1, f"an already calibrated model should get T close to 1, got {T:.3f}"


def test_minimizes_nll_compared_with_a_grid():
    z, labels = calibrated_data(n=2000, seed=3)
    logits = 3.0 * z
    T = m.fit_temperature(logits, labels)
    grid = np.exp(np.linspace(np.log(0.2), np.log(10.0), 400))
    best = min(nll(logits, labels, t) for t in grid)
    assert nll(logits, labels, T) <= best + 1e-4, (
        f"NLL at your T={T:.4f} is {nll(logits, labels, T):.5f}, but a grid search reaches {best:.5f}"
    )
    assert nll(logits, labels, T) < nll(logits, labels, 1.0)


def test_ece_drops_on_held_out_data():
    z, labels = calibrated_data(n=6000, seed=4)
    logits = 2.5 * z  # over-confident network
    val, test = slice(0, 3000), slice(3000, 6000)
    T = m.fit_temperature(logits[val], labels[val])
    before, after = ece(logits[test], labels[test]), ece(logits[test] / T, labels[test])
    assert after < 0.5 * before, f"test ECE before {before:.4f}, after scaling {after:.4f}"
    assert after < 0.03


def test_argmax_unchanged_inputs_untouched_and_no_grad_leak():
    z, labels = calibrated_data(n=1000, seed=5)
    logits = (2.0 * z).float().requires_grad_(True)
    before = logits.detach().clone()
    T = m.fit_temperature(logits, labels)
    assert T > 0
    assert torch.equal(logits.detach(), before), "fit_temperature must not modify the logits"
    assert logits.grad is None, "gradients leaked into the input logits: detach them"
    assert torch.equal((logits / T).argmax(1), logits.argmax(1)), "temperature scaling never changes argmax"
