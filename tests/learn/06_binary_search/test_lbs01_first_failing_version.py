import math
import random

from gymlib.loader import load_for

m = load_for(__file__)


def run(n, first_bad):
    """Call first_failing on n versions of which `first_bad` is the first that fails (n + 1: none fails).
    Returns (result, number of calls of passes)."""
    calls = []

    def passes(v):
        assert isinstance(v, int) and 1 <= v <= n, f"passes({v!r}) was called, but the versions are numbered 1 to {n}"
        calls.append(v)
        return v < first_bad

    return m.first_failing(n, passes), len(calls)


def check(n, first_bad):
    want = first_bad if first_bad <= n else None
    got, _ = run(n, first_bad)
    told = f"versions {first_bad} to {n} fail" if first_bad <= n else "every version passes"
    assert got == want, f"first_failing({n}, passes) returned {got!r}, expected {want!r} ({told})"


def test_examples():
    check(6, 4)
    check(6, 1)
    check(6, 7)
    check(0, 1)


def test_every_version_passes_gives_none():
    for n in (1, 2, 3, 10, 1000):
        check(n, n + 1)


def test_only_the_last_version_fails():
    for n in (1, 2, 3, 10, 1000):
        check(n, n)


def test_every_boundary_of_short_histories():
    for n in range(0, 41):
        for first_bad in range(1, n + 2):
            check(n, first_bad)


def test_random_histories():
    rng = random.Random(11)
    for _ in range(300):
        n = rng.randint(1, 5000)
        check(n, rng.randint(1, n + 1))


def test_few_calls_on_a_million_versions():
    n = 1_000_000
    limit = math.ceil(math.log2(n)) + 2
    for first_bad in (1, 2, 333_333, 700_000, n, n + 1):
        want = first_bad if first_bad <= n else None
        got, calls = run(n, first_bad)
        assert got == want, f"first_failing({n}, passes) returned {got!r}, expected {want!r}"
        assert calls <= limit, (
            f"first_failing({n}, passes) called passes {calls} times when the first failure is {want!r}; "
            f"halving the range needs at most {limit} calls"
        )
