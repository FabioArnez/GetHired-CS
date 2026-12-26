import math
import random

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def make_records(n, version=1, prefix="r"):
    return [m.Record(f"{prefix}{i}", {"value": i, "v": version}, version) for i in range(n)]


def make_client(db, **kw):
    """Client with a fake sleep (records delays, never waits) and a seeded rng."""
    sleeps = []
    kw.setdefault("sleep", sleeps.append)
    kw.setdefault("rng", random.Random(0))
    kw.setdefault("jitter", 0.0)
    return m.SyncClient(db, **kw), sleeps


def expected_rows(records):
    return {r.id: (r.payload, r.version) for r in records}


def ids(records):
    return [r.id for r in records]


def call_ids(db):
    return [call_ids for _, call_ids in db.calls]


def assert_no_duplicate_writes(db):
    seen = set()
    for write in db.log:
        assert write not in seen, f"(id, version) = {write} was applied twice; db.log = {db.log}"
        seen.add(write)


# ----------------------------------------------------------------------------- Level 1
def test_level1_docstring_example():
    db = m.MockDB(script=["fail", "ok"])
    sleeps = []
    c = m.SyncClient(db, batch_size=2, jitter=0.0, sleep=sleeps.append)
    recs = [m.Record("a", {"x": 1}, 1), m.Record("b", {"x": 2}, 1), m.Record("c", {"x": 3}, 1)]
    assert c.sync(recs) == m.SyncReport(pushed=["a", "b", "c"], failed=[])
    assert db.calls == [("batch_upsert", ["a", "b"]), ("batch_upsert", ["a", "b"]), ("batch_upsert", ["c"])]
    assert sleeps == pytest.approx([0.1])
    assert c.sync(recs) == m.SyncReport(pushed=[], failed=[])
    assert len(db.calls) == 3, f"second sync of unchanged records made calls: {db.calls[3:]}"


def test_level1_first_sync_pushes_everything():
    db = m.MockDB()
    c, _ = make_client(db)
    recs = make_records(5)
    report = c.sync(recs)
    assert sorted(report.pushed) == sorted(ids(recs)), f"pushed = {report.pushed}"
    assert report.failed == [], f"failed = {report.failed} although the DB never fails"
    assert db.rows == expected_rows(recs)


def test_level1_unchanged_records_cause_no_calls():
    db = m.MockDB()
    c, _ = make_client(db)
    recs = make_records(4)
    c.sync(recs)
    n_calls = len(db.calls)
    report = c.sync(recs)
    assert report.pushed == [] and report.failed == [], f"re-sync of unchanged records: {report}"
    assert len(db.calls) == n_calls, f"unexpected calls on re-sync: {db.calls[n_calls:]}"


def test_level1_only_newer_versions_are_pushed():
    db = m.MockDB()
    c, _ = make_client(db)
    recs = [m.Record("a", "a1", 1), m.Record("b", "b3", 3), m.Record("c", "c1", 1)]
    c.sync(recs)
    # b bumped, c now OLDER than what the remote acknowledged, d brand new.
    recs2 = [m.Record("a", "a1", 1), m.Record("b", "b4", 4), m.Record("c", "c0", 0), m.Record("d", "d1", 1)]
    report = c.sync(recs2)
    assert sorted(report.pushed) == ["b", "d"], f"expected only ['b', 'd'] to be pushed, got {report.pushed}"
    assert db.rows == {"a": ("a1", 1), "b": ("b4", 4), "c": ("c1", 1), "d": ("d1", 1)}
    assert db.log == [("a", 1), ("b", 3), ("c", 1), ("b", 4), ("d", 1)], f"db.log = {db.log}"


def test_level1_empty_input():
    db = m.MockDB()
    c, _ = make_client(db)
    assert c.sync([]) == m.SyncReport(pushed=[], failed=[])
    assert db.calls == []


# ----------------------------------------------------------------------------- Level 2
@pytest.mark.parametrize("n, batch_size", [(7, 3), (6, 3), (1, 5), (5, 1), (10, 100)])
def test_level2_consecutive_batches_in_input_order(n, batch_size):
    db = m.MockDB()
    c, _ = make_client(db, batch_size=batch_size)
    recs = make_records(n)
    c.sync(recs)
    want = [ids(recs[i : i + batch_size]) for i in range(0, n, batch_size)]
    assert call_ids(db) == want, f"n={n}, batch_size={batch_size}: calls {call_ids(db)}, expected {want}"
    assert len(db.calls) == math.ceil(n / batch_size)
    assert all(method == "batch_upsert" for method, _ in db.calls), f"use db.batch_upsert: {db.calls}"
    assert db.rows == expected_rows(recs)


def test_level2_only_changed_records_are_batched():
    db = m.MockDB()
    c, _ = make_client(db, batch_size=3)
    recs = make_records(10)
    c.sync(recs)
    db.calls.clear()
    bumped = {1, 4, 5, 8}
    recs2 = [m.Record(r.id, {"new": True}, r.version + 1) if i in bumped else r for i, r in enumerate(recs)]
    report = c.sync(recs2)
    assert call_ids(db) == [["r1", "r4", "r5"], ["r8"]], f"calls = {call_ids(db)}"
    assert sorted(report.pushed) == ["r1", "r4", "r5", "r8"]
    assert db.rows == expected_rows(recs2)


@pytest.mark.parametrize("kw", [{"batch_size": 0}, {"batch_size": -2}, {"max_retries": -1}])
def test_level2_invalid_config_raises(kw):
    with pytest.raises(ValueError):
        m.SyncClient(m.MockDB(), **kw)


# ----------------------------------------------------------------------------- Level 3
def test_level3_backoff_delay_without_jitter():
    c, _ = make_client(m.MockDB(), base_delay=0.1, max_delay=5.0, jitter=0.0)
    got = [c.backoff_delay(r) for r in range(1, 8)]
    assert got == pytest.approx([0.1, 0.2, 0.4, 0.8, 1.6, 3.2, 5.0]), f"backoff_delay(1..7) = {got}"
    assert c.backoff_delay(10_000) == pytest.approx(5.0), "huge retry numbers must stay capped (no overflow)"


def test_level3_jitter_stays_in_range_and_uses_injected_rng():
    delays = []
    for _ in range(2):
        c, _ = make_client(m.MockDB(), base_delay=0.5, max_delay=3.0, jitter=0.5, rng=random.Random(123))
        delays.append([c.backoff_delay(r) for r in range(1, 30)])
    assert delays[0] == delays[1], "same rng seed must give the same delays: draw randomness only from self.rng"
    for r, d in enumerate(delays[0], start=1):
        cap = min(3.0, 0.5 * 2 ** (r - 1))
        assert 0.5 * cap - 1e-12 <= d <= cap + 1e-12, f"retry {r}: delay {d} outside [{0.5 * cap}, {cap}]"
    caps = [min(3.0, 0.5 * 2 ** (r - 1)) for r in range(1, 30)]
    assert delays[0] != pytest.approx(caps), "jitter=0.5 but every delay equals the cap: jitter not applied"


def test_level3_retries_then_succeeds():
    db = m.MockDB(script=["fail", "fail", "ok"])
    c, sleeps = make_client(db, max_retries=3)
    recs = make_records(3)
    report = c.sync(recs)
    assert sorted(report.pushed) == sorted(ids(recs)) and report.failed == [], f"report = {report}"
    assert len(db.calls) == 3, f"expected 2 failures + 1 success = 3 calls, got {len(db.calls)}"
    assert sleeps == pytest.approx([0.1, 0.2]), f"sleeps = {sleeps}, expected [0.1, 0.2]"
    assert db.rows == expected_rows(recs)


def test_level3_gives_up_after_max_retries_and_carries_on():
    db = m.MockDB(script=["fail", "fail", "fail"])
    c, sleeps = make_client(db, batch_size=2, max_retries=2)
    recs = make_records(4)
    report = c.sync(recs)
    assert report.failed == ["r0", "r1"], f"first batch should fail permanently, report = {report}"
    assert report.pushed == ["r2", "r3"], f"second batch should still be pushed, report = {report}"
    assert call_ids(db) == [["r0", "r1"]] * 3 + [["r2", "r3"]], f"calls = {call_ids(db)}"
    assert sleeps == pytest.approx([0.1, 0.2]), f"sleeps = {sleeps}: no sleep after the final attempt"
    assert set(db.rows) == {"r2", "r3"}

    # Failed records were not acknowledged, so the next sync tries them again (and only them).
    report2 = c.sync(recs)
    assert report2 == m.SyncReport(pushed=["r0", "r1"], failed=[]), f"second sync: {report2}"
    assert db.rows == expected_rows(recs)


def test_level3_backoff_schedule_is_capped():
    db = m.MockDB(script=["fail"] * 6)
    c, sleeps = make_client(db, base_delay=1.0, max_delay=3.0, max_retries=5)
    report = c.sync(make_records(1))
    assert report.failed == ["r0"] and report.pushed == []
    assert len(db.calls) == 6, f"1 attempt + 5 retries = 6 calls, got {len(db.calls)}"
    assert sleeps == pytest.approx([1.0, 2.0, 3.0, 3.0, 3.0]), f"sleeps = {sleeps}"


def test_level3_max_retries_zero_means_one_attempt():
    db = m.MockDB(script=["fail"])
    c, sleeps = make_client(db, max_retries=0)
    report = c.sync(make_records(2))
    assert report.failed == ["r0", "r1"] and len(db.calls) == 1 and sleeps == [], (report, db.calls, sleeps)


def test_level3_sleeps_go_through_injected_sleep_with_jitter():
    db = m.MockDB(script=["fail"] * 4)
    c, sleeps = make_client(db, base_delay=0.2, max_delay=1.0, jitter=1.0, max_retries=4, rng=random.Random(5))
    c.sync(make_records(1))
    assert len(sleeps) == 4, f"expected 4 sleeps (one before each retry), got {sleeps}"
    for r, d in enumerate(sleeps, start=1):
        cap = min(1.0, 0.2 * 2 ** (r - 1))
        assert 0.0 <= d <= cap + 1e-12, f"retry {r}: slept {d}, expected within [0, {cap}]"


def test_level3_other_errors_are_not_retried():
    class BrokenDB(m.MockDB):
        def upsert(self, *args, **kwargs):
            self.calls.append(("upsert", []))
            raise RuntimeError("schema mismatch")

        def batch_upsert(self, items):
            self.calls.append(("batch_upsert", []))
            raise RuntimeError("schema mismatch")

    db = BrokenDB()
    c, sleeps = make_client(db, max_retries=3)
    with pytest.raises(RuntimeError, match="schema mismatch"):
        c.sync(make_records(2))
    assert len(db.calls) == 1 and sleeps == [], f"a non-transient error was retried: calls={db.calls}, sleeps={sleeps}"


# ----------------------------------------------------------------------------- Level 4
def test_level4_lost_response_is_not_applied_twice():
    db = m.MockDB(script=["lost", "ok"])
    c, sleeps = make_client(db)
    recs = make_records(3)
    report = c.sync(recs)
    assert sorted(report.pushed) == sorted(ids(recs)) and report.failed == [], f"report = {report}"
    assert len(db.calls) == 2 and sleeps == pytest.approx([0.1])
    assert_no_duplicate_writes(db)
    assert db.log == [(r.id, 1) for r in recs]


def test_level4_exactly_once_across_syncs():
    # Every attempt of the first sync is applied, but every response is lost.
    db = m.MockDB(script=["lost", "lost"])
    c, _ = make_client(db, max_retries=1)
    recs = make_records(3)
    report = c.sync(recs)
    assert report.failed == ids(recs), f"the client never got an acknowledgement, report = {report}"
    assert db.rows == expected_rows(recs), "(sanity) the mock did apply the writes"
    report2 = c.sync(recs)
    assert report2 == m.SyncReport(pushed=ids(recs), failed=[]), f"second sync: {report2}"
    assert_no_duplicate_writes(db)
    assert len(db.log) == 3


def test_level4_restarted_client_does_not_reapply():
    db = m.MockDB()
    recs = make_records(5)
    c1, _ = make_client(db, batch_size=2)
    c1.sync(recs)
    c2, _ = make_client(db, batch_size=3)  # fresh client: no memory, different batching
    report = c2.sync(recs)
    assert sorted(report.pushed) == sorted(ids(recs)), f"restarted client report: {report}"
    assert_no_duplicate_writes(db)
    assert db.rows == expected_rows(recs)


def test_level4_new_version_is_a_new_write():
    db = m.MockDB(script=["ok", "lost", "ok"])
    c, _ = make_client(db)
    c.sync([m.Record("a", "v1", 1)])
    c.sync([m.Record("a", "v2", 2)])  # applied, response lost, retried
    assert db.log == [("a", 1), ("a", 2)], f"db.log = {db.log}"
    assert db.rows == {"a": ("v2", 2)}


@pytest.mark.parametrize("seed", range(6))
def test_level4_random_flaky_db_converges_exactly_once(seed):
    rng = random.Random(seed)
    db = m.MockDB(fail_rate=0.3, lost_rate=0.25, seed=seed)
    c, sleeps = make_client(db, batch_size=4, max_retries=2, jitter=0.5, max_delay=1.0, rng=random.Random(seed))
    recs = make_records(30)
    for _round in range(6):  # local edits between syncs, some syncs give up on batches
        c.sync(recs)
        recs = [m.Record(r.id, {"edit": _round}, r.version + 1) if rng.random() < 0.3 else r for r in recs]
    for _ in range(50):  # keep syncing until everything is acknowledged
        if not c.sync(recs).failed:
            break
    else:
        pytest.fail("sync never converged")
    assert db.rows == expected_rows(recs), f"seed {seed}: remote state differs from the latest local records"
    assert_no_duplicate_writes(db)
    assert all(0.0 <= s <= 1.0 + 1e-12 for s in sleeps), f"a sleep exceeded max_delay: {max(sleeps)}"
    # After convergence nothing is left to push.
    n_calls = len(db.calls)
    assert c.sync(recs) == m.SyncReport(pushed=[], failed=[]) and len(db.calls) == n_calls
