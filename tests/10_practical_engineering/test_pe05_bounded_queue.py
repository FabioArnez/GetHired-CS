import random
import sys
import threading
import time
from collections import Counter, deque

import pytest

from gymlib.loader import load_for

m = load_for(__file__)

HANG = 2.0  # seconds after which a call counts as "blocked forever" (deadlock / lost wake-up)


class Call(threading.Thread):
    """Run fn(*args, **kwargs) in a daemon thread and record its value or exception and how long it took."""

    def __init__(self, fn, *args, **kwargs):
        super().__init__(daemon=True)  # a thread stuck in a wrong attempt must not keep pytest alive
        self.fn, self.args, self.kwargs = fn, args, kwargs
        self.value = self.error = self.elapsed = None
        self.what = f"{getattr(fn, '__name__', fn)}{args}{'' if not kwargs else kwargs}"

    def run(self):
        t0 = time.monotonic()
        try:
            self.value = self.fn(*self.args, **self.kwargs)
        except BaseException as e:  # noqa: BLE001 - reported back to the test
            self.error = e
        finally:
            self.elapsed = time.monotonic() - t0

    def finish(self, limit=HANG):
        self.join(limit)
        assert not self.is_alive(), f"{self.what} is still blocked after {limit} s (deadlock or lost wake-up?)"
        return self


def spawn(fn, *args, **kwargs):
    c = Call(fn, *args, **kwargs)
    c.start()
    return c


def run(fn, *args, limit=HANG, **kwargs):
    """Call fn in a helper thread so a wrongly blocking implementation fails the test instead of hanging it."""
    c = spawn(fn, *args, **kwargs).finish(limit)
    if c.error is not None:
        raise c.error
    return c.value


def settle():
    time.sleep(0.05)  # give freshly started threads time to reach their wait()


# ---- Level 1: the single-threaded API ----------------------------------------------------------------------------


def test_level1_docstring_example():
    q = m.BoundedQueue(2)
    q.put("a")
    q.put("b")
    assert len(q) == 2, f"len after two puts = {len(q)}, expected 2"
    with pytest.raises(m.Full):
        run(q.put, "c", timeout=0)
    assert run(q.get) == "a" and run(q.get) == "b", "items must come out first in, first out"
    with pytest.raises(m.Empty):
        run(q.get, timeout=0.01)
    assert len(q) == 0


def test_level1_capacity_is_validated_and_stored():
    for bad in (0, -3):
        with pytest.raises(ValueError):
            m.BoundedQueue(bad)
    assert m.BoundedQueue(3).capacity == 3
    assert m.BoundedQueue(1).capacity == 1


def test_level1_fifo_order_and_len():
    q = m.BoundedQueue(5)
    for i in range(5):
        assert len(q) == i
        run(q.put, i)
    got = [run(q.get) for _ in range(5)]
    assert got == [0, 1, 2, 3, 4], f"got {got}, expected [0, 1, 2, 3, 4] (first in, first out)"
    assert len(q) == 0


def test_level1_any_object_is_an_item():
    q = m.BoundedQueue(5)
    box = []
    items = [None, 0, "", False, box]
    for x in items:
        run(q.put, x)
    got = [run(q.get, timeout=0) for _ in items]
    assert got == items, f"got {got!r}, expected {items!r}: None, 0, '' and False are real items"
    assert got[-1] is box, "get() must return the very object that was put, not a copy"


def test_level1_timeout_zero_never_waits():
    q = m.BoundedQueue(2)
    with pytest.raises(m.Empty):
        run(q.get, timeout=0, limit=0.5)
    run(q.put, "a", timeout=0)
    run(q.put, "b", timeout=0)
    with pytest.raises(m.Full):
        run(q.put, "c", timeout=0, limit=0.5)
    assert len(q) == 2, "a failed put must not change the queue"
    assert [run(q.get, timeout=0), run(q.get, timeout=0)] == ["a", "b"]
    with pytest.raises(m.Empty):
        run(q.get, timeout=0, limit=0.5)


def test_level1_negative_timeout_is_rejected():
    q = m.BoundedQueue(1)
    with pytest.raises(ValueError):
        run(q.get, timeout=-0.5)
    q.put("a")
    with pytest.raises(ValueError):
        run(q.put, "b", timeout=-1)
    assert run(q.get, timeout=0) == "a"


def test_level1_random_ops_match_a_deque_model():
    def scenario():
        rng = random.Random(5)
        for cap in (1, 2, 3, 4):
            q, model, log = m.BoundedQueue(cap), deque(), []
            for step in range(150):
                if rng.random() < 0.5:
                    x = rng.randint(0, 99)
                    try:
                        q.put(x, timeout=0)
                        got = "ok"
                    except m.Full:
                        got = "Full"
                    want = "Full" if len(model) == cap else "ok"
                    if want == "ok":
                        model.append(x)
                    log.append(f"put({x}) -> {got}")
                else:
                    try:
                        got = q.get(timeout=0)
                    except m.Empty:
                        got = "Empty"
                    want = model.popleft() if model else "Empty"
                    log.append(f"get() -> {got!r}")
                assert got == want, f"capacity {cap}, step {step}: {log[-1]}, expected {want!r} (last: {log[-6:]})"
                assert len(q) == len(model), f"capacity {cap}: len = {len(q)}, expected {len(model)} ({log[-6:]})"

    run(scenario)


# ---- Level 2: blocking, many threads -----------------------------------------------------------------------------


def test_level2_get_blocks_until_an_item_arrives_without_spinning():
    q = m.BoundedQueue(2)
    consumer = spawn(q.get)
    settle()
    cpu0, wall0 = time.process_time(), time.monotonic()
    time.sleep(0.1)
    cpu, wall = time.process_time() - cpu0, time.monotonic() - wall0
    assert consumer.is_alive(), f"get() on an empty queue returned {consumer.value!r} / raised {consumer.error!r}"
    assert cpu < 0.5 * wall, f"a blocked get() used {cpu:.3f} s of CPU in {wall:.3f} s: wait on a Condition, don't spin"
    q.put("x")
    consumer.finish()
    assert consumer.error is None, f"get() raised {consumer.error!r}"
    assert consumer.value == "x"


def test_level2_put_blocks_while_full():
    q = m.BoundedQueue(1)
    q.put("a")
    producer = spawn(q.put, "b")
    settle()
    assert producer.is_alive(), f"put() on a full queue did not block (raised {producer.error!r})"
    assert len(q) == 1, f"len = {len(q)} while a producer waits on a full queue of capacity 1"
    assert run(q.get) == "a"
    producer.finish()
    assert producer.error is None, f"blocked put() raised {producer.error!r}"
    assert len(q) == 1
    assert run(q.get) == "b"


def test_level2_two_waiting_consumers_each_get_one_item():
    # Both consumers sleep in get(); the first put may wake both. The one that loses the race must go back to
    # waiting (while-loop), not pop from an empty deque (if-statement).
    q = m.BoundedQueue(2)
    a, b = spawn(q.get), spawn(q.get)
    settle()
    q.put(1)
    time.sleep(0.03)
    q.put(2)
    for c in (a, b):
        c.finish()
        assert c.error is None, f"a consumer raised {c.error!r} (woken, but the item was already taken?)"
    assert sorted([a.value, b.value]) == [1, 2], f"consumers got {a.value!r} and {b.value!r}, expected 1 and 2"


ROUNDS = 6


def stress(n_producers, n_consumers, capacity, n_items):
    q = m.BoundedQueue(capacity)
    total = n_producers * n_items
    quotas = [total // n_consumers + (k < total % n_consumers) for k in range(n_consumers)]
    received = [[] for _ in range(n_consumers)]
    max_len = [0]

    def produce(p):
        for i in range(n_items):
            q.put((p, i))
            max_len[0] = max(max_len[0], len(q))

    def consume(k):
        for _ in range(quotas[k]):
            received[k].append(q.get())
            max_len[0] = max(max_len[0], len(q))

    # Switch threads every few microseconds instead of every 5 ms, so that races (a check made without the lock,
    # an `if` instead of a `while`) actually get interleaved within this short test.
    old_interval = sys.getswitchinterval()
    sys.setswitchinterval(1e-5)
    try:
        threads = [spawn(produce, p) for p in range(n_producers)] + [spawn(consume, k) for k in range(n_consumers)]
        deadline = time.monotonic() + 3.0
        for t in threads:
            t.join(max(0.0, deadline - time.monotonic()))
    finally:
        sys.setswitchinterval(old_interval)
    stuck = [t.what for t in threads if t.is_alive()]
    assert not stuck, f"threads still blocked after 3 s (lost item or lost wake-up / deadlock?): {stuck}"
    errors = [repr(t.error) for t in threads if t.error is not None]
    assert not errors, f"threads raised: {errors}"
    return received, max_len[0]


@pytest.mark.parametrize(
    "n_producers, n_consumers, capacity", [(4, 4, 1), (4, 4, 3), (1, 5, 1), (5, 1, 2), (3, 7, 2)]
)
def test_level2_producers_and_consumers_lose_and_duplicate_nothing(n_producers, n_consumers, capacity):
    n_items = 200
    for _ in range(ROUNDS):  # races are probabilistic: several short rounds catch them far more reliably than one
        received, max_len = stress(n_producers, n_consumers, capacity, n_items)
        got = Counter(x for r in received for x in r)
        want = Counter((p, i) for p in range(n_producers) for i in range(n_items))
        assert got == want, (
            f"lost: {sorted((want - got).elements())[:5]}, duplicated: {sorted((got - want).elements())[:5]}"
        )
        assert max_len <= capacity, f"len(q) reached {max_len} with capacity {capacity}"
        for k, r in enumerate(received):
            for p in range(n_producers):
                seq = [i for (pp, i) in r if pp == p]
                assert seq == sorted(seq), f"consumer {k} got producer {p}'s items out of order: {seq[:10]}..."


# ---- Level 3: timeouts -------------------------------------------------------------------------------------------


def test_level3_get_times_out_on_an_empty_queue():
    q = m.BoundedQueue(1)
    c = spawn(q.get, timeout=0.05).finish()
    assert isinstance(c.error, m.Empty), f"get(timeout=0.05) on an empty queue: expected Empty, got {c.error!r}"
    assert c.elapsed >= 0.04, f"get(timeout=0.05) gave up after {c.elapsed:.3f} s: it must wait ~0.05 s first"


def test_level3_put_times_out_on_a_full_queue():
    q = m.BoundedQueue(1)
    q.put("a")
    c = spawn(q.put, "b", timeout=0.05).finish()
    assert isinstance(c.error, m.Full), f"put(timeout=0.05) on a full queue: expected Full, got {c.error!r}"
    assert c.elapsed >= 0.04, f"put(timeout=0.05) gave up after {c.elapsed:.3f} s: it must wait ~0.05 s first"
    assert len(q) == 1, "a timed-out put must not add its item"
    assert run(q.get, timeout=0) == "a"
    with pytest.raises(m.Empty):
        run(q.get, timeout=0)


def test_level3_get_succeeds_if_an_item_arrives_in_time():
    q = m.BoundedQueue(1)
    c = spawn(q.get, timeout=1.0)
    time.sleep(0.03)
    q.put("x")
    c.finish()
    assert c.error is None, f"get(timeout=1.0) raised {c.error!r} although an item arrived after 0.03 s"
    assert c.value == "x"
    assert c.elapsed < 0.5, f"get took {c.elapsed:.3f} s: it must wake up as soon as the item arrives"


def test_level3_put_succeeds_if_space_frees_up_in_time():
    q = m.BoundedQueue(1)
    q.put("a")
    c = spawn(q.put, "b", timeout=1.0)
    time.sleep(0.03)
    assert run(q.get) == "a"
    c.finish()
    assert c.error is None, f"put(timeout=1.0) raised {c.error!r} although space freed up after 0.03 s"
    assert c.elapsed < 0.5, f"put took {c.elapsed:.3f} s: it must wake up as soon as space frees up"
    assert run(q.get, timeout=0) == "b"


def test_level3_timeout_is_a_total_budget_not_per_wakeup():
    # Two consumers wait with timeout=0.3; one item arrives at ~0.2 s. The consumer that does not get it may be
    # woken then, but must still give up at ~0.3 s after its call started, not 0.3 s after the wake-up (~0.5 s).
    q = m.BoundedQueue(1)
    a, b = spawn(q.get, timeout=0.3), spawn(q.get, timeout=0.3)
    time.sleep(0.2)
    q.put("x")
    a.finish()
    b.finish()
    winner, loser = (a, b) if a.error is None else (b, a)
    assert winner.error is None and winner.value == "x", f"results: {a.value!r}/{a.error!r}, {b.value!r}/{b.error!r}"
    assert isinstance(loser.error, m.Empty), f"the other consumer should raise Empty, got {loser.error!r}"
    assert loser.elapsed < 0.42, (
        f"get(timeout=0.3) gave up after {loser.elapsed:.3f} s: the timeout restarted when it was woken up. "
        "Compute a deadline once and wait only for the remaining time."
    )


# ---- Level 4: close() --------------------------------------------------------------------------------------------


def test_level4_docstring_example():
    q = m.BoundedQueue(2)
    q.put(1)
    q.close()
    with pytest.raises(m.Closed):
        run(q.put, 2)
    assert run(q.get) == 1, "items put before close() must still be delivered"
    with pytest.raises(m.Closed):
        run(q.get)


def test_level4_closed_property_and_idempotent_close():
    q = m.BoundedQueue(1)
    assert q.closed is False
    q.close()
    assert q.closed is True
    q.close()  # a second close is a no-op, not an error
    assert q.closed is True


@pytest.mark.parametrize("timeout", [None, 0, 0.01])
def test_level4_get_drains_remaining_items_then_raises_closed(timeout):
    q = m.BoundedQueue(3)
    for x in "abc":
        q.put(x)
    q.close()
    got = [run(q.get, timeout=timeout) for _ in range(3)]
    assert got == ["a", "b", "c"], f"after close, get(timeout={timeout}) returned {got}, expected ['a', 'b', 'c']"
    for t in (None, 0, 0.5):
        c = spawn(q.get, timeout=t).finish(limit=1.0)
        assert isinstance(c.error, m.Closed), f"get(timeout={t}) on a closed, drained queue raised {c.error!r}"
        assert c.elapsed < 0.2, f"get(timeout={t}) on a closed, drained queue waited {c.elapsed:.3f} s"


def test_level4_put_after_close_raises_closed_even_when_full():
    q = m.BoundedQueue(2)
    q.put("a")
    q.close()
    with pytest.raises(m.Closed):
        run(q.put, "b", timeout=0)  # there is space, but the queue is closed
    q2 = m.BoundedQueue(1)
    q2.put("a")
    q2.close()
    with pytest.raises(m.Closed):
        run(q2.put, "b", timeout=0)  # full AND closed: Closed wins over Full
    assert len(q) == 1 and len(q2) == 1, "a put after close must not add its item"


def test_level4_close_wakes_blocked_consumers():
    q = m.BoundedQueue(2)
    waiting = [spawn(q.get) for _ in range(3)] + [spawn(q.get, timeout=5.0)]
    settle()
    assert all(c.is_alive() for c in waiting), "get() on an empty queue must block until an item or close()"
    q.close()
    for c in waiting:
        c.finish(limit=1.0)
        assert isinstance(c.error, m.Closed), f"{c.what} blocked during close() raised {c.error!r}, expected Closed"
        assert c.elapsed < 1.0, f"{c.what} took {c.elapsed:.2f} s to notice close()"


def test_level4_close_wakes_blocked_producers():
    q = m.BoundedQueue(1)
    q.put("a")
    waiting = [spawn(q.put, "b"), spawn(q.put, "c"), spawn(q.put, "d", timeout=5.0)]
    settle()
    assert all(c.is_alive() for c in waiting), "put() on a full queue must block until space or close()"
    q.close()
    for c in waiting:
        c.finish(limit=1.0)
        assert isinstance(c.error, m.Closed), f"{c.what} blocked during close() raised {c.error!r}, expected Closed"
    assert len(q) == 1, "blocked puts must not add their items when the queue is closed"
    assert run(q.get) == "a"
    with pytest.raises(m.Closed):
        run(q.get)


def test_level4_pipeline_shutdown_delivers_every_item_once():
    # The canonical pattern: producers finish, the main thread closes the queue, consumers drain it and stop.
    q = m.BoundedQueue(2)
    n_producers, n_consumers, n_items = 3, 4, 80
    received = [[] for _ in range(n_consumers)]

    def produce(p):
        for i in range(n_items):
            q.put((p, i))

    def consume(k):
        while True:
            try:
                received[k].append(q.get())
            except m.Closed:
                return

    consumers = [spawn(consume, k) for k in range(n_consumers)]
    producers = [spawn(produce, p) for p in range(n_producers)]
    for t in producers:
        t.finish(limit=3.0)
        assert t.error is None, f"a producer raised {t.error!r}"
    q.close()
    for t in consumers:
        t.finish(limit=1.0)
        assert t.error is None, f"a consumer raised {t.error!r}"
    got = Counter(x for r in received for x in r)
    want = Counter((p, i) for p in range(n_producers) for i in range(n_items))
    assert got == want, (
        f"lost: {sorted((want - got).elements())[:5]}, duplicated: {sorted((got - want).elements())[:5]}"
    )
