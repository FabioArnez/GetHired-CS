import math
import random

from gymlib.loader import load_for

m = load_for(__file__)
NAN = float("nan")


def counted(losses, min_gain):
    """The epochs that count, found by looking for the next one again and again."""
    out = [0]
    while True:
        later = [e for e in range(out[-1] + 1, len(losses)) if losses[out[-1]] - losses[e] > min_gain]
        if not later:
            return out
        out.append(later[0])


def reference(losses, patience, min_gain):
    last = len(losses) - 1
    marks = counted(losses, min_gain)
    for here, after in zip(marks, marks[1:] + [len(losses) + patience]):
        if after - here > patience:  # `patience` epochs between two that count: training stops there
            last = min(here + patience, last)
            break
    run = [e for e in range(last + 1) if not math.isnan(losses[e])]
    return last, min(run, key=lambda e: (losses[e], e))


def check(losses, patience, min_gain):
    given = list(losses)
    got = m.stop_and_keep(losses, patience, min_gain)
    want = reference(given, patience, min_gain)
    assert tuple(got) == want, f"stop_and_keep({given}, patience={patience}, min_gain={min_gain}) returned {got}, expected {want}"
    assert repr(losses) == repr(given), f"stop_and_keep changed its input {given} to {losses}"


def test_examples():
    for losses, patience, min_gain, want in (
        ([5, 4, 3, 3.5, 3.25, 1], 2, 0, (4, 2)),
        ([5, 4, 3.75, 3.5, 1], 2, 0.5, (3, 3)),
        ([5, 4, 3], 2, 0, (2, 2)),
    ):
        got = m.stop_and_keep(losses, patience=patience, min_gain=min_gain)
        assert tuple(got) == want, f"stop_and_keep({losses}, patience={patience}, min_gain={min_gain}) returned {got}, expected {want}"
        assert reference(losses, patience, min_gain) == want


def test_small_steps_add_up():
    check([4, 3.75, 3.5, 3.25, 3, 2.75, 2.5], 3, 0.5)  # 3.25 is 0.75 below 4, so it counts
    check([4, 3.75, 3.5, 3.25, 3, 2.75, 2.5], 2, 0.5)


def test_exactly_min_gain_is_not_enough():
    check([4, 3.5, 3.5, 1], 2, 0.5)
    check([4, 4, 4, 1], 2, 0)


def test_one_epoch_and_patience_one():
    check([3], 1, 0)
    check([3, 3.5, 1], 1, 0)
    check([3, 2, 1], 1, 0)


def test_nan():
    check([3, NAN, 2, NAN, NAN, 1], 2, 0)
    check([3, NAN, NAN, NAN], 5, 0)


def test_random_lists():
    rng = random.Random(0)
    for _ in range(500):
        losses = [rng.randint(0, 24) / 4 for _ in range(rng.randint(1, 12))]
        for e in range(1, len(losses)):
            if rng.random() < 0.05:
                losses[e] = NAN
        check(losses, rng.randint(1, 4), rng.choice([0, 0.25, 0.5, 1]))


def test_slowly_falling_losses():
    rng = random.Random(1)
    for _ in range(300):
        level, losses = 20.0, []
        for _ in range(14):
            level += rng.choice([-1, -0.5, -0.25, 0, 0.25])
            losses.append(level)
        check(losses, rng.randint(1, 5), rng.choice([0, 0.25, 0.75, 1.5]))
