import torch
import torch.nn.functional as F

from gymlib.loader import load_for

m = load_for(__file__)


def gen(seed):
    return torch.Generator().manual_seed(seed)


# ---------------------------------------------------------------- class_probabilities


def test_probabilities_match_softmax_over_classes():
    logits = torch.randn(5, 7, generator=gen(0))  # N != C
    p = m.class_probabilities(logits)
    assert p.shape == (5, 7)
    torch.testing.assert_close(p.sum(dim=1), torch.ones(5), msg="every row must sum to 1")
    torch.testing.assert_close(p, torch.softmax(logits, dim=1))


def test_probabilities_for_a_single_example():
    logits = torch.tensor([[2.0, 0.0, -1.0]])
    torch.testing.assert_close(m.class_probabilities(logits), torch.softmax(logits, dim=1))


def test_probabilities_do_not_depend_on_the_rest_of_the_batch():
    logits = torch.randn(6, 4, generator=gen(1))
    alone = m.class_probabilities(logits[:1])
    in_batch = m.class_probabilities(logits)[:1]
    torch.testing.assert_close(alone, in_batch, msg="an example's probabilities changed with its batch")


# ---------------------------------------------------------------- normalize_features


def test_normalize_matches_layer_norm():
    x = torch.randn(6, 4, generator=gen(2)) * 3.0 + torch.arange(4.0)  # N != D
    got = m.normalize_features(x)
    assert got.shape == (6, 4)
    torch.testing.assert_close(got, F.layer_norm(x, (4,), eps=1e-5), atol=1e-5, rtol=1e-5)


def test_normalize_rows_have_zero_mean_and_unit_variance():
    x = torch.randn(3, 8, generator=gen(3)) * 5.0 + 2.0
    got = m.normalize_features(x)
    torch.testing.assert_close(got.mean(dim=1), torch.zeros(3), atol=1e-5, rtol=0)
    torch.testing.assert_close(got.var(dim=1, unbiased=False), torch.ones(3), atol=1e-3, rtol=0)


def test_normalize_a_single_example():
    x = torch.tensor([[1.0, 2.0, 3.0, 6.0]])
    torch.testing.assert_close(m.normalize_features(x), F.layer_norm(x, (4,), eps=1e-5), atol=1e-5, rtol=1e-5)


# ---------------------------------------------------------------- fit_linear_regression


def linear_data(n=40, seed=4):
    x = torch.randn(n, 3, generator=gen(seed))
    w = torch.tensor([[1.5], [-2.0], [0.5]])
    return x, x @ w + 0.7, w


def test_regression_recovers_the_true_weights():
    x, y, w = linear_data()
    model, _ = m.fit_linear_regression(x, y)
    torch.testing.assert_close(model.weight.detach(), w.T, atol=1e-3, rtol=0, msg="learned weights")
    torch.testing.assert_close(model.bias.detach(), torch.tensor([0.7]), atol=1e-3, rtol=0, msg="learned bias")


def test_regression_loss_goes_to_zero():
    x, y, _ = linear_data(n=25, seed=5)
    _, losses = m.fit_linear_regression(x, y)
    var_y = y.var(unbiased=False).item()
    assert losses[-1] < 1e-4, f"final loss {losses[-1]:.4g} on noiseless data (var(y) = {var_y:.4g})"


def test_regression_losses_are_scalars_per_step():
    x, y, _ = linear_data(n=10, seed=6)
    _, losses = m.fit_linear_regression(x, y, steps=5)
    assert len(losses) == 5 and all(isinstance(v, float) for v in losses)
