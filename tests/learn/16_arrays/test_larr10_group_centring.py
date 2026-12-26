import warnings

import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(values, labels):
    values, labels = np.array(values), np.array(labels)
    kept_values, kept_labels = values.copy(), labels.copy()
    members = {}
    for v, g in zip(values.tolist(), labels.tolist()):
        members.setdefault(g, []).append(v)
    want = [v - sum(members[g]) / len(members[g]) for v, g in zip(values.tolist(), labels.tolist())]
    label = f"centre_by_group({kept_values.tolist()}, {kept_labels.tolist()})"
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        got = m.centre_by_group(values, labels)
    assert np.shape(got) == values.shape, f"{label} has shape {np.shape(got)}, expected {values.shape}"
    assert np.allclose(got, want), f"{label} returned {np.asarray(got).tolist()}, expected {want}"
    assert not caught, f"{label} gave a warning: {caught[0].message}"
    assert np.array_equal(values, kept_values), f"{label} changed its values to {values.tolist()}"
    assert np.array_equal(labels, kept_labels), f"{label} changed its labels to {labels.tolist()}"


def test_examples():
    check([1, 5, 3, 10], [0, 0, 0, 2])
    check([4, 7], [1, 0])
    check([1, 2], [3, 3])


def test_one_value():
    check([2.5], [0])
    check([2.5], [6])


def test_whole_numbers_with_a_fractional_mean():
    check([1, 2, 2, 0], [1, 1, 1, 0])


def test_numbers_that_do_not_occur():
    check([1.0, 3.0, 8.0], [7, 7, 2])


def test_random_groups():
    rng = np.random.default_rng(0)
    for _ in range(100):
        n = int(rng.integers(1, 25))
        check(rng.integers(-20, 21, size=n) / 2, rng.integers(0, 9, size=n))
