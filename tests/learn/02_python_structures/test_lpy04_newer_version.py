import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(a, b):
    xs, ys = a.split("."), b.split(".")
    for i in range(max(len(xs), len(ys))):
        x = int(xs[i]) if i < len(xs) else 0
        y = int(ys[i]) if i < len(ys) else 0
        if x != y:
            return -1 if x < y else 1
    return 0


def check(a, b):
    got = m.compare_versions(a, b)
    want = brute(a, b)
    assert got == want, f"compare_versions({a!r}, {b!r}) returned {got!r}, expected {want!r}"


def test_examples():
    check("1.2", "1.10")
    check("2.0", "1.9.9")
    check("1.2", "1.2.0")
    check("1.05", "1.5")
    check("3", "3.0.1")
    check("7", "7")


def test_numbers_are_not_compared_as_text():
    check("1.10", "1.9")
    check("9", "10")
    check("2.100.3", "2.99.4")


def test_missing_numbers_count_as_zero():
    check("1", "1.0.0.0")
    check("1.0.0", "1")
    check("4.2.0.0", "4.2")
    check("0", "0.0")


def test_longer_version_with_a_real_extra_number():
    check("1.2", "1.2.0.1")
    check("1.2.0.1", "1.2")
    check("5", "5.0.0.3")


def test_leading_zeros():
    check("01.002", "1.2")
    check("1.010", "1.9")
    check("000", "0")


def test_both_orders_give_opposite_answers():
    for a, b in (("1.2", "1.10"), ("3.0.1", "3"), ("2", "10")):
        ab, ba = m.compare_versions(a, b), m.compare_versions(b, a)
        assert (ab, ba) in ((-1, 1), (1, -1)), (
            f"compare_versions({a!r}, {b!r}) returned {ab!r} and compare_versions({b!r}, {a!r}) returned {ba!r}: "
            "expected -1 one way round and 1 the other"
        )


def test_random_against_number_by_number():
    rng = random.Random(8)

    def version():
        pieces = []
        for _ in range(rng.randint(1, 5)):
            number = rng.choice([0, 0, 1, 2, 9, 10, 11, 100])
            pieces.append("0" * rng.randint(0, 2) + str(number))
        return ".".join(pieces)

    for _ in range(400):
        check(version(), version())


def test_large_versions():
    n = 300_000
    shared = ".".join(str(i % 50) for i in range(n))
    cases = [
        (shared + ".9", shared + ".10", -1),  # equal until the very last number
        (shared + ".0.0", shared, 0),  # only zeros at the end differ
        (shared + ".0.1", shared, 1),
    ]
    start = time.perf_counter()
    got = [m.compare_versions(a, b) for a, b, _ in cases]
    elapsed = time.perf_counter() - start
    want = [w for _, _, w in cases]
    assert got == want, f"on versions of {n} numbers that differ only at the end: returned {got}, expected {want}"
    assert elapsed < 1.5, (
        f"compare_versions took {elapsed:.2f} s on versions of {n} numbers, expected a fraction of a second: "
        "is something removed from the front of a list or a string in a loop?"
    )
