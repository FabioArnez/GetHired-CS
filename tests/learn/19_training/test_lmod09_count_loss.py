import math

import torch
from torch.distributions import Poisson

from gymlib.loader import load_for

m = load_for(__file__)


def close(got, want, label):
    assert isinstance(got, torch.Tensor), f"{label}: returned {type(got).__name__}, expected a tensor"
    assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.allclose(got, want, rtol=1e-5, atol=1e-6), f"{label}: returned {got.tolist()}, expected {want.tolist()}"


def make(g, shape):
    log_rate = 2 * torch.rand(shape, generator=g, dtype=torch.float64) - 0.5
    count = torch.randint(0, 6, shape, generator=g).double()
    return log_rate, count


def test_examples():
    got = m.poisson_nll(torch.zeros(1, 2), torch.tensor([[0.0, 1.0]]), reduction="none")
    close(got, torch.tensor([[1.0, 1.0]]), "log_rate [[0, 0]], count [[0, 1]], none")
    zeros, count = torch.zeros(2), torch.tensor([0.0, 4.0])
    close(m.poisson_nll(zeros, count), torch.tensor(1 + math.log(24) / 2), "log_rate [0, 0], count [0, 4], mean")
    close(m.poisson_nll(zeros, count, torch.tensor([1.0, 0.0])), torch.tensor(1.0), "the same with the weights [1, 0]")


def test_none_agrees_with_torch_distributions():
    g = torch.Generator().manual_seed(0)
    for shape in [(5,), (2, 3), (2, 3, 4)]:
        log_rate, count = make(g, shape)
        want = -Poisson(log_rate.exp()).log_prob(count)
        close(m.poisson_nll(log_rate, count, reduction="none"), want, f"shape {shape}, reduction none")


def test_sum_and_mean_without_weights():
    g = torch.Generator().manual_seed(1)
    log_rate, count = make(g, (3, 4))
    want = -Poisson(log_rate.exp()).log_prob(count)
    close(m.poisson_nll(log_rate, count, reduction="sum"), want.sum(), "shape (3, 4), reduction sum")
    close(m.poisson_nll(log_rate, count, reduction="mean"), want.mean(), "shape (3, 4), reduction mean")


def test_a_mask_leaves_cells_out_of_the_mean():
    g = torch.Generator().manual_seed(2)
    for _ in range(40):
        log_rate, count = make(g, (3, 5))
        mask = torch.rand(3, 5, generator=g) < 0.5
        mask[0, 0] = True
        want = -Poisson(log_rate.exp()).log_prob(count)[mask].mean()
        close(m.poisson_nll(log_rate, count, mask.double()), want, f"mask {mask.int().tolist()}, reduction mean")


def test_only_the_proportions_of_the_weights_matter():
    g = torch.Generator().manual_seed(3)
    log_rate, count = make(g, (4, 2))
    weight = torch.tensor([[1.0, 0.0], [2.0, 1.0], [0.5, 3.0], [1.0, 1.0]], dtype=torch.float64)
    want = (-Poisson(log_rate.exp()).log_prob(count) * weight).sum() / weight.sum()
    close(m.poisson_nll(log_rate, count, weight), want, f"weights {weight.tolist()}, mean")
    close(m.poisson_nll(log_rate, count, 10 * weight), want, "the same weights times 10, mean")


def test_tiny_rate_gives_a_finite_loss():
    # float32: exp(-200) is stored as 0, and the log of that is -inf. The loss is 3 * 200 + log(3!)
    got = m.poisson_nll(torch.tensor([-200.0]), torch.tensor([3.0]), reduction="none")
    close(got, torch.tensor([600 + math.log(6)]), "log_rate -200, count 3")


def test_whole_number_counts_and_the_gradient():
    log_rate = torch.tensor([0.0, 1.0, -1.0], requires_grad=True)
    count = torch.tensor([2, 0, 5])
    m.poisson_nll(log_rate, count, reduction="sum").backward()
    want = log_rate.detach().exp() - count
    assert torch.allclose(log_rate.grad, want), f"the gradient is {log_rate.grad.tolist()}, expected rate - count = {want.tolist()}"
