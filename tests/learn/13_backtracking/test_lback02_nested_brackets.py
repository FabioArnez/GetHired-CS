import itertools

from gymlib.loader import load_for

m = load_for(__file__)

CATALAN = [1, 1, 2, 5, 14, 42, 132, 429, 1430, 4862]


def nested(s):
    """Is the string of brackets correctly nested? A counter of the brackets that are open."""
    depth = 0
    for ch in s:
        depth += 1 if ch == "(" else -1
        if depth < 0:
            return False
    return depth == 0


def brute(n):
    """Build every string of 2n brackets and keep the correctly nested ones."""
    return sorted(s for s in ("".join(chars) for chars in itertools.product("()", repeat=2 * n)) if nested(s))


def check(n):
    got = m.nestings(n)
    want = brute(n)
    assert isinstance(got, list) and all(isinstance(s, str) for s in got), (
        f"nestings({n}) must return a list of strings, got {got!r}"
    )
    assert sorted(got) == want, f"nestings({n}) returned {got!r}, expected (in any order) {want!r}"


def test_examples():
    check(1)
    check(2)
    check(3)
    check(0)


def test_one_pair():
    assert m.nestings(1) == ["()"], f'nestings(1) returned {m.nestings(1)!r}, expected ["()"]'


def test_no_pair_gives_the_empty_string():
    got = m.nestings(0)
    assert got == [""], f'nestings(0) returned {got!r}, expected [""]: one string, the empty one'


def test_never_closes_before_it_opens():
    got = m.nestings(2)
    assert ")(()" not in got and "())(" not in got, f"nestings(2) returned {got!r}: a string may not close a bracket that is not open"
    assert "(())" in got and "()()" in got, f'nestings(2) returned {got!r}, expected "(())" and "()()"'


def test_against_build_all_and_filter():
    for n in range(0, 7):
        check(n)


def test_larger_n():
    for n in (7, 8, 9):
        got = m.nestings(n)
        assert len(got) == CATALAN[n], f"nestings({n}) returned {len(got)} strings, expected {CATALAN[n]}"
        assert len(set(got)) == len(got), f"nestings({n}) returned some string twice"
        for s in got:
            assert len(s) == 2 * n and nested(s), f"nestings({n}) returned {s!r}, which is not {n} correctly nested pairs"
