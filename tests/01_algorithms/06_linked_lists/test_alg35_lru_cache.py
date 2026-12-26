import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


class ReferenceLRU:
    """Obviously-correct O(capacity) model: a list of (key, value), least recently used first."""

    def __init__(self, capacity):
        self.capacity = capacity
        self.items = []

    def get(self, key):
        for i, (k, v) in enumerate(self.items):
            if k == key:
                self.items.append(self.items.pop(i))
                return v
        return -1

    def put(self, key, value):
        for i, (k, _) in enumerate(self.items):
            if k == key:
                self.items.pop(i)
                self.items.append((key, value))
                return
        if len(self.items) == self.capacity:
            self.items.pop(0)
        self.items.append((key, value))


def run(capacity, ops):
    """ops: list of ("get", key) / ("put", key, value). Compares every get with the reference."""
    cache, ref = m.LRUCache(capacity), ReferenceLRU(capacity)
    history = []
    for op in ops:
        history.append(op)
        if op[0] == "put":
            cache.put(op[1], op[2])
            ref.put(op[1], op[2])
        else:
            got, want = cache.get(op[1]), ref.get(op[1])
            if got != want:
                shown = history[-12:]
                raise AssertionError(
                    f"LRUCache({capacity}): get({op[1]}) = {got}, expected {want}. "
                    f"Last operations: {shown}"
                )


def test_example():
    c = m.LRUCache(2)
    c.put(1, 10)
    c.put(2, 20)
    assert c.get(1) == 10
    c.put(3, 30)  # evicts 2
    assert c.get(2) == -1, "put(3) on a full cache must evict key 2, the least recently used"
    c.put(1, 11)  # update, no eviction
    c.put(4, 40)  # evicts 3
    assert c.get(3) == -1
    assert c.get(1) == 11
    assert c.get(4) == 40


def test_capacity_one():
    c = m.LRUCache(1)
    assert c.get(1) == -1
    c.put(1, 10)
    assert c.get(1) == 10
    c.put(2, 20)
    assert c.get(1) == -1, "capacity 1: putting key 2 must evict key 1"
    assert c.get(2) == 20
    c.put(2, 21)  # update the only key: nothing is evicted
    assert c.get(2) == 21, "capacity 1: updating the only key must keep it (with the new value)"


def test_update_refreshes_recency_and_never_evicts():
    c = m.LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    c.put(1, 100)  # update: key 1 becomes most recent, nothing evicted
    assert c.get(2) == 2, "updating key 1 must not evict anything"
    c.put(1, 101)
    c.put(3, 3)  # now 2 is the least recently used
    assert c.get(2) == -1, "after updating key 1, key 2 was the least recently used and must be evicted"
    assert c.get(1) == 101
    assert c.get(3) == 3


def test_repeated_updates_do_not_grow_the_cache():
    c = m.LRUCache(2)
    for v in range(5):
        c.put(7, v)
    c.put(8, 80)
    assert c.get(7) == 4 and c.get(8) == 80, "five updates of one key count as ONE entry"


def test_get_refreshes_recency():
    c = m.LRUCache(2)
    c.put(1, 1)
    c.put(2, 2)
    assert c.get(1) == 1  # now 2 is the least recently used
    c.put(3, 3)
    assert c.get(2) == -1, "get(1) made key 1 most recent, so key 2 must be the one evicted"
    assert c.get(1) == 1


def test_miss_changes_nothing_and_zero_is_a_value():
    c = m.LRUCache(2)
    c.put(5, 0)
    assert c.get(5) == 0, "a stored value 0 is not 'missing'"
    assert c.get(6) == -1
    c.put(6, 60)
    assert c.get(99) == -1  # a miss must not affect recency or size
    c.put(7, 70)  # evicts 5 (least recently used)
    assert c.get(5) == -1 and c.get(6) == 60 and c.get(7) == 70


def test_random_operations_against_reference():
    rng = random.Random(1)
    for trial in range(40):
        capacity = rng.randint(1, 6)
        ops = []
        for _ in range(500):
            key = rng.randint(0, 9)
            ops.append(("put", key, rng.randint(0, 1000)) if rng.random() < 0.5 else ("get", key))
        run(capacity, ops)


def test_operations_are_constant_time():
    # Fill the cache, then hit keys spread over the whole recency order. With a Python list for the
    # order, every hit is an O(capacity) list.remove; with dict + doubly linked list it is O(1).
    capacity, n_gets = 50_000, 50_000
    c = m.LRUCache(capacity)
    rng = random.Random(2)
    start = time.perf_counter()
    for key in range(capacity):
        c.put(key, 2 * key)
    for i in range(n_gets):
        key = rng.randrange(capacity)
        got = c.get(key)
        assert got == 2 * key, f"full cache of capacity {capacity}: get({key}) = {got}, expected {2 * key}"
        if time.perf_counter() - start > 1.5:
            raise AssertionError(
                f"too slow: {capacity} puts + only {i + 1} of {n_gets} gets in 1.5 s; get and put must be O(1) "
                "(no list.remove / list.index / scanning for the oldest key)"
            )
    c.put(capacity, 0)  # a new key evicts exactly one key: the least recently used one
    evicted = [k for k in range(capacity) if c.get(k) == -1]
    assert len(evicted) == 1, f"inserting one new key into a full cache evicted {len(evicted)} keys, expected 1"
