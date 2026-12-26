import random

from gymlib.loader import load_for

m = load_for(__file__)

SIZES = {1: 2, 2: 4, 3: 0}


def check(commands, sizes=SIZES):
    """Glue the commands together and ask for them back."""
    stream = [x for command in commands for x in command]
    given = list(stream)
    got = m.split_commands(given, dict(sizes))
    assert got == commands, f"split_commands({stream}, {sizes}) returned {got!r}, expected {commands!r}"
    assert given == stream, f"split_commands changed its input: {stream} became {given}"


def test_examples():
    check([[1, 5, 5], [3], [2, 0, 0, 3, 1]])
    check([[3], [3], [1, 1, 1]])
    check([])
    check([[1, 0, 0]])


def test_one_command():
    check([[2, 9, 8, 7, 6]])
    check([[3]])


def test_numbers_that_look_like_kinds():
    check([[1, 3, 3], [1, 2, 1], [2, 1, 1, 2, 3], [3], [1, 3, 1]])


def test_another_table():
    check([[7, -1], [0, 4, 4, 4], [7, 0], [5]], {7: 1, 0: 3, 5: 0})


def test_random_streams():
    rng = random.Random(6)
    for _ in range(300):
        sizes = {kind: rng.randint(0, 4) for kind in range(1, 5)}
        commands = []
        for _ in range(rng.randint(1, 7)):
            kind = rng.randint(1, 4)
            commands.append([kind] + [rng.randint(0, 5) for _ in range(sizes[kind])])
        check(commands, sizes)


def test_large_stream_in_one_pass():
    n = 100_000
    commands = [[1, k, k] if k % 2 else [3] for k in range(n)]
    stream = [x for command in commands for x in command]
    got = m.split_commands(stream, SIZES)
    assert len(got) == n and got == commands, f"wrong result on a stream of {n} short commands ({len(got)} returned)"
