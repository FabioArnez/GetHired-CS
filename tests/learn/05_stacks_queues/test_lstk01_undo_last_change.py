import random

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


def as_given(commands):
    """The commands in the form in which the learner's language gets them.

    In C++ and Rust all tuples of a list have the same type, so an "undo" has an empty key and the value 0 there.
    """
    if langs.compiled():
        return [("undo", "", 0) if command == ("undo",) else command for command in commands]
    return list(commands)


def brute(settings, commands):
    """Keep a full copy of the settings for every change that is still open, and go back one copy per undo."""
    copies = [dict(settings)]
    for command in commands:
        if command[0] == "set":
            newer = dict(copies[-1])
            newer[command[1]] = command[2]
            copies.append(newer)
        elif len(copies) > 1:
            copies.pop()
    return copies[-1]


def check(settings, commands):
    before = dict(settings)
    got = m.apply_commands(settings, as_given(commands))
    want = brute(before, commands)
    assert got == want, f"apply_commands({before}, {commands}) returned {got!r}, expected {want!r}"
    assert settings == before, f"apply_commands changed the dict it was given: it was {before}, now it is {settings}"


def test_examples():
    check({"size": 10, "width": 80}, [("set", "size", 12), ("set", "width", 60), ("undo",)])
    check({"size": 10}, [("set", "size", 12), ("set", "size", 14), ("undo",), ("undo",)])
    check({"size": 10}, [("undo",), ("set", "size", 12)])
    check({"size": 10}, [("set", "size", 12), ("undo",), ("undo",), ("set", "size", 7)])


def test_set_without_undo():
    check({"a": 1, "b": 2}, [("set", "a", 5)])
    check({"a": 1, "b": 2}, [("set", "a", 5), ("set", "b", 6), ("set", "a", 7)])
    check({"a": 1}, [])  # no commands, together with inputs that reach the missing lines


def test_undo_restores_the_value_before_the_change():
    # the value to go back to is the one from before the change, not the starting value
    check({"a": 1}, [("set", "a", 5), ("set", "a", 9), ("undo",)])
    check({"a": 1, "b": 2}, [("set", "a", 5), ("set", "b", 6), ("set", "a", 7), ("undo",), ("undo",)])


def test_undo_takes_the_most_recent_open_change():
    # set, set, undo, set, undo, undo: the last undo reaches back over a change that was already taken back
    check({"a": 0, "b": 0}, [("set", "a", 1), ("set", "b", 2), ("undo",), ("set", "b", 3), ("undo",), ("undo",)])
    check({"a": 0, "b": 0, "c": 0}, [("set", "c", 4), ("set", "a", 1), ("undo",), ("set", "b", 2)])


def test_more_undos_than_changes():
    check({"a": 1}, [("undo",), ("undo",)])
    check({"a": 1}, [("set", "a", 2), ("undo",), ("undo",), ("undo",), ("set", "a", 3)])


def test_setting_the_same_value_is_still_a_change():
    check({"a": 1}, [("set", "a", 5), ("set", "a", 5), ("undo",)])
    check({"a": 1}, [("set", "a", 1), ("set", "a", 4), ("undo",), ("undo",), ("undo",)])


def test_random_against_full_copies():
    rng = random.Random(11)
    keys = ["a", "b", "c"]
    for _ in range(300):
        settings = {key: rng.randint(0, 3) for key in keys}
        commands = []
        for _ in range(rng.randint(1, 12)):
            if rng.random() < 0.45:
                commands.append(("undo",))
            else:
                commands.append(("set", rng.choice(keys), rng.randint(0, 9)))
        check(settings, commands)


def test_long_history():
    n = 100_000
    commands = [("set", "a", i) for i in range(1, n + 1)] + [("undo",)] * (n - 1)
    got = m.apply_commands({"a": 0, "b": 7}, as_given(commands))
    assert got == {"a": 1, "b": 7}, (
        f"{n} changes of 'a' (to 1, 2, ..., {n}) and then {n - 1} undos leave the first change: "
        f"expected {{'a': 1, 'b': 7}}, got {got!r}"
    )
