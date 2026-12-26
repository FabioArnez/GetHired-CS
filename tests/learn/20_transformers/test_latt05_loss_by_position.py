import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(scores, ids, pad):
    batch, time, _ = scores.shape
    out = []
    for t in range(time - 1):
        losses = []
        for b in range(batch):
            answer = int(ids[b, t + 1])
            if answer != pad:
                row = scores[b, t].tolist()
                top = max(row)
                losses.append(math.log(sum(math.exp(z - top) for z in row)) + top - row[answer])
        out.append(sum(losses) / len(losses) if losses else 0.0)
    return out


def check(scores, ids, pad):
    kept_scores, kept_ids = scores.clone(), ids.clone()
    got = m.loss_by_position(scores, ids, pad)
    label = f"scores {tuple(scores.shape)}, ids {ids.tolist()}, pad={pad}"
    assert isinstance(got, torch.Tensor), f"{label}: returned {type(got).__name__}, expected a tensor"
    want = torch.tensor(reference(scores, ids, pad), dtype=scores.dtype)
    assert got.shape == want.shape, f"{label}: the result has shape {tuple(got.shape)}, expected {tuple(want.shape)}"
    assert torch.allclose(got, want, atol=1e-6), f"{label}: returned {got.tolist()}, expected {want.tolist()}"
    assert torch.equal(scores, kept_scores) and torch.equal(ids, kept_ids), f"{label}: an input was changed"
    return got


def random_case(batch, time, vocab, seed, share_of_pad=0.0):
    g = torch.Generator().manual_seed(seed)
    scores = 3 * torch.randn(batch, time, vocab, generator=g, dtype=torch.float64)
    ids = torch.randint(1, vocab, (batch, time), generator=g)
    if share_of_pad:
        lengths = torch.randint(1, time + 1, (batch,), generator=g)
        ids[torch.arange(time) >= lengths[:, None]] = 0
    return scores, ids


def test_examples():
    ids = torch.tensor([[1, 2, 3], [2, 1, 0]])
    got = check(torch.zeros(2, 3, 4, dtype=torch.float64), ids, 0)
    want = torch.full((2,), math.log(4), dtype=torch.float64)
    assert torch.allclose(got, want), f"the first example gave {got.tolist()}, expected {want.tolist()}"


def test_only_padding_to_predict_gives_zero():
    got = check(torch.zeros(1, 3, 4, dtype=torch.float64), torch.tensor([[1, 0, 0]]), 0)
    assert got.tolist() == [0.0, 0.0], f"returned {got.tolist()}, expected [0.0, 0.0] (and not nan)"


def test_a_model_that_knows_the_next_token():
    # the scores name the token that follows: the loss is nearly 0. Without the shift it is about 20.
    ids = torch.tensor([[1, 2, 3, 4], [3, 1, 4, 2]])
    scores = torch.zeros(2, 4, 5, dtype=torch.float64)
    for b in range(2):
        for t in range(3):
            scores[b, t, ids[b, t + 1]] = 20.0
    got = check(scores, ids, 0)
    assert got.max().item() < 1e-6, f"every guess is right, but the losses are {got.tolist()}"


def test_random_without_padding():
    for seed, (batch, time, vocab) in enumerate([(2, 5, 7), (4, 3, 6), (1, 2, 3), (3, 6, 4)]):
        check(*random_case(batch, time, vocab, seed), 0)


def test_random_with_padding():
    for seed in range(30):
        check(*random_case(4, 6, 5, seed, share_of_pad=1.0), 0)


def test_another_pad_token():
    scores, ids = random_case(3, 5, 6, 7)
    ids[0, 3:] = 5
    ids[2, 2:] = 5
    ids[1][ids[1] == 5] = 1
    check(scores, ids, 5)
