import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)

NAMES = ["read", "write", "run", "share", "delete", "admin"]


def switches(perms, width):
    """The switches of `perms` as a list of booleans, position 0 first (worked out with arithmetic only)."""
    return [(perms // 2**k) % 2 == 1 for k in range(width)]


def from_switches(flags):
    return sum(2**k for k, on in enumerate(flags) if on)


def test_grant_examples():
    assert m.grant(0b0101, 1) == 7, f"grant(0b0101, 1) returned {m.grant(0b0101, 1)!r}, expected 7 (0b0111)"
    assert m.grant(0, 3) == 8, f"grant(0, 3) returned {m.grant(0, 3)!r}, expected 8 (0b1000)"


def test_grant_twice_changes_nothing():
    got = m.grant(0b0111, 1)
    assert got == 7, f"grant(0b0111, 1) returned {got!r} ({got:#b}), expected 7: the permission was held already"
    got = m.grant(m.grant(0b1000, 0), 0)
    assert got == 9, f"granting permission 0 twice to 0b1000 returned {got!r}, expected 9 (0b1001)"


def test_revoke_examples():
    assert m.revoke(0b0101, 0) == 4, f"revoke(0b0101, 0) returned {m.revoke(0b0101, 0)!r}, expected 4 (0b0100)"
    assert m.revoke(0b1111, 2) == 11, f"revoke(0b1111, 2) returned {m.revoke(0b1111, 2)!r}, expected 11 (0b1011)"


def test_revoke_what_is_not_held_changes_nothing():
    got = m.revoke(0b0100, 0)
    assert got == 4, f"revoke(0b0100, 0) returned {got!r} ({got:#b}), expected 4: the permission was not held"
    got = m.revoke(0b1000, 1)
    assert got == 8, f"revoke(0b1000, 1) returned {got!r} ({got:#b}), expected 8: the permission was not held"
    got = m.revoke(0, 5)
    assert got == 0, f"revoke(0, 5) returned {got!r}, expected 0"


def test_allowed_returns_a_bool():
    got = m.allowed(0b0101, 2)
    assert got is True, f"allowed(0b0101, 2) returned {got!r}, expected True (a bool, not the value of the switch)"
    got = m.allowed(0b0101, 1)
    assert got is False, f"allowed(0b0101, 1) returned {got!r}, expected False"
    got = m.allowed(0b0101, 0)
    assert got is True, f"allowed(0b0101, 0) returned {got!r}, expected True"
    got = m.allowed(0, 0)
    assert got is False, f"allowed(0, 0) returned {got!r}, expected False"


def test_allowed_looks_at_one_switch_only():
    # 0b0110 has switches 1 and 2 on; a test with `perms & k` would get these wrong
    for k, want in ((0, False), (1, True), (2, True), (3, False)):
        got = m.allowed(0b0110, k)
        assert got is want, f"allowed(0b0110, {k}) returned {got!r}, expected {want!r}"


def test_names_of_examples():
    got = m.names_of(0b0101, ["read", "write", "run", "share"])
    assert got == ["read", "run"], f"names_of(0b0101, [read, write, run, share]) returned {got!r}, expected ['read', 'run']"
    got = m.names_of(0, ["read", "write"])
    assert got == [], f"names_of(0, [read, write]) returned {got!r}, expected []"
    got = m.names_of(0b11, ["read", "write"])
    assert got == ["read", "write"], f"names_of(0b11, [read, write]) returned {got!r}, expected ['read', 'write']"


def test_names_of_ignores_switches_without_a_name():
    got = m.names_of(0b110110, ["read", "write", "run"])
    assert got == ["write", "run"], f"names_of(0b110110, [read, write, run]) returned {got!r}, expected ['write', 'run']"
    got = m.names_of(0b1000, [])
    assert got == [], f"names_of(0b1000, []) returned {got!r}, expected []"


def test_switches_up_to_63():
    # in C++ and Rust, a mask made from a 1 with 32 bits goes wrong from switch 31 on
    for k in (31, 32, 40, 63):
        top = 2**k
        got = m.grant(1, k)
        assert got == top + 1, f"grant(1, {k}) returned {got!r}, expected 2**{k} + 1"
        assert m.allowed(top, k) is True, f"allowed(2**{k}, {k}) should be True"
        assert m.allowed(top, k - 1) is False, f"allowed(2**{k}, {k - 1}) should be False"
        assert m.allowed(top, k % 32 if k > 32 else 0) is False, f"allowed(2**{k}, {k % 32 if k > 32 else 0}) should be False"
        got = m.revoke(2**64 - 1, k)
        assert got == 2**64 - 1 - top, f"revoke(2**64 - 1, {k}) returned {got!r}, expected 2**64 - 1 - 2**{k}"
    names = [f"p{k}" for k in range(64)]
    got = m.names_of(2**63 + 2**32 + 1, names)
    assert got == ["p0", "p32", "p63"], f"names_of(2**63 + 2**32 + 1, [p0, ..., p63]) returned {got!r}, expected p0, p32, p63"


@pytest.mark.not_for("cpp", "rust", reason="the numbers have 64 bits there")
def test_more_permissions_than_64():
    big = m.grant(0, 150)
    assert big == 2**150, f"grant(0, 150) returned {big!r}, expected 2**150"
    assert m.allowed(big, 150) is True, "allowed(2**150, 150) should be True"
    assert m.allowed(big, 149) is False, "allowed(2**150, 149) should be False"
    assert m.revoke(big + 1, 150) == 1, f"revoke(2**150 + 1, 150) returned {m.revoke(big + 1, 150)!r}, expected 1"


def test_random_grant_revoke_allowed():
    rng = random.Random(2)
    for _ in range(300):
        flags = [rng.random() < 0.5 for _ in range(10)]
        perms = from_switches(flags)
        k = rng.randrange(10)
        got = m.allowed(perms, k)
        assert got is flags[k], f"allowed({perms:#b}, {k}) returned {got!r}, expected {flags[k]!r}"
        want = from_switches(flags[:k] + [True] + flags[k + 1 :])
        got = m.grant(perms, k)
        assert got == want, f"grant({perms:#b}, {k}) returned {got!r}, expected {want} ({want:#b})"
        want = from_switches(flags[:k] + [False] + flags[k + 1 :])
        got = m.revoke(perms, k)
        assert got == want, f"revoke({perms:#b}, {k}) returned {got!r}, expected {want} ({want:#b})"


def test_random_names_of():
    rng = random.Random(3)
    for _ in range(300):
        perms = rng.randrange(0, 1 << 9)
        names = NAMES[: rng.randint(1, len(NAMES))]
        want = [name for name, on in zip(names, switches(perms, len(names))) if on]
        got = m.names_of(perms, list(names))
        assert got == want, f"names_of({perms:#b}, {names}) returned {got!r}, expected {want!r}"
