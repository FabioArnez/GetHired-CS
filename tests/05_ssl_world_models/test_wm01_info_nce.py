import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def loop_reference(z_a, z_b, tau):
    """Explicit double loop in float64: 0.5 * (a->b CE + b->a CE)."""
    a = z_a.double() / z_a.double().norm(dim=1, keepdim=True)
    b = z_b.double() / z_b.double().norm(dim=1, keepdim=True)
    B = a.shape[0]
    s = [[float(a[i] @ b[j]) / tau for j in range(B)] for i in range(B)]
    row = col = 0.0
    for i in range(B):
        row += -s[i][i] + math.log(sum(math.exp(s[i][j]) for j in range(B)))
        col += -s[i][i] + math.log(sum(math.exp(s[j][i]) for j in range(B)))
    return 0.5 * (row + col) / B


def test_docstring_examples():
    z = torch.eye(4)
    loss, acc = m.info_nce(z, z, temperature=1.0)
    torch.testing.assert_close(loss, torch.tensor(math.log(1 + 3 * math.exp(-1.0))))
    assert float(acc) == 1.0
    loss, acc = m.info_nce(z, z, temperature=0.05)
    assert float(loss) < 1e-6, f"perfectly aligned orthogonal pairs at tau=0.05 should give ~0 loss, got {float(loss)}"
    assert float(acc) == 1.0


def test_matches_loop_reference():
    g = torch.Generator().manual_seed(0)
    for B, D, tau in [(5, 3, 0.1), (8, 16, 0.5), (3, 7, 1.0)]:
        z_a, z_b = torch.randn(B, D, generator=g), torch.randn(B, D, generator=g)
        loss, _ = m.info_nce(z_a, z_b, temperature=tau)
        assert loss.shape == (), f"loss must be a 0-dim tensor, got shape {tuple(loss.shape)}"
        want = loop_reference(z_a, z_b, tau)
        assert abs(float(loss) - want) < 1e-4, (
            f"B={B}, D={D}, tau={tau}: got {float(loss):.6f}, expected {want:.6f} "
            "(mean of the row-wise and column-wise cross-entropies on normalised embeddings)"
        )


def test_invariant_to_input_norms():
    g = torch.Generator().manual_seed(1)
    z_a, z_b = torch.randn(6, 4, generator=g), torch.randn(6, 4, generator=g)
    base, _ = m.info_nce(z_a, z_b)
    scaled, _ = m.info_nce(3.0 * z_a, 0.1 * z_b)
    torch.testing.assert_close(scaled, base, msg="rows must be L2-normalised before the dot products")


def test_symmetric_in_its_arguments():
    g = torch.Generator().manual_seed(2)
    z_a, z_b = torch.randn(7, 5, generator=g), torch.randn(7, 5, generator=g)
    torch.testing.assert_close(m.info_nce(z_a, z_b)[0], m.info_nce(z_b, z_a)[0],
                               msg="the symmetric loss averages both directions, so swapping inputs changes nothing")


def test_temperature_effect():
    z = torch.eye(5)
    losses = [float(m.info_nce(z, z, temperature=t)[0]) for t in (0.05, 0.2, 1.0, 5.0)]
    assert all(x < y for x, y in zip(losses, losses[1:])), (
        f"for aligned pairs the loss must grow with the temperature, got {losses}"
    )
    g = torch.Generator().manual_seed(3)
    z_a, z_b = torch.randn(10, 8, generator=g), torch.randn(10, 8, generator=g)
    big_tau, _ = m.info_nce(z_a, z_b, temperature=1e4)
    assert abs(float(big_tau) - math.log(10)) < 1e-3, f"tau -> infinity should give log(B) = {math.log(10):.4f}"


def test_accuracy():
    g = torch.Generator().manual_seed(4)
    z = torch.nn.functional.normalize(torch.randn(8, 32, generator=g), dim=1)
    z_b = z.clone()
    z_b[[0, 1]] = z_b[[1, 0]]  # swap two partners: rows 0 and 1 now retrieve the wrong item
    _, acc = m.info_nce(z, z_b)
    assert abs(float(acc) - 6 / 8) < 1e-6, f"two swapped pairs out of 8 -> acc 0.75, got {float(acc)}"
    assert not acc.requires_grad, "acc is a metric: compute it without grad"


def test_gradients_reach_both_inputs():
    g = torch.Generator().manual_seed(5)
    z_a = torch.randn(6, 4, generator=g, requires_grad=True)
    z_b = torch.randn(6, 4, generator=g, requires_grad=True)
    loss, _ = m.info_nce(z_a, z_b)
    loss.backward()
    assert z_a.grad is not None and z_a.grad.abs().sum() > 0
    assert z_b.grad is not None and z_b.grad.abs().sum() > 0
