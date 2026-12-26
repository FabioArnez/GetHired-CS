import math

import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def reference(z_a, z_b, sim_w=25.0, var_w=25.0, cov_w=1.0, gamma=1.0, eps=1e-4):
    """Written the way the official VICReg code does it, in float64."""
    x, y = z_a.double(), z_b.double()
    N, D = x.shape
    inv = F.mse_loss(x, y)
    x, y = x - x.mean(0), y - y.mean(0)
    std_x, std_y = torch.sqrt(x.var(0) + eps), torch.sqrt(y.var(0) + eps)
    var = F.relu(gamma - std_x).mean() / 2 + F.relu(gamma - std_y).mean() / 2
    cov_x, cov_y = x.T @ x / (N - 1), y.T @ y / (N - 1)
    off = ~torch.eye(D, dtype=torch.bool)
    cov = cov_x[off].pow(2).sum() / D + cov_y[off].pow(2).sum() / D
    return sim_w * inv + var_w * var + cov_w * cov, inv, var, cov


def as_floats(out):
    assert isinstance(out, tuple) and len(out) == 4, "return (total, inv, var, cov)"
    return [float(t) for t in out]


def test_hand_checkable_variance():
    z = torch.tensor([[0.0], [1.0]])
    total, inv, var, cov = as_floats(m.vicreg_loss(z, z.clone()))
    want_var = 1 - math.sqrt(0.5 + 1e-4)
    assert inv == 0.0, "identical inputs -> invariance term 0"
    assert abs(var - want_var) < 1e-6, (
        f"z = [[0], [1]]: unbiased var = 0.5, expected var term {want_var:.6f}, got {var:.6f} "
        "(biased variance would give 0.4999)"
    )
    assert cov == 0.0, "D = 1 has no off-diagonal covariance entries"
    assert abs(total - 25 * want_var) < 1e-5


def test_hand_checkable_covariance():
    z = torch.tensor([[1.0, 1.0], [-1.0, -1.0]])
    _, _, var, cov = as_floats(m.vicreg_loss(z, z.clone()))
    assert abs(cov - 8.0) < 1e-5, f"C = [[2, 2], [2, 2]] per branch -> 4 per branch, 8 in total; got {cov}"
    assert var == 0.0, f"std = sqrt(2 + eps) > 1 in every dimension -> var term 0, got {var}"


def test_matches_reference_on_random_inputs():
    g = torch.Generator().manual_seed(0)
    for N, D in [(16, 4), (32, 8), (5, 3)]:
        z_a = 0.7 * torch.randn(N, D, generator=g)
        z_b = z_a + 0.3 * torch.randn(N, D, generator=g) + 0.5
        got = as_floats(m.vicreg_loss(z_a, z_b))
        want = [float(t) for t in reference(z_a, z_b)]
        for name, a, b in zip(["total", "inv", "var", "cov"], got, want):
            assert abs(a - b) < 1e-4 * max(1.0, abs(b)), f"N={N}, D={D}: {name} = {a:.6f}, expected {b:.6f}"


def test_custom_weights():
    g = torch.Generator().manual_seed(1)
    z_a, z_b = torch.randn(12, 5, generator=g) * 0.5, torch.randn(12, 5, generator=g) * 0.5
    total, inv, var, cov = as_floats(m.vicreg_loss(z_a, z_b, sim_w=2.0, var_w=3.0, cov_w=4.0, gamma=2.0))
    want = [float(t) for t in reference(z_a, z_b, 2.0, 3.0, 4.0, gamma=2.0)]
    assert abs(total - want[0]) < 1e-4 and abs(var - want[2]) < 1e-5, "use the weights and gamma arguments"


def test_collapse_maximises_variance_term():
    collapsed = torch.ones(16, 6) * 0.3
    _, _, var_c, cov_c = as_floats(m.vicreg_loss(collapsed, collapsed.clone()))
    assert abs(var_c - (1 - 0.01)) < 1e-6, f"complete collapse: std = sqrt(eps) = 0.01, var term 0.99; got {var_c}"
    assert cov_c < 1e-10, "a constant batch has zero covariance"
    healthy = torch.randn(16, 6, generator=torch.Generator().manual_seed(2))
    _, _, var_h, _ = as_floats(m.vicreg_loss(healthy, healthy.clone()))
    assert var_h < var_c


def test_whitened_embeddings_have_zero_var_and_cov_terms():
    g = torch.Generator().manual_seed(3)
    N, D = 64, 8
    x = torch.randn(N, D, generator=g, dtype=torch.float64)
    x = x - x.mean(0)
    U, _, Vh = torch.linalg.svd(x, full_matrices=False)
    z = (math.sqrt(N - 1) * U @ Vh).float()  # sample covariance exactly the identity
    _, _, var, cov = as_floats(m.vicreg_loss(z, z.clone()))
    assert var < 1e-6, f"unit-std dimensions should give var term 0, got {var}"
    assert cov < 1e-8, f"decorrelated dimensions should give cov term 0, got {cov}"


def test_differentiable():
    g = torch.Generator().manual_seed(4)
    z_a = torch.randn(10, 4, generator=g).mul(0.1).requires_grad_()
    z_b = torch.randn(10, 4, generator=g).requires_grad_()
    total = m.vicreg_loss(z_a, z_b)[0]
    total.backward()
    assert torch.isfinite(z_a.grad).all() and z_a.grad.abs().sum() > 0
