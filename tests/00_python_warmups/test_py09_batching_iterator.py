import itertools
import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def take(gen, limit=1000):
    """At most `limit` batches, so a buggy infinite generator fails instead of hanging."""
    return list(itertools.islice(gen, limit))


def test_examples():
    assert take(m.batched(range(7), 3)) == [[0, 1, 2], [3, 4, 5], [6]]
    assert take(m.batched(range(7), 3, drop_last=True)) == [[0, 1, 2], [3, 4, 5]]
    assert take(m.batched("abcd", 2)) == [["a", "b"], ["c", "d"]]
    assert take(m.batched([], 4)) == []
    assert m.num_batches(7, 3) == 3
    assert m.num_batches(7, 3, drop_last=True) == 2


def test_list_input_advances():
    got = take(m.batched([1, 2, 3, 4, 5], 2), limit=10)
    assert got == [[1, 2], [3, 4], [5]], (
        f"got {got[:4]}...: with a list input, did you call iter() once? islice on a list restarts at 0"
    )


def test_batches_are_independent_lists():
    got = take(m.batched(range(5), 2))
    assert got == [[0, 1], [2, 3], [4]], f"got {got}: are you reusing (and clearing) one list object?"
    assert all(type(b) is list for b in got), "each batch must be a list"


def test_is_lazy():
    consumed = []

    def source():
        for i in range(1000):
            consumed.append(i)
            yield i

    it = m.batched(source(), 4)
    assert iter(it) is it, "batched must return an iterator (use yield), not a list"
    assert next(it) == [0, 1, 2, 3]
    assert len(consumed) <= 5, f"producing the first batch read {len(consumed)} items: batched must be lazy"


def test_drop_last_exact_multiple():
    assert take(m.batched(range(6), 3, drop_last=True)) == [[0, 1, 2], [3, 4, 5]], "a full last batch is kept"
    assert take(m.batched(range(2), 3, drop_last=True)) == [], "only a partial batch: nothing is yielded"


def test_invalid_batch_size():
    for bad in (0, -2):
        with pytest.raises(ValueError):
            take(m.batched([1, 2, 3], bad))


def test_num_batches_is_exact_for_huge_counts():
    big = 10**18 + 1
    assert m.num_batches(big, 1) == big
    assert m.num_batches(big, 3) == (big + 2) // 3, "use integer ceiling division, not math.ceil of a float"
    assert m.num_batches(big, 10**18) == 2
    assert m.num_batches(0, 5) == 0 and m.num_batches(0, 5, drop_last=True) == 0


def test_random_against_manual_chunks():
    rng = random.Random(1)
    for _ in range(200):
        n_items, n = rng.randint(0, 30), rng.randint(1, 8)
        drop = rng.random() < 0.5
        items = list(range(n_items))
        want = [items[i : i + n] for i in range(0, n_items, n)]
        if drop and want and len(want[-1]) < n:
            want.pop()
        got = take(m.batched(iter(items), n, drop_last=drop))
        assert got == want, f"batched(range({n_items}), {n}, drop_last={drop}) = {got}"
        assert m.num_batches(n_items, n, drop) == len(want), f"num_batches({n_items}, {n}, {drop})"
