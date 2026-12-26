import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def check(stream, channels):
    stream = np.array(stream)
    kept = stream.copy()
    got = m.separate(stream, channels)
    want = [[kept[i] for i in range(k, len(kept), channels)] for k in range(channels)]
    label = f"separate({kept.tolist()}, {channels})"
    assert isinstance(got, np.ndarray), f"{label} returned {type(got).__name__}, expected an array"
    assert got.shape == (channels, len(kept) // channels), f"{label} has shape {got.shape}, expected {(channels, len(kept) // channels)}"
    assert got.tolist() == np.array(want).tolist(), f"{label} returned {got.tolist()}, expected {np.array(want).tolist()}"
    assert np.array_equal(stream, kept), f"{label} changed its input to {stream.tolist()}"
    return stream, got


def test_examples():
    check([1, 10, 2, 20, 3, 30], 2)
    check([7, 8, 9], 3)
    check([4, 5, 6], 1)


def test_a_reshape_alone_is_not_enough():
    # 3 channels, 2 samples: reshape(3, 2) has the right shape and mixes the channels
    check([1, 10, 100, 2, 20, 200], 3)


def test_result_has_its_own_memory():
    stream, got = check([1, 10, 2, 20], 2)
    stream[0] = 999
    assert got[0, 0] == 1, "after a write into `stream` the result changed too: it is a view, and the task asks for a copy"


def test_random_streams():
    rng = np.random.default_rng(1)
    for _ in range(100):
        channels = int(rng.integers(1, 6))
        check(rng.integers(-99, 100, size=channels * int(rng.integers(1, 8))), channels)
