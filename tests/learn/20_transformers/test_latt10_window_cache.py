import math
import pickle

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def reference(items, query, value_size):
    """The mixture over `items`, a list of (key, value) as plain lists, worked out with loops."""
    if not items:
        return [0.0] * value_size
    scores = [sum(a * b for a, b in zip(key, query)) for key, _ in items]
    top = max(scores)
    amounts = [math.exp(s - top) for s in scores]
    return [sum(w * value[c] for w, (_, value) in zip(amounts, items)) / sum(amounts) for c in range(value_size)]


def compare(cache, items, query, value_size, label):
    got = cache.lookup(query)
    assert isinstance(got, torch.Tensor), f"{label}: lookup returned {type(got).__name__}, expected a tensor"
    assert tuple(got.shape) == (value_size,), f"{label}: lookup has shape {tuple(got.shape)}, expected {(value_size,)}"
    want = torch.tensor(reference(items, query.tolist(), value_size))
    assert torch.allclose(got, want, atol=1e-4), f"{label}: lookup({query.tolist()}) returned {got.tolist()}, expected {want.tolist()}"


def test_example():
    cache, one = m.WindowCache(2, 1, 1), torch.tensor([1.0])
    got = [cache.lookup(one).tolist()]
    for value in (10.0, 20.0, 40.0):
        cache.append(torch.tensor([0.0]), torch.tensor([value]))
        got.append([round(v, 4) for v in cache.lookup(one).tolist()])
    want = [[0.0], [10.0], [15.0], [30.0]]
    assert got == want, f"the lookups of the example returned {got}, expected {want}"


def test_against_all_tokens_of_the_window():
    gen = torch.Generator().manual_seed(0)
    for window, key_size, value_size in ((1, 2, 3), (3, 2, 4), (4, 3, 1), (5, 1, 2), (30, 3, 2)):
        cache, items = m.WindowCache(window, key_size, value_size), []
        for t in range(13):
            key, value = torch.randn(key_size, generator=gen), torch.randn(value_size, generator=gen)
            cache.append(key, value)
            items.append((key.tolist(), value.tolist()))
            query = 2 * torch.randn(key_size, generator=gen)
            compare(cache, items[-window:], query, value_size, f"window {window}, after {t + 1} tokens")


def test_rows_without_a_token_get_no_share():
    # one token in a cache with room for 8: it gets everything, although its score is far below 0
    cache = m.WindowCache(8, 2, 1)
    cache.append(torch.tensor([-3.0, 0.0]), torch.tensor([6.0]))
    compare(cache, [([-3.0, 0.0], [6.0])], torch.tensor([2.0, 1.0]), 1, "one token in a window of 8")


def test_the_caller_may_overwrite_its_tensors():
    cache = m.WindowCache(3, 2, 2)
    key, value, items = torch.zeros(2), torch.zeros(2), []
    for t in range(5):
        key[0], key[1], value[0], value[1] = t, -t, 10 * t, 1  # the same two tensors every time
        cache.append(key, value)
        items.append((key.tolist(), value.tolist()))
    key.fill_(99.0)
    value.fill_(99.0)
    compare(cache, items[-3:], torch.tensor([0.5, 0.25]), 2, "after the caller overwrote `key` and `value`")


def test_the_cache_does_not_grow():
    cache, gen = m.WindowCache(4, 8, 8), torch.Generator().manual_seed(1)
    sizes = []
    for count in (8, 600):
        for _ in range(count):
            cache.append(torch.randn(8, generator=gen), torch.randn(8, generator=gen))
        sizes.append(len(pickle.dumps(vars(cache))))
    assert sizes[1] < sizes[0] + 200, f"the attributes take {sizes[0]} bytes after 8 tokens and {sizes[1]} after 608; with window=4 they must not grow"
