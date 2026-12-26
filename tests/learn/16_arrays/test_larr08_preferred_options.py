import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(scores, correct):
    scores, correct = np.array(scores, dtype=float), np.array(correct)
    kept = scores.copy()
    want = [sum(1 for s in row if s > row[c]) for row, c in zip(kept.tolist(), correct.tolist())]
    got = m.beaten_by(scores, correct)
    label = f"beaten_by({kept.tolist()}, {correct.tolist()})"
    assert np.shape(got) == (len(kept),), f"{label} has shape {np.shape(got)}, expected {(len(kept),)}"
    assert np.asarray(got).tolist() == want, f"{label} returned {np.asarray(got).tolist()}, expected {want}"
    assert np.array_equal(scores, kept), f"{label} changed its input to {scores.tolist()}"


def test_examples():
    check([[0.1, 0.7, 0.2], [0.5, 0.3, 0.2]], [1, 0])
    check([[0.1, 0.7, 0.2], [0.5, 0.3, 0.2]], [0, 2])
    check([[4, 4, 9]], [0])


def test_as_many_questions_as_options():
    # a square table: comparing with the numbers of the wrong rows would not raise an error
    check([[1, 2, 3], [30, 20, 10], [200, 300, 100]], [0, 1, 2])


def test_ties_do_not_count():
    check([[5, 5, 5, 5], [7, 5, 7, 5]], [2, 3])


def test_one_option():
    check([[3], [-1], [0]], [0, 0, 0])


def test_random_tables():
    rng = np.random.default_rng(1)
    for _ in range(100):
        questions, options = int(rng.integers(1, 8)), int(rng.integers(1, 7))
        scores = rng.integers(-3, 4, size=(questions, options))  # small whole numbers: many ties
        check(scores, rng.integers(0, options, size=questions))
