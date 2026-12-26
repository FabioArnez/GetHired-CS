import torch

from gymlib.loader import load_for

m = load_for(__file__)


def rand(*shape, seed):
    return torch.randn(*shape, generator=torch.Generator().manual_seed(seed))


def reference(scores, bias):
    heads, time, _ = scores.shape
    reach = (bias.shape[1] - 1) // 2
    out = scores.clone()
    for h in range(heads):
        for i in range(time):
            for j in range(time):
                d = max(-reach, min(reach, j - i))
                out[h, i, j] += bias[h, reach + d]
    return out


def check(scores, bias):
    kept_scores, kept_bias = scores.clone(), bias.clone()
    got = m.add_distance_bias(scores, bias)
    label = f"add_distance_bias with scores {tuple(scores.shape)} and bias = {kept_bias.tolist()}"
    assert isinstance(got, torch.Tensor), f"{label} returned {type(got).__name__}, expected a tensor"
    assert got.shape == scores.shape, f"{label} has shape {tuple(got.shape)}, expected {tuple(scores.shape)}"
    want = reference(kept_scores, kept_bias)
    assert torch.allclose(got, want, atol=1e-5), f"{label} added\n{(got - kept_scores).tolist()}\nexpected\n{(want - kept_scores).tolist()}"
    assert torch.equal(scores, kept_scores), f"{label} changed `scores`"
    assert torch.equal(bias, kept_bias), f"{label} changed `bias`"


def test_example():
    got = m.add_distance_bias(torch.zeros(1, 4, 4), torch.tensor([[5.0, 0.0, 7.0]]))
    want = [[[0.0, 7.0, 7.0, 7.0], [5.0, 0.0, 7.0, 7.0], [5.0, 5.0, 0.0, 7.0], [5.0, 5.0, 5.0, 0.0]]]
    assert got.tolist() == want, f"the example returned {got.tolist()}, expected {want}"


def test_before_and_behind_are_different():
    # only the number for "one place before" is not zero: it belongs under the main diagonal
    check(torch.zeros(1, 3, 3), torch.tensor([[0.0, 9.0, 0.0, 0.0, 0.0]]))


def test_text_shorter_than_the_reach():
    check(rand(2, 3, 3, seed=0), rand(2, 11, seed=1))
    check(rand(3, 1, 1, seed=2), rand(3, 5, seed=3))


def test_reach_zero_gives_every_pair_the_same_number():
    check(rand(2, 4, 4, seed=4), torch.tensor([[1.0], [-2.0]]))


def test_random():
    gen = torch.Generator().manual_seed(5)
    for n in range(30):
        heads, time = (int(torch.randint(1, 8, (), generator=gen)) for _ in range(2))
        reach = int(torch.randint(0, 5, (), generator=gen))
        check(rand(heads, time, time, seed=10 + n), rand(heads, 2 * reach + 1, seed=100 + n))


def test_gradients_reach_the_bias():
    bias = torch.zeros(2, 5, requires_grad=True)
    m.add_distance_bias(torch.zeros(2, 4, 4), bias).sum().backward()
    assert bias.grad is not None, "after backward() the bias has no gradient"
    want = [[3.0, 3.0, 4.0, 3.0, 3.0]] * 2  # how many of the 4 * 4 pairs use each number: 1 + 2, 3, 4, 3, 2 + 1
    assert bias.grad.tolist() == want, f"for 4 positions and reach 2 bias.grad is {bias.grad.tolist()}, expected {want}"
