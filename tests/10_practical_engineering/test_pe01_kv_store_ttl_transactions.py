import math
import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)

KEYS = ["a", "ab", "abc", "b", "ba", "c"]
PREFIXES = ["", "a", "ab", "b", "c", "z"]


class Model:
    """Brute-force reference: a plain dict; begin() snapshots the whole dict, rollback() restores it."""

    def __init__(self):
        self.state = {}  # key -> (value, expires_at)
        self.saved = []  # snapshots taken by begin()

    def alive(self, k, t):
        e = self.state.get(k)
        return e is not None and t < e[1]

    def set_at(self, k, v, t, ttl=None):
        self.state[k] = (v, math.inf if ttl is None else t + ttl)

    def get_at(self, k, t):
        return self.state[k][0] if self.alive(k, t) else None

    def delete_at(self, k, t):
        if not self.alive(k, t):
            return False
        del self.state[k]
        return True

    def scan_at(self, p, t):
        return sorted((k, e[0]) for k, e in self.state.items() if k.startswith(p) and t < e[1])

    def begin(self):
        self.saved.append(dict(self.state))

    def commit(self):
        self.saved.pop()

    def rollback(self):
        self.state = self.saved.pop()


def run_random(seed, n_ops, ops, timed):
    """Apply random operations to the store and to Model and compare every result."""
    rng = random.Random(seed)
    s, ref = m.KVStore(), Model()
    t, log = 0, []
    for _ in range(n_ops):
        if timed:
            t += rng.choice([0, 0, 1, 1, 2])
        op, k, p = rng.choice(ops), rng.choice(KEYS), rng.choice(PREFIXES)
        where = f"(last ops: {log[-6:]})"
        if op == "set":
            v = str(rng.randint(0, 9))
            ttl = rng.choice([None, 1, 2, 3, 5]) if timed else None
            log.append(f"set_at({k!r}, {v!r}, {t}, ttl={ttl})" if timed else f"set({k!r}, {v!r})")
            s.set_at(k, v, t, ttl=ttl) if timed else s.set(k, v)
            ref.set_at(k, v, t, ttl)
        elif op == "get":
            got = s.get_at(k, t) if timed else s.get(k)
            want = ref.get_at(k, t)
            log.append(f"get{'_at' if timed else ''}({k!r}) -> {got!r}")
            assert got == want, f"get of {k!r} at t={t} returned {got!r}, expected {want!r} {where}"
        elif op == "delete":
            got = s.delete_at(k, t) if timed else s.delete(k)
            want = ref.delete_at(k, t)
            log.append(f"delete{'_at' if timed else ''}({k!r}) -> {got!r}")
            assert got == want, f"delete of {k!r} at t={t} returned {got!r}, expected {want} {where}"
        elif op == "scan":
            got = s.scan_at(p, t) if timed else s.scan(p)
            want = ref.scan_at(p, t)
            log.append(f"scan({p!r})")
            assert got == want, f"scan({p!r}) at t={t} returned {got!r}, expected {want!r} {where}"
        elif op == "begin":
            log.append("begin()")
            s.begin()
            ref.begin()
        else:  # commit / rollback
            log.append(f"{op}()")
            if ref.saved:
                getattr(s, op)()
                getattr(ref, op)()
            else:
                with pytest.raises(m.NoTransactionError):
                    getattr(s, op)()


def make_example_store():
    s = m.KVStore()
    s.set("user:1", "ada")
    s.set("user:2", "bob")
    s.set("team:1", "ml")
    return s


# ---- Level 1 --------------------------------------------------------------------------------------------


def test_level1_examples():
    s = make_example_store()
    assert s.get("user:1") == "ada"
    assert (s.delete("team:1"), s.delete("x")) == (True, False)
    assert s.get("team:1") is None


def test_level1_overwrite_missing_and_redelete():
    s = m.KVStore()
    assert s.get("k") is None, "get of a key never set should return None"
    s.set("k", "1")
    s.set("k", "2")
    assert s.get("k") == "2", "set on an existing key should overwrite its value"
    assert s.delete("k") is True
    assert s.delete("k") is False, "deleting an already deleted key should return False"
    assert s.get("k") is None
    s.set("k", "3")
    assert s.get("k") == "3", "a deleted key can be set again"


def test_level1_empty_string_is_a_value():
    s = m.KVStore()
    s.set("e", "")
    assert s.get("e") == "", "the value '' is stored, it is not 'absent' (avoid `if value:` checks)"
    assert s.delete("e") is True


def test_level1_stores_are_independent():
    s1, s2 = m.KVStore(), m.KVStore()
    s1.set("k", "v")
    assert s2.get("k") is None, "two KVStore instances share data: use instance attributes set in __init__"


def test_level1_random_against_dict():
    for seed in range(3):
        run_random(seed, 400, ["set", "get", "delete"], timed=False)


# ---- Level 2 --------------------------------------------------------------------------------------------


def test_level2_examples():
    s = make_example_store()
    assert s.scan("user:") == [("user:1", "ada"), ("user:2", "bob")]
    assert s.scan("") == [("team:1", "ml"), ("user:1", "ada"), ("user:2", "bob")], "'' matches every key"
    assert s.scan("zzz") == [], "no match should give an empty list"


def test_level2_sorted_by_key_not_insertion_order():
    s = m.KVStore()
    for k in ["b", "user:2", "a", "user:10", "ab"]:
        s.set(k, k.upper())
    got = s.scan("")
    assert isinstance(got, list) and all(isinstance(x, tuple) for x in got), f"expected a list of tuples, got {got!r}"
    assert [k for k, _ in got] == ["a", "ab", "b", "user:10", "user:2"], f"not sorted by key: {got!r}"


def test_level2_prefix_edge_cases():
    s = m.KVStore()
    for k in ["user", "user:1", "username", "use", "xuser"]:
        s.set(k, "v")
    assert [k for k, _ in s.scan("user")] == ["user", "user:1", "username"], "a key equal to the prefix matches"
    assert [k for k, _ in s.scan("user:")] == ["user:1"]
    s.delete("user:1")
    assert s.scan("user:") == [], "deleted keys must not appear in scan"


def test_level2_random_against_model():
    for seed in range(3):
        run_random(seed, 400, ["set", "delete", "scan", "get"], timed=False)


# ---- Level 3 --------------------------------------------------------------------------------------------


def test_level3_example_boundary_is_exclusive():
    t = m.KVStore()
    t.set_at("k", "v", 10, ttl=5)
    assert t.get_at("k", 10) == "v", "visible at the timestamp it was set"
    assert t.get_at("k", 14) == "v", "set at 10 with ttl 5: still visible at 14"
    assert t.get_at("k", 15) is None, "set at 10 with ttl 5 expires AT 15 (exclusive): must be gone at 15"
    assert t.get_at("k", 100) is None


def test_level3_ttl_one_is_visible_for_one_tick():
    t = m.KVStore()
    t.set_at("k", "v", 7, ttl=1)
    assert (t.get_at("k", 7), t.get_at("k", 8)) == ("v", None)


def test_level3_no_ttl_never_expires():
    t = m.KVStore()
    t.set_at("k", "v", 0)
    t.set_at("j", "w", 0, ttl=None)
    assert (t.get_at("k", 10**9), t.get_at("j", 10**9)) == ("v", "w")


def test_level3_overwrite_replaces_value_and_expiry():
    t = m.KVStore()
    t.set_at("k", "1", 0, ttl=5)
    t.set_at("k", "2", 3, ttl=10)  # new expiry 13, not 5
    assert t.get_at("k", 12) == "2" and t.get_at("k", 13) is None, "overwriting must replace the expiry"
    t.set_at("p", "1", 13, ttl=5)
    t.set_at("p", "2", 14)  # no ttl: permanent again
    assert t.get_at("p", 1000) == "2", "set_at without ttl should make the key permanent again"
    t.set_at("q", "1", 1000)
    t.set_at("q", "2", 1000, ttl=3)  # a permanent key can be given a ttl
    assert t.get_at("q", 1003) is None


def test_level3_expired_key_behaves_as_absent():
    t = m.KVStore()
    t.set_at("k", "v", 0, ttl=2)
    assert t.delete_at("k", 2) is False, "delete_at of an expired key should return False"
    assert t.get_at("k", 2) is None
    assert t.scan_at("", 2) == []
    t.set_at("k", "w", 3, ttl=1)
    assert (t.get_at("k", 3), t.get_at("k", 4)) == ("w", None), "an expired key can be set anew"


def test_level3_delete_at_alive_key():
    t = m.KVStore()
    t.set_at("k", "v", 0, ttl=10)
    assert t.delete_at("k", 5) is True
    assert t.get_at("k", 5) is None
    assert t.delete_at("k", 6) is False


def test_level3_scan_at_skips_expired_and_sorts():
    t = m.KVStore()
    t.set_at("c", "3", 0)
    t.set_at("a", "1", 0, ttl=2)
    t.set_at("b", "2", 1, ttl=5)
    assert t.scan_at("", 1) == [("a", "1"), ("b", "2"), ("c", "3")]
    assert t.scan_at("", 2) == [("b", "2"), ("c", "3")], "'a' expired at 0 + 2"
    assert t.scan_at("", 6) == [("c", "3")], "'b' expired at 1 + 5"


def test_level3_random_against_model():
    for seed in range(4):
        run_random(seed, 500, ["set", "set", "get", "delete", "scan"], timed=True)


# ---- Level 4 --------------------------------------------------------------------------------------------


def test_level4_example():
    u = m.KVStore()
    u.set("a", "1")
    u.begin()
    u.delete("a")
    u.set("b", "2")
    assert (u.get("a"), u.scan("")) == (None, [("b", "2")])
    u.rollback()
    assert (u.get("a"), u.get("b")) == ("1", None)


def test_level4_commit_keeps_rollback_discards():
    s = m.KVStore()
    s.set("a", "1")
    s.begin()
    s.set("a", "2")
    s.set("b", "x")
    assert s.get("a") == "2", "reads inside a transaction must see its own writes"
    s.commit()
    assert (s.get("a"), s.get("b")) == ("2", "x"), "commit should keep the changes"
    s.begin()
    s.set("a", "3")
    s.rollback()
    assert s.get("a") == "2", "rollback should restore the value from before begin()"


def test_level4_delete_then_commit_is_permanent():
    s = m.KVStore()
    s.set("a", "1")
    s.begin()
    assert s.delete("a") is True
    assert s.delete("a") is False, "a key deleted in the open transaction is no longer visible"
    s.commit()
    assert s.get("a") is None and s.scan("") == []
    s.begin()
    s.rollback()
    assert s.get("a") is None, "a committed delete must stay deleted"


def test_level4_set_and_delete_in_same_transaction():
    s = m.KVStore()
    s.set("a", "1")
    s.begin()
    s.set("a", "2")
    assert s.delete("a") is True
    assert s.get("a") is None, "deleted inside the transaction: the committed '1' must not show through"
    s.rollback()
    assert s.get("a") == "1"
    s.begin()
    s.set("n", "new")
    assert s.delete("n") is True
    s.commit()
    assert s.get("n") is None and s.scan("") == [("a", "1")]


def test_level4_nested_rollback_undoes_inner_only():
    s = m.KVStore()
    s.set("a", "1")
    s.begin()
    s.set("a", "2")
    s.begin()
    s.set("a", "3")
    s.delete("a")
    s.rollback()
    assert s.get("a") == "2", "rollback closes only the innermost transaction"
    s.commit()
    assert s.get("a") == "2"


def test_level4_inner_commit_then_outer_rollback():
    s = m.KVStore()
    s.set("a", "1")
    s.begin()
    s.begin()
    s.set("c", "x")
    s.delete("a")
    s.commit()  # merges into the outer transaction, NOT into the store
    assert (s.get("c"), s.get("a")) == ("x", None)
    s.rollback()
    assert (s.get("c"), s.get("a")) == (None, "1"), "outer rollback must undo changes committed by an inner one"


def test_level4_outer_delete_is_seen_by_inner_transaction():
    s = m.KVStore()
    s.set("a", "1")
    s.begin()
    s.delete("a")
    s.begin()
    assert s.get("a") is None, "a delete in an outer transaction must hide the key inside inner ones too"
    assert s.delete("a") is False
    s.set("a", "2")
    assert s.get("a") == "2"
    s.rollback()
    assert s.get("a") is None
    s.commit()
    assert s.get("a") is None


def test_level4_scan_merges_all_layers():
    s = m.KVStore()
    for k in ["a1", "a2", "b1"]:
        s.set(k, k)
    s.begin()
    s.set("a3", "A3")
    s.delete("a1")
    s.begin()
    s.set("a1", "new")
    s.delete("a2")
    assert s.scan("a") == [("a1", "new"), ("a3", "A3")]
    s.rollback()
    assert s.scan("a") == [("a2", "a2"), ("a3", "A3")]
    s.commit()
    assert s.scan("") == [("a2", "a2"), ("a3", "A3"), ("b1", "b1")]


def test_level4_no_open_transaction_raises():
    s = m.KVStore()
    s.set("a", "1")
    with pytest.raises(m.NoTransactionError):
        s.commit()
    with pytest.raises(m.NoTransactionError):
        s.rollback()
    s.begin()
    s.commit()
    with pytest.raises(m.NoTransactionError):
        s.commit()
    assert s.get("a") == "1", "a failed commit/rollback must not change the data"


def test_level4_transactions_with_ttl():
    t = m.KVStore()
    t.set_at("k", "v", 0, ttl=10)
    t.begin()
    t.set_at("j", "w", 2, ttl=3)  # expires at 5, whenever the commit happens
    assert t.get_at("j", 4) == "w"
    t.commit()
    assert t.get_at("j", 5) is None, "commit must not restart the ttl clock: expiry stays at 2 + 3"
    t.begin()
    assert t.delete_at("k", 6) is True
    assert t.scan_at("", 6) == []
    t.rollback()
    assert t.get_at("k", 7) == "v", "rollback should restore the deleted key with its original expiry"
    assert t.get_at("k", 10) is None
    t.begin()
    assert t.delete_at("k", 11) is False, "an expired key cannot be deleted, even in a transaction"
    t.rollback()


def test_level4_random_against_snapshot_model():
    ops = ["set", "set", "get", "delete", "scan", "begin", "commit", "rollback"]
    for seed in range(6):
        run_random(seed, 600, ops, timed=True)
