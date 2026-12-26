import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(moved_to):
    """Look for the address before each one by scanning, and follow the moves one by one."""
    result = {}
    for first in moved_to:
        if any(target == first for target in moved_to.values()):
            continue
        address = first
        for _ in range(len(moved_to)):
            address = moved_to.get(address, address)
        result[first] = address
    return result


def check(moved_to):
    given = dict(moved_to)
    got = m.current_addresses(given)
    want = brute(moved_to)
    assert got == want, f"current_addresses({moved_to}) returned {got!r}, expected {want!r}"
    assert given == moved_to, f"current_addresses changed its input: {moved_to} became {given}"


def random_moves(rng, n):
    """n addresses in random order, cut into chains; the moves are shuffled."""
    names = [f"/{k}" for k in range(n)]
    rng.shuffle(names)
    moves = [(a, b) for a, b in zip(names, names[1:]) if rng.random() < 0.7]
    rng.shuffle(moves)
    return dict(moves)


def test_examples():
    check({"/blog": "/news", "/about": "/team", "/home": "/blog"})
    check({"/a": "/b"})
    check({})


def test_one_long_chain_in_any_order():
    check({"/a": "/b", "/b": "/c", "/c": "/d"})
    check({"/c": "/d", "/b": "/c", "/a": "/b"})
    check({"/b": "/c", "/a": "/b", "/c": "/d"})


def test_addresses_in_between_are_not_in_the_result():
    got = m.current_addresses({"/x": "/y", "/w": "/x"})
    assert got == {"/w": "/y"}, (
        f"expected only the original address /w with the current address /y, got {got!r} "
        "(the page went /w -> /x -> /y)"
    )


def test_several_short_chains():
    check({"/a": "/b", "/c": "/d", "/e": "/f"})
    check({"/a": "/b", "/c": "/d", "/d": "/e"})


def test_random_against_scanning():
    rng = random.Random(4)
    for _ in range(300):
        check(random_moves(rng, rng.randint(2, 12)))


def test_large_chain_is_followed_once():
    names = [f"/{k}" for k in range(100_000)]
    moved_to = dict(zip(names, names[1:]))
    got = m.current_addresses(moved_to)
    want = {names[0]: names[-1]}
    assert got == want, (
        f"for one chain of {len(moved_to)} moves expected {want}, got {len(got)} entries"
    )
