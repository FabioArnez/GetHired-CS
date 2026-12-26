import copy
import random

from gymlib.loader import load_for

m = load_for(__file__)


def check(students):
    given = copy.deepcopy(students)
    flat = m.pack_marks(given)
    assert given == students, f"pack_marks changed its input: {students} became {given}"
    assert isinstance(flat, list), f"pack_marks({students}) returned a {type(flat).__name__}, expected a list"
    odd = [x for x in flat if type(x) is not int]
    assert not odd, f"pack_marks({students}) returned {flat}: every element must be an int, but it holds {odd[0]!r}"
    got = m.unpack_marks(list(flat))
    assert got == students, (
        f"the round trip fails: {students} was packed as {flat} and came back as {got!r}"
    )
    return flat


def test_examples():
    check([([7, 9], [8]), ([], [6, 6]), ([], [])])
    check([])
    check([([], [])])


def test_the_border_between_the_two_lists():
    a = [([7], [9])]
    b = [([7, 9], [])]
    c = [([], [7, 9])]
    lines = [m.pack_marks(x) for x in (a, b, c)]
    assert lines[0] != lines[1], f"{a} and {b} are both packed as {lines[0]}, so no reader can tell them apart"
    assert lines[0] != lines[2], f"{a} and {c} are both packed as {lines[0]}, so no reader can tell them apart"
    assert lines[1] != lines[2], f"{b} and {c} are both packed as {lines[1]}, so no reader can tell them apart"
    for students in (a, b, c):
        check(students)


def test_students_without_marks():
    lines = {tuple(check([([], [])] * n)) for n in range(5)}
    assert len(lines) == 5, "classes of 0, 1, 2, 3 and 4 students without marks must all be packed differently"
    check([([], []), ([1], []), ([], []), ([], [2]), ([], [])])


def test_marks_that_look_like_counts_or_separators():
    check([([0, 0], [0]), ([1], [1, 1]), ([2, 1], [])])
    check([([-1], [-1, -1]), ([-1, 0, -2], [])])
    check([([10**12, -(10**12)], [999])])


def test_two_calls_do_not_mix():
    a = [([1, 2], [3])]
    b = [([4], []), ([], [5])]
    flat_a, flat_b = m.pack_marks(a), m.pack_marks(b)
    assert m.unpack_marks(flat_a) == a, f"{a} did not come back after another class had been packed"
    assert m.unpack_marks(flat_b) == b, f"{b} did not come back"


def test_random_round_trips():
    rng = random.Random(9)
    for _ in range(400):
        students = [
            ([rng.randint(-2, 3) for _ in range(rng.randint(0, 3))], [rng.randint(-2, 3) for _ in range(rng.randint(0, 3))])
            for _ in range(rng.randint(0, 5))
        ]
        check(students)


def test_large_class_in_linear_time():
    n = 100_000
    students = [([k % 10], [k % 7]) for k in range(n)]
    got = m.unpack_marks(m.pack_marks(students))
    assert got == students, f"the round trip fails for a class of {n} students with two marks each"
