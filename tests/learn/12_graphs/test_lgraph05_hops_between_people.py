import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)

FRIENDS = {"ann": ["bo", "cy"], "bo": ["ann", "di"], "cy": ["ann"], "di": ["bo"], "ed": []}


def slow_hops(friends, a, b):
    """Reference without a queue: improve the numbers along every friendship until nothing changes."""
    far = len(friends) + 1
    best = {p: far for p in friends}
    best[a] = 0
    changed = True
    while changed:
        changed = False
        for p in friends:
            for q in friends[p]:
                if best[p] + 1 < best[q]:
                    best[q] = best[p] + 1
                    changed = True
    return best[b] if best[b] < far else -1


def check(friends, a, b):
    copy = {p: list(fs) for p, fs in friends.items()}
    got = m.hops(copy, a, b)
    want = slow_hops(friends, a, b)
    assert got == want, f"hops({friends}, {a!r}, {b!r}) returned {got!r}, expected {want!r}"


def random_friends(rng, n, p):
    people = [chr(ord("a") + i) for i in range(n)]
    friends = {x: [] for x in people}
    for i in range(n):
        for j in range(i + 1, n):
            if rng.random() < p:
                friends[people[i]].append(people[j])
                friends[people[j]].append(people[i])
    for x in people:
        rng.shuffle(friends[x])
    return friends


def test_examples():
    check(FRIENDS, "ann", "di")
    check(FRIENDS, "cy", "di")
    check(FRIENDS, "ann", "ann")
    check(FRIENDS, "ann", "ed")


def test_no_chain_gives_minus_one():
    two_groups = {"a": ["b"], "b": ["a"], "c": ["d"], "d": ["c"]}
    check(two_groups, "a", "d")
    check(two_groups, "c", "b")
    check({"a": [], "b": []}, "a", "b")


def test_same_person_is_zero_hops():
    check({"a": []}, "a", "a")
    check({"a": ["b"], "b": ["a"]}, "b", "b")


def test_the_shorter_of_two_chains():
    # a - b - c - d - e in a ring with a shortcut a - e: the long way round has 4 hops, the short one 1
    ring = {"a": ["b", "e"], "b": ["a", "c"], "c": ["b", "d"], "d": ["c", "e"], "e": ["d", "a"]}
    check(ring, "a", "e")
    check(ring, "a", "d")
    check(ring, "b", "e")
    # the first friend in the list leads the long way round
    lure = {"s": ["x", "t"], "x": ["s", "y"], "y": ["x", "t"], "t": ["y", "s"]}
    check(lure, "s", "t")
    check(lure, "s", "y")


def test_random_against_slow_reference():
    rng = random.Random(5)
    for _ in range(300):
        n = rng.randint(1, 8)
        friends = random_friends(rng, n, rng.choice([0.15, 0.3, 0.5]))
        people = list(friends)
        check(friends, rng.choice(people), rng.choice(people))


def test_large_ring_in_one_walk():
    n = 60_000
    name = str if langs.compiled() else int  # a compiled answer takes only the type of the stub
    friends = {name(i): [name((i - 1) % n), name((i + 1) % n)] for i in range(n)}
    got = m.hops(friends, name(0), name(n // 2))
    assert got == n // 2, f"on a ring of {n} people, the person opposite is {n // 2} hops away, got {got!r}"
    friends[name(n)] = []
    got = m.hops(friends, name(0), name(n))
    assert got == -1, f"a person without friends cannot be reached: expected -1, got {got!r}"
