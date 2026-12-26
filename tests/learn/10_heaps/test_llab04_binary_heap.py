import heapq
import random

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)

counts_comparisons = pytest.mark.not_for("cpp", "rust", reason="their items are plain numbers, which cannot count comparisons")


class Counted:
    """A value that counts how often it is compared, so that a test can count the steps of a method."""

    comparisons = 0

    def __init__(self, value):
        self.value = value

    def __lt__(self, other):
        Counted.comparisons += 1
        return self.value < other.value

    def __gt__(self, other):
        Counted.comparisons += 1
        return self.value > other.value

    def __le__(self, other):
        Counted.comparisons += 1
        return self.value <= other.value

    def __ge__(self, other):
        Counted.comparisons += 1
        return self.value >= other.value

    def __repr__(self):
        return f"Counted({self.value})"


def comparisons(action):
    Counted.comparisons = 0
    action()
    return Counted.comparisons


class NumbersOnly:
    """The learner's heap in C++ or Rust, used like the one in Python. It holds whole numbers. An empty heap is
    out_of_range in C++ (which arrives as an IndexError) and None in Rust. `items` is a copy, only for reading."""

    def __init__(self, values=None):
        self.heap = m.MinHeap(list(values or []))

    @staticmethod
    def item(got):
        if got is None:
            raise IndexError("the heap is empty")
        return got

    @property
    def items(self):
        return self.heap.items

    def __len__(self):
        return len(self.heap)

    def peek(self):
        return self.item(self.heap.peek())

    def push(self, x):
        return self.heap.push(x)

    def pop(self):
        return self.item(self.heap.pop())

    def replace(self, x):
        return self.item(self.heap.replace(x))


def new_heap(values=None):
    return NumbersOnly(values) if langs.compiled() else m.MinHeap(values)


def check(h, want, after):
    """`h.items` holds exactly the items `want` (in any order that is a heap), and both heap rules hold."""
    items = h.items
    assert isinstance(items, list), f"self.items must be a list, but it is a {type(items).__name__}"
    assert sorted(items) == sorted(want), f"after {after}: items is {items}, which should hold exactly {sorted(want)}"
    assert len(h) == len(want), f"after {after}: len is {len(h)}, expected {len(want)}"
    for i in range(1, len(items)):
        parent = (i - 1) // 2
        assert not items[i] < items[parent], (
            f"after {after}: items[{i}] = {items[i]!r} is smaller than its parent items[{parent}] = {items[parent]!r}; "
            f"items is {items}"
        )


def check_items(h, want, message):
    """The exact list of items, where only one order is right."""
    items = h.items
    assert items == want, f"items is {items}. {message}"


# The tests with a large heap measure what the tests with `Counted` count: an answer that searches, sorts or shifts the
# whole list at every call is too slow. Plain Python gets a smaller heap: there the comparisons are counted.
LARGE = 60_000 if langs.compiled() else 2_000
CALLS = 3_000 if langs.compiled() else 500


def pushed(values):
    h = new_heap()
    for v in values:
        h.push(v)
    return h


# ----------------------------------------------------------------------------- step 1


def test_step1_a_new_heap_is_empty():
    h = new_heap()
    assert len(h) == 0, f"len of a new heap is {len(h)}, expected 0"
    with pytest.raises(IndexError):
        h.peek()


def test_step1_push_and_peek_example():
    h = new_heap()
    smallest = []
    for x in [5, 3, 8, 1]:
        result = h.push(x)
        assert result is None, f"push({x}) returned {result!r}, expected None"
        smallest.append(h.peek())
    assert smallest == [5, 3, 3, 1], f"peek() after push(5), push(3), push(8), push(1) gave {smallest}, expected [5, 3, 3, 1]"
    check_items(h, [1, 3, 8, 5], "after push(5), push(3), push(8), push(1) items must be [1, 3, 8, 5]")
    assert len(h) == 4, f"len is {len(h)} after four pushes"
    assert h.peek() == 1 and len(h) == 4, "peek must not remove the item"


@pytest.mark.parametrize("values", [[1, 2, 3, 4, 5, 6, 7, 8], [8, 7, 6, 5, 4, 3, 2, 1], [4, 4, 4, 4], [0, -3, 7, -3, 0, 2]])
def test_step1_every_push_keeps_the_heap_rule(values):
    h = new_heap()
    for n, x in enumerate(values, start=1):
        h.push(x)
        check(h, values[:n], f"pushing {values[:n]}")
        assert h.peek() == min(values[:n]), f"after pushing {values[:n]} peek() is {h.peek()!r}, expected {min(values[:n])!r}"


def test_step1_random_pushes():
    rng = random.Random(3)
    for _ in range(40):
        values = [rng.randint(-20, 20) for _ in range(rng.randint(1, 40))]
        h = pushed(values)
        check(h, values, f"pushing {values}")
        assert h.peek() == min(values), f"after pushing {values} peek() is {h.peek()!r}, expected {min(values)!r}"


@counts_comparisons
def test_step1_push_climbs_one_path_and_peek_compares_nothing():
    h = pushed(Counted(v) for v in range(1, 1024))  # 1023 items: a full tree of 10 levels
    used = comparisons(lambda: h.push(Counted(0)))
    assert h.items[0].value == 0, "after pushing an item smaller than all others, it must be at items[0]"
    assert used <= 25, (
        f"pushing a new smallest item onto a heap of 1023 items made {used} comparisons. The item climbs from "
        "the bottom to the root past 10 parents, so about 10 are needed"
    )
    used = comparisons(lambda: h.peek())
    assert used == 0, f"peek() made {used} comparisons; the smallest item is items[0], no search is needed"


def test_step1_many_pushes_and_peeks():
    h = new_heap()
    for x in range(LARGE, 0, -1):  # every item is the new smallest, so it climbs to the root
        h.push(x)
        smallest = h.peek()
        assert smallest == x, f"after pushing {LARGE}, {LARGE - 1}, ..., {x} peek() is {smallest!r}, expected {x}"
    assert len(h) == LARGE, f"len is {len(h)} after {LARGE} pushes"


# ----------------------------------------------------------------------------- step 2


def test_step2_pop_example():
    h = pushed([5, 3, 8, 1])
    got = h.pop()
    assert got == 1, f"pop() on a heap of 5, 3, 8, 1 returned {got!r}, expected 1"
    check(h, [3, 5, 8], "push(5), push(3), push(8), push(1) and pop()")
    check_items(h, [3, 5, 8], "expected [3, 5, 8] after that pop: the last item, 5, goes to index 0 and sifts down")


def test_step2_pops_come_out_in_ascending_order():
    rng = random.Random(4)
    for _ in range(40):
        values = [rng.randint(-9, 30) for _ in range(rng.randint(1, 40))]
        h = pushed(values)
        got = []
        left = sorted(values)
        while len(h) > 0:
            got.append(h.pop())
            left.pop(0)
            check(h, left, f"pushing {values} and popping {len(got)} time(s)")
        assert got == sorted(values), f"pushing {values} and popping everything gave {got}, expected {sorted(values)}"


def test_step2_pop_on_an_empty_heap_raises_index_error():
    h = new_heap()
    with pytest.raises(IndexError):
        h.pop()
    h.push(7)
    assert h.pop() == 7, "pop() on a heap of one item must return that item"
    check(h, [], "push(7) and pop()")
    with pytest.raises(IndexError):
        h.pop()
    with pytest.raises(IndexError):
        h.peek()


def test_step2_random_operations_against_heapq():
    rng = random.Random(6)
    h, model, log = new_heap(), [], []
    for _ in range(700):
        if model and rng.random() < 0.45:
            log.append("pop()")
            got, want = h.pop(), heapq.heappop(model)
            assert got == want, f"pop() returned {got!r}, expected {want!r}; last operations: {log[-6:]}"
        else:
            x = rng.randint(0, 60)
            log.append(f"push({x})")
            h.push(x)
            heapq.heappush(model, x)
        check(h, model, f"the operations {log[-6:]}")
        if model:
            assert h.peek() == model[0], f"peek() is {h.peek()!r}, expected {model[0]!r}; last operations: {log[-6:]}"


@pytest.mark.not_for("cpp", "rust", reason="their heap holds whole numbers only")
def test_step2_tuples_and_strings_need_no_extra_code():
    jobs = [(2, "send"), (1, "write"), (2, "plan"), (1, "call"), (3, "rest")]
    h = pushed(jobs)
    got = [h.pop() for _ in jobs]
    assert got == sorted(jobs), f"a heap of (priority, name) tuples gave {got}, expected {sorted(jobs)}"
    words = ["pear", "fig", "kiwi", "apple", "fig"]
    h = pushed(words)
    got = [h.pop() for _ in words]
    assert got == sorted(words), f"a heap of strings gave {got}, expected {sorted(words)}"


@counts_comparisons
def test_step2_pop_follows_one_path_down():
    h = pushed(Counted(v) for v in range(1024))
    used = comparisons(lambda: h.pop())
    assert used <= 40, (
        f"pop() on a heap of 1024 items made {used} comparisons. The moved item goes down one path of 10 levels, "
        "with two comparisons per level, so about 20 are needed"
    )
    assert h.items[0].value == 1 and len(h) == 1023, "after popping 0 from a heap of 0 to 1023, items[0] must be 1"


def test_step2_many_pops():
    rng = random.Random(7)
    values = list(range(LARGE))
    rng.shuffle(values)
    h = pushed(values)
    for want in range(LARGE):
        got = h.pop()
        assert got == want, f"pop() number {want + 1} on a heap of 0 to {LARGE - 1} returned {got!r}, expected {want}"


# ----------------------------------------------------------------------------- step 3


def test_step3_build_example():
    values = [9, 4, 7, 1, 2, 6, 3]
    h = new_heap(values)
    check(h, values, f"MinHeap({values})")
    check_items(h, [1, 2, 3, 4, 9, 6, 7], (
        f"MinHeap({values}): expected [1, 2, 3, 4, 9, 6, 7]: "
        "sift down the item at index 2, then the one at index 1, then the one at index 0"
    ))
    assert values == [9, 4, 7, 1, 2, 6, 3], "the list given to MinHeap(values) must not be changed"


@pytest.mark.parametrize("values", [[], [5], [2, 1], [1, 2], [3, 3, 3], [2, 3, 1], [1, 2, 3, 4, 5, 6], [6, 5, 4, 3, 2, 1]])
def test_step3_small_lists(values):
    h = new_heap(values)
    check(h, values, f"MinHeap({values})")


@pytest.mark.not_for("cpp", "rust", reason="the test writes to the list of items, and a compiled answer only lets it be read")
def test_step3_heapify_rearranges_the_list_in_place():
    h = new_heap()
    h.items = [8, 6, 7, 2, 9, 1]
    result = h.heapify()
    assert result is None, f"heapify() returned {result!r}, expected None"
    check(h, [8, 6, 7, 2, 9, 1], "heapify() on items = [8, 6, 7, 2, 9, 1]")
    assert h.peek() == 1, f"after heapify() peek() is {h.peek()!r}, expected 1"


def test_step3_random_lists_then_pop_everything():
    rng = random.Random(9)
    for _ in range(150):
        values = [rng.randint(-30, 30) for _ in range(rng.randint(0, 45))]
        h = new_heap(values)
        check(h, values, f"MinHeap({values})")
        got = [h.pop() for _ in values]
        assert got == sorted(values), f"MinHeap({values}), then popping everything, gave {got}"


def test_step3_a_built_heap_takes_pushes_and_pops():
    rng = random.Random(10)
    model = [rng.randint(0, 99) for _ in range(30)]
    h = new_heap(model)
    heapq.heapify(model)
    for _ in range(200):
        if model and rng.random() < 0.5:
            got, want = h.pop(), heapq.heappop(model)
            assert got == want, f"pop() returned {got!r}, expected {want!r}"
        else:
            x = rng.randint(0, 99)
            h.push(x)
            heapq.heappush(model, x)
        check(h, model, "pushes and pops on a heap built from a list")


@counts_comparisons
def test_step3_heapify_is_linear():
    n = 20_000
    values = [Counted(v) for v in range(n, 0, -1)]  # descending: the worst order for building a min-heap
    built = []
    used = comparisons(lambda: built.append(new_heap(values)))
    h = built[0]
    assert h.items[0].value == 1 and len(h) == n, "the heap built from n, n - 1, ..., 1 must have 1 at items[0]"
    assert used <= 4 * n, (
        f"building a heap from {n} items in descending order made {used} comparisons, {used / n:.1f} per item. "
        f"Sifting down from the last parent back to the root needs about 2 per item ({2 * n} in all); "
        f"pushing the items one by one needs about 12 per item"
    )
    for i in range(1, n, 97):
        assert not h.items[i] < h.items[(i - 1) // 2], f"items[{i}] is smaller than its parent after building from {n} items"


def test_step3_build_large_heaps():
    n = 10 * LARGE
    h = new_heap(range(n, 0, -1))  # descending: the worst order for building a min-heap
    assert len(h) == n, f"len of a heap built from {n} items is {len(h)}"
    got = [h.pop() for _ in range(CALLS)]
    assert got == list(range(1, CALLS + 1)), f"a heap built from {n}, {n - 1}, ..., 1 must hand out 1, 2, 3, ..., but gave {got[:5]} ..."


# ----------------------------------------------------------------------------- step 4


def test_step4_replace_example():
    h = pushed([3, 5, 8])
    got = h.replace(9)
    assert got == 3, f"replace(9) on a heap of 3, 5, 8 returned {got!r}, expected 3 (the smallest item)"
    check_items(h, [5, 9, 8], (
        "expected [5, 9, 8] after replace(9): write 9 at index 0 and sift it down "
        "(a pop followed by a push arranges the list differently, and walks the tree twice)"
    ))
    got = h.replace(2)
    assert got == 5, f"replace(2) on a heap of 5, 9, 8 returned {got!r}, expected 5: the old smallest goes out even though 2 is smaller"
    assert h.peek() == 2 and len(h) == 3, f"after replace(2): peek() is {h.peek()!r} (expected 2), len is {len(h)} (expected 3)"


def test_step4_replace_on_an_empty_heap_raises_index_error():
    h = new_heap()
    with pytest.raises(IndexError):
        h.replace(5)
    assert len(h) == 0, f"a refused replace must leave the heap empty, but its len is {len(h)}"
    check_items(h, [], "a refused replace must leave the heap empty")


def test_step4_replace_on_a_heap_of_one_item():
    h = pushed([4])
    assert h.replace(6) == 4, "replace(6) on a heap that holds only 4 must return 4"
    check(h, [6], "replace(6) on a heap of one item")
    assert h.replace(6) == 6 and h.replace(1) == 6, "replace must return the item that was smallest before the call"
    check(h, [1], "three replaces on a heap of one item")


def test_step4_random_operations_against_heapq():
    rng = random.Random(12)
    start = [rng.randint(0, 50) for _ in range(12)]
    h, model, log = new_heap(start), list(start), []
    heapq.heapify(model)
    for _ in range(700):
        roll = rng.random()
        x = rng.randint(0, 50)
        if model and roll < 0.5:
            log.append(f"replace({x})")
            got, want = h.replace(x), heapq.heapreplace(model, x)
            assert got == want, f"replace({x}) returned {got!r}, expected {want!r}; last operations: {log[-6:]}"
        elif model and roll < 0.75:
            log.append("pop()")
            got, want = h.pop(), heapq.heappop(model)
            assert got == want, f"pop() returned {got!r}, expected {want!r}; last operations: {log[-6:]}"
        else:
            log.append(f"push({x})")
            h.push(x)
            heapq.heappush(model, x)
        check(h, model, f"the operations {log[-6:]}")


@counts_comparisons
def test_step4_replace_follows_one_path_down():
    h = pushed(Counted(v) for v in range(1024))
    out = []
    used = comparisons(lambda: out.append(h.replace(Counted(5000))))
    assert out[0].value == 0, f"replace on a heap of 0 to 1023 returned {out[0]!r}, expected the item 0"
    assert len(h) == 1024, f"replace must not change len, but len is {len(h)}"
    assert used <= 40, (
        f"replace(x) with a large x on a heap of 1024 items made {used} comparisons. One sift down from the top "
        "passes 10 levels with two comparisons each, so about 20 are needed"
    )


def test_step4_many_replaces_in_a_large_heap():
    n = 10 * LARGE
    h = new_heap(range(n))
    for want in range(CALLS):  # the new item is the largest each time, so it goes down to the bottom
        got = h.replace(n + want)
        assert got == want, f"replace({n + want}) on a heap whose smallest item is {want} returned {got!r}"
    assert len(h) == n and h.peek() == CALLS, f"after {CALLS} replaces: len is {len(h)} (expected {n}), peek() is {h.peek()!r}"
