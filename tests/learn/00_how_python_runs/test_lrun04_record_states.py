import random

from gymlib.loader import load_for

m = load_for(__file__)


def reference(steps):
    out = []
    pile = ()  # a tuple cannot be changed, so every state is a separate value by construction
    for step in steps:
        if step >= 0:
            pile = pile + (step,)
        elif pile:
            pile = pile[:-1]
        out.append(list(pile))
    return out


def check(steps):
    given = list(steps)
    got = m.record_states(given)
    call = f"record_states({steps})"
    want = reference(steps)
    assert isinstance(got, list), f"{call} returned {got!r}, expected a list of lists"
    one_object = len(got) > 1 and all(record is got[0] for record in got)
    note = " All your records are one and the same list object: record a copy of the pile." if one_object else ""
    assert got == want, f"{call} returned {got!r}, expected {want}.{note}"
    assert given == steps, f"{call} changed the caller's list of steps: it is now {given}"
    shared = [(i, j) for j in range(len(got)) for i in range(j) if got[i] is got[j]]
    assert not shared, f"{call}: records {shared[0][0]} and {shared[0][1]} are the same list object, expected separate lists"


def test_examples():
    check([5, 7, -1, 3])
    check([-1, 4])
    check([2, -1, -1])


def test_only_putting_on():
    check([1])
    check([1, 2, 3])
    check([0, 0])


def test_taking_from_an_empty_pile_does_nothing():
    check([-1])
    check([-5, -5, 8])
    check([3, -1, -1, -1, 4])


def test_equal_records_are_still_separate_lists():
    # the pile looks the same after steps 0 and 2, and after the last two steps
    check([6, 9, -1])
    check([4, -1, -1])


def test_changing_one_record_leaves_the_others():
    got = m.record_states([1, 2, 3])
    got[0].append(99)
    rest = got[1:]
    assert rest == [[1, 2], [1, 2, 3]], (
        f"after got = record_states([1, 2, 3]) and got[0].append(99), the other records are {rest}, "
        "expected [[1, 2], [1, 2, 3]]"
    )


def test_no_steps():
    assert m.record_states([]) == [], "record_states([]) must return [] (no steps, no records)"


def test_random_against_reference():
    rng = random.Random(8)
    for _ in range(300):
        steps = [rng.choice([-1, -2, 0, 1, 2, 3]) for _ in range(rng.randint(0, 9))]
        check(steps)


def test_a_thousand_steps():
    steps = list(range(500)) + [-1] * 500
    got = m.record_states(steps)
    assert len(got) == 1000, f"1000 steps must give 1000 records, got {len(got)}"
    assert got[499] == list(range(500)), "after 500 items are put on, the record must hold all 500 in order"
    assert got[-1] == [], f"after all 500 are taken off again, the last record must be [], got {got[-1]!r}"
