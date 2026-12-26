import ast
import inspect
import random
import re

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


class RustArray:
    """The learner's array in Rust, used like the one in Python.

    Its errors are those of Vec: `get` and `pop` return None, and `set`, `insert` and `delete` panic. Both arrive as an
    IndexError, but only if the index is really a bad one. An index is a usize, so a negative one cannot be passed at all.
    """

    def __init__(self):
        self.array = m.DynamicArray()

    def __len__(self):
        return len(self.array)

    def capacity(self):
        return self.array.capacity()

    def append(self, x):
        return self.array.append(x)

    def get(self, i):
        return self.value(self.array.get(self.index(i)), i)

    def pop(self):
        return self.value(self.array.pop(), "pop")

    def set(self, i, x):
        return self.panics(self.array.set, i, x, last=len(self) - 1)

    def insert(self, i, x):
        return self.panics(self.array.insert, i, x, last=len(self))

    def delete(self, i):
        return self.panics(self.array.delete, i, last=len(self) - 1)

    def index(self, i):
        if i < 0:
            raise IndexError(i)
        return i

    def value(self, got, what):
        if got is None:
            raise IndexError(what)
        return got

    def panics(self, method, i, *args, last):
        try:
            return method(self.index(i), *args)
        except Exception as exc:
            if i > last and str(exc).startswith("your code stopped with"):
                raise IndexError(i) from exc
            raise


def new_array():
    return RustArray() if langs.current() == "rust" else m.DynamicArray()


def filled(values):
    a = new_array()
    for v in values:
        a.append(v)
    return a


def contents(a):
    return [a.get(i) for i in range(len(a))]


def expected_capacity(n):
    """The capacity after n appends to a new array: 4 slots, doubled each time the block is full."""
    capacity = 4
    while capacity < n:
        capacity *= 2
    return capacity


LIST_METHODS = {"append", "insert", "pop", "extend", "remove", "clear", "sort", "reverse", "copy"}
# The same in a C++ or Rust file: a call on anything but the array itself, or a library function that shifts or copies.
BLOCK_CALLS = {
    "cpp": r"(?<!\bthis)(?:\.|->)\s*(?:push_back|emplace_back|pop_back|insert|emplace|erase|resize|assign|clear)\s*\("
    r"|\b(?:copy|copy_n|copy_if|copy_backward|move_backward|memcpy|memmove|rotate|shift_left|shift_right)\s*\(",
    "rust": r"(?<!\bself)\.\s*(?:push|pop|insert|remove|swap_remove|extend|extend_from_slice|append|splice|drain|resize"
    r"|truncate|clear|split_off|to_vec|concat|copy_within|copy_from_slice|clone_from_slice|rotate_left|rotate_right)\s*\(",
}


def block_rule_breaks():
    """List operations in the learner's file that go beyond reading and writing one slot of the block."""
    found = []
    answer = getattr(m, "_gym_answer", None)
    if answer is not None:
        code = re.sub(r"//[^\n]*", "", answer.source.read_text())
        for hit in re.finditer(BLOCK_CALLS[answer.lang], code):
            line = code.count("\n", 0, hit.start()) + 1
            found.append(f"line {line} uses `{hit[0].lstrip('.->').rstrip('(').strip()}(...)`")
        return found
    for node in ast.walk(ast.parse(inspect.getsource(m))):
        what = None
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr in LIST_METHODS:
            on_the_array_itself = isinstance(node.func.value, ast.Name) and node.func.value.id == "self"
            if not on_the_array_itself:  # self.append(x) is your own method: allowed
                what = f"the list method `.{node.func.attr}(...)`"
        elif isinstance(node, ast.Slice):
            what = "a slice"
        elif isinstance(node, ast.Delete):
            what = "`del`"
        if what:
            found.append(f"line {node.lineno} uses {what}")
    return found


# ----------------------------------------------------------------------------- step 1


def test_step1_a_new_array_is_empty():
    a = new_array()
    assert len(a) == 0, f"len of a new DynamicArray is {len(a)}, expected 0"


def test_step1_a_new_array_has_a_block_of_four_slots():
    a = new_array()
    assert a.capacity() == 4, f"capacity() of a new DynamicArray is {a.capacity()}, expected 4"
    assert len(a) == 0, "the four slots are spare: len must still be 0"


# ----------------------------------------------------------------------------- step 2


def test_step2_append_and_get():
    a = new_array()
    for n, v in enumerate([7, 3, 9], start=1):
        result = a.append(v)
        assert result is None, f"append({v}) returned {result!r}, expected None"
        assert len(a) == n, f"after {n} append(s) len is {len(a)}, expected {n}"
    got = [a.get(0), a.get(1), a.get(2)]
    assert got == [7, 3, 9], f"after append(7), append(3), append(9): get(0), get(1), get(2) gave {got}, expected [7, 3, 9]"


def test_step2_four_values_fit_in_the_first_block():
    a = filled([5, 6, 7, 8])
    assert contents(a) == [5, 6, 7, 8], f"after four appends the array holds {contents(a)}, expected [5, 6, 7, 8]"
    assert a.capacity() == 4, f"four values fit in the block of 4 slots, but capacity() is {a.capacity()}"


@pytest.mark.not_for("cpp", "rust", reason="the array holds values of one type there, whole numbers")
def test_step2_any_value_can_be_stored():
    values = [None, "pear", [1, 2], None]
    a = filled(values)
    assert len(a) == 4, f"after appending {values} len is {len(a)}, expected 4 (None is a value like any other)"
    assert contents(a) == values, f"after appending {values} the array holds {contents(a)}"


def test_step2_two_arrays_do_not_share_a_block():
    a, b = filled([1, 2]), filled([9])
    assert (contents(a), contents(b)) == ([1, 2], [9]), (
        f"two arrays filled with [1, 2] and [9] hold {contents(a)} and {contents(b)}: "
        "every array needs its own block, made in __init__"
    )


def test_step2_the_block_is_only_read_and_written_by_index():
    a = filled([1, 2, 3])
    assert contents(a) == [1, 2, 3]
    breaks = block_rule_breaks()
    assert not breaks, (
        "the block may only be read and written one slot at a time (block[i], block[i] = x), but "
        + "; ".join(breaks)
    )


# ----------------------------------------------------------------------------- step 3


def test_step3_the_fifth_append_moves_to_a_block_of_eight():
    a = filled([1, 2, 3, 4])
    a.append(5)
    assert a.capacity() == 8, f"after the 5th append capacity() is {a.capacity()}, expected 8 (twice 4)"
    assert contents(a) == [1, 2, 3, 4, 5], f"after growing the array holds {contents(a)}, expected [1, 2, 3, 4, 5]"


def test_step3_capacity_doubles_each_time_the_block_is_full():
    a = new_array()
    for n in range(1, 140):
        a.append(n * n)
        want = expected_capacity(n)
        assert a.capacity() == want, f"after {n} appends capacity() is {a.capacity()}, expected {want}"
        assert len(a) == n, f"after {n} appends len is {len(a)}"
    want = [n * n for n in range(1, 140)]
    assert contents(a) == want, "after 139 appends some values are wrong or out of order: check the copy loop"


def test_step3_many_appends():
    n = 100_000
    a = filled(range(9))
    # checked before the long loop: growing by a few slots at a time would copy for minutes
    assert a.capacity() == 16, f"after 9 appends capacity() is {a.capacity()}, expected 16 (4, then 8, then 16)"
    for x in range(9, n):
        a.append(x)
    assert len(a) == n, f"after {n} appends len is {len(a)}"
    assert a.capacity() == 131_072, f"after {n} appends capacity() is {a.capacity()}, expected 131072"
    probes = [0, 1, n // 3, n // 2, n - 2, n - 1]
    got = [a.get(i) for i in probes]
    assert got == probes, f"after appending 0 to {n - 1}: get at {probes} gave {got}"


# ----------------------------------------------------------------------------- step 4


def test_step4_set_replaces_one_value():
    a = filled([7, 3, 9])
    result = a.set(1, 8)
    assert result is None, f"set(1, 8) returned {result!r}, expected None"
    assert contents(a) == [7, 8, 9], f"[7, 3, 9] after set(1, 8) is {contents(a)}, expected [7, 8, 9]"
    assert len(a) == 3, f"set must not change the length, but len is {len(a)}"


@pytest.mark.not_for("cpp", "rust", reason="the array holds values of one type there, whole numbers")
def test_step4_set_stores_any_value():
    a = filled([7, 8, 9])
    a.set(0, None)
    a.set(2, "z")
    assert contents(a) == [None, 8, "z"], f"after set(0, None) and set(2, 'z') the array holds {contents(a)}"
    assert len(a) == 3, f"set must not change the length, but len is {len(a)}"


@pytest.mark.parametrize("values", [[], [5], [7, 3, 9], [1, 2, 3, 4], [1, 2, 3, 4, 5]])
def test_step4_get_and_set_refuse_an_index_outside_the_values(values):
    n = len(values)
    for i in (n, n + 1, n + 50, -1, -n - 1):
        a = filled(values)
        with pytest.raises(IndexError):
            a.get(i)
            pytest.fail(f"get({i}) on an array holding {values} returned a value, expected IndexError")
        with pytest.raises(IndexError):
            a.set(i, 0)
            pytest.fail(f"set({i}, 0) on an array holding {values} did not raise IndexError")
        assert contents(a) == values, f"a refused set({i}, 0) changed the array from {values} to {contents(a)}"


def test_step4_every_valid_index_still_works():
    a = filled(range(10))
    for i in range(10):
        a.set(i, a.get(i) * 2)
    assert contents(a) == [2 * i for i in range(10)], f"doubling every value through get and set gave {contents(a)}"


# ----------------------------------------------------------------------------- step 5


def test_step5_pop_returns_the_last_value():
    a = filled([7, 3, 9])
    got = a.pop()
    assert got == 9, f"pop() on [7, 3, 9] returned {got!r}, expected 9"
    assert contents(a) == [7, 3], f"[7, 3, 9] after pop() is {contents(a)}, expected [7, 3]"
    assert (a.pop(), a.pop()) == (3, 7), "the next two pops must return 3 and then 7"
    assert len(a) == 0, f"after popping every value len is {len(a)}, expected 0"


def test_step5_pop_on_an_empty_array_raises_index_error():
    a = new_array()
    with pytest.raises(IndexError):
        a.pop()
    b = filled([1])
    b.pop()
    with pytest.raises(IndexError):
        b.pop()
    assert len(b) == 0, f"a refused pop changed len to {len(b)}"


def test_step5_a_popped_slot_is_spare_again():
    a = filled([1, 2, 3, 4, 5])
    for _ in range(4):
        a.pop()
    assert a.capacity() == 8, f"pop must not change the capacity, but capacity() went from 8 to {a.capacity()}"
    with pytest.raises(IndexError):
        a.get(1)
    new = 60 if langs.compiled() else "new"
    a.append(new)
    assert contents(a) == [1, new], f"append after four pops gave {contents(a)}, expected {[1, new]}"


def test_step5_random_operations_against_a_list():
    rng = random.Random(11)
    a, model, log = new_array(), [], []
    for _ in range(600):
        op = rng.choice(["append", "append", "pop", "set", "get"])
        if op == "append":
            x = rng.randint(-99, 99)
            log.append(f"append({x})")
            a.append(x)
            model.append(x)
        elif op == "pop" and model:
            log.append("pop()")
            got, want = a.pop(), model.pop()
            assert got == want, f"pop() returned {got!r}, expected {want!r}; last operations: {log[-6:]}"
        elif op == "set" and model:
            i, x = rng.randrange(len(model)), rng.randint(-99, 99)
            log.append(f"set({i}, {x})")
            a.set(i, x)
            model[i] = x
        elif op == "get" and model:
            i = rng.randrange(len(model))
            assert a.get(i) == model[i], f"get({i}) returned {a.get(i)!r}, expected {model[i]!r}; last operations: {log[-6:]}"
        assert len(a) == len(model), f"len is {len(a)}, expected {len(model)}; last operations: {log[-6:]}"
    assert contents(a) == model, f"the array holds {contents(a)}, expected {model}"


# ----------------------------------------------------------------------------- step 6


@pytest.mark.parametrize(
    "start, i, x, want",
    [
        ([7, 3, 9], 0, 5, [5, 7, 3, 9]),
        ([7, 3, 9], 1, 5, [7, 5, 3, 9]),
        ([7, 3, 9], 2, 5, [7, 3, 5, 9]),
        ([7, 3, 9], 3, 5, [7, 3, 9, 5]),
        ([], 0, 5, [5]),
    ],
)
def test_step6_insert_shifts_the_later_values_right(start, i, x, want):
    a = filled(start)
    result = a.insert(i, x)
    assert result is None, f"insert({i}, {x}) returned {result!r}, expected None"
    assert contents(a) == want, f"{start} after insert({i}, {x}) is {contents(a)}, expected {want}"
    assert len(a) == len(want), f"{start} after insert({i}, {x}): len is {len(a)}, expected {len(want)}"


def test_step6_insert_into_a_full_block_grows_first():
    a = filled([1, 2, 3, 4])
    a.insert(1, 9)
    assert contents(a) == [1, 9, 2, 3, 4], f"[1, 2, 3, 4] after insert(1, 9) is {contents(a)}, expected [1, 9, 2, 3, 4]"
    assert a.capacity() == 8, f"inserting into a full block of 4 must double it, but capacity() is {a.capacity()}"
    b = new_array()
    for x in range(40):
        b.insert(0, x)
    assert contents(b) == list(range(39, -1, -1)), f"40 inserts at index 0 gave {contents(b)}"
    assert b.capacity() == 64, f"after 40 inserts capacity() is {b.capacity()}, expected 64"


@pytest.mark.parametrize(
    "start, i, value, want",
    [
        ([7, 3, 9, 4], 0, 7, [3, 9, 4]),
        ([7, 3, 9, 4], 1, 3, [7, 9, 4]),
        ([7, 3, 9, 4], 3, 4, [7, 3, 9]),
        ([5], 0, 5, []),
    ],
)
def test_step6_delete_shifts_the_later_values_left(start, i, value, want):
    a = filled(start)
    got = a.delete(i)
    assert got == value, f"delete({i}) on {start} returned {got!r}, expected {value!r}"
    assert contents(a) == want, f"{start} after delete({i}) is {contents(a)}, expected {want}"
    assert len(a) == len(want), f"{start} after delete({i}): len is {len(a)}, expected {len(want)}"
    with pytest.raises(IndexError):
        a.get(len(want))
    end = 60 if langs.compiled() else "end"
    a.append(end)
    assert contents(a) == want + [end], f"an append after delete({i}) on {start} gave {contents(a)}"


@pytest.mark.parametrize("values", [[], [5], [7, 3, 9], [1, 2, 3, 4]])
def test_step6_insert_and_delete_refuse_a_bad_index(values):
    n = len(values)
    for i in (n + 1, n + 9, -1):
        a = filled(values)
        with pytest.raises(IndexError):
            a.insert(i, 0)
        assert contents(a) == values, f"a refused insert({i}, 0) changed the array from {values} to {contents(a)}"
    for i in (n, n + 9, -1):
        a = filled(values)
        with pytest.raises(IndexError):
            a.delete(i)
        assert contents(a) == values, f"a refused delete({i}) changed the array from {values} to {contents(a)}"


def test_step6_random_operations_against_a_list():
    rng = random.Random(23)
    for _ in range(30):
        a, model, log = new_array(), [], []
        for _ in range(60):
            op = rng.choice(["insert", "insert", "delete", "append", "pop", "set"])
            if op == "insert":
                i, x = rng.randint(0, len(model)), rng.randint(0, 99)
                log.append(f"insert({i}, {x})")
                a.insert(i, x)
                model.insert(i, x)
            elif op == "append":
                x = rng.randint(0, 99)
                log.append(f"append({x})")
                a.append(x)
                model.append(x)
            elif op == "delete" and model:
                i = rng.randrange(len(model))
                log.append(f"delete({i})")
                got, want = a.delete(i), model.pop(i)
                assert got == want, f"delete({i}) returned {got!r}, expected {want!r}; operations so far: {log}"
            elif op == "pop" and model:
                log.append("pop()")
                got, want = a.pop(), model.pop()
                assert got == want, f"pop() returned {got!r}, expected {want!r}; operations so far: {log}"
            elif op == "set" and model:
                i, x = rng.randrange(len(model)), rng.randint(0, 99)
                log.append(f"set({i}, {x})")
                a.set(i, x)
                model[i] = x
            assert contents(a) == model, f"the array holds {contents(a)}, expected {model}; operations so far: {log}"
