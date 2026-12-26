import random

from gymlib.loader import load_for

m = load_for(__file__)


def padded_cells(lengths, batch):
    return len(batch) * max((lengths[i] for i in batch), default=0)


def reference(lengths, order, max_cells):
    """Slow and plain: try each batch with the newcomer and count its cells from scratch."""
    batches = []
    for i in order:
        if batches and padded_cells(lengths, batches[-1] + [i]) <= max_cells:
            batches[-1].append(i)
        else:
            batches.append([i])
    return batches


def check(lengths, order, max_cells):
    got = m.batches_within(list(lengths), list(order), max_cells)
    want = reference(lengths, order, max_cells)
    label = f"batches_within({lengths}, {order}, {max_cells})"
    cells = [padded_cells(lengths, b) for b in got]
    assert max(cells, default=0) <= max_cells, f"{label} = {got}: these batches take {cells} cells, allowed are {max_cells}"
    assert got == want, f"{label} returned {got}, expected {want}"


def test_examples():
    lengths = [3, 5, 2, 9, 1]
    assert m.batches_within(lengths, [0, 1, 2, 3, 4], 12) == [[0, 1], [2], [3], [4]]
    assert m.batches_within(lengths, [4, 2, 0, 1, 3], 12) == [[4, 2, 0], [1], [3]]


def test_a_long_newcomer_makes_all_rows_longer():
    # 1 + 1 + 1 + 6 = 9 real tokens, but 4 * 6 = 24 cells after padding
    check([1, 1, 1, 6], [0, 1, 2, 3], 10)


def test_exactly_full_is_allowed():
    check([4, 4, 4, 4], [0, 1, 2, 3], 8)
    check([5], [0], 5)


def test_everything_fits_into_one_batch():
    check([2, 0, 3], [2, 0, 1], 100)


def test_random_lengths_and_orders():
    rng = random.Random(0)
    for _ in range(300):
        lengths = [rng.randint(0, 9) for _ in range(rng.randint(1, 12))]
        order = list(range(len(lengths)))
        rng.shuffle(order)
        check(lengths, order, rng.randint(9, 30))


def test_no_examples_and_a_long_list():
    n = 100_000
    got = m.batches_within([7] * n, list(range(n)), 70)
    assert len(got) == n // 10, f"{n} examples of length 7 with 70 cells per batch gave {len(got)} batches, expected {n // 10}"
    assert m.batches_within([], [], 5) == [], "without examples there are no batches"
