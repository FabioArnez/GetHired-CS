import math
import random
import time

import pytest

from gymlib import langs
from gymlib.loader import load_for

m = load_for(__file__)


class CountingList(list):
    """A list that counts how many of its values are read (by index, by slice, by a loop or by a scan)."""

    reads = 0

    def __getitem__(self, index):
        out = list.__getitem__(self, index)
        self.reads += len(out) if isinstance(index, slice) else 1
        return out

    def __iter__(self):
        for i in range(len(self)):
            self.reads += 1
            yield list.__getitem__(self, i)

    def __contains__(self, value):
        self.reads += len(self)
        return list.__contains__(self, value)

    def index(self, *args):
        self.reads += len(self)
        return list.index(self, *args)


def brute(before, after):
    for i in range(len(after)):
        if before[i] != after[i]:
            return i
    return len(after)


def check(before, position):
    after = before[:position] + before[position + 1 :]
    want = brute(before, after)
    assert want == position, "the test itself is wrong"
    got = m.deleted_position(list(before), list(after))
    assert got == want, f"deleted_position({before}, {after}) returned {got!r}, expected {want!r}"


def test_examples():
    check([7, 3, 9, 4], 2)
    check([7, 3, 9, 4], 0)
    check([7, 3, 9, 4], 3)
    check([5], 0)


def test_first_and_last_song():
    for n in (1, 2, 3, 4, 9, 16):
        songs = list(range(100, 100 + n))
        check(songs, 0)
        check(songs, n - 1)


def test_every_position_of_short_playlists():
    rng = random.Random(21)
    for n in range(1, 25):
        songs = rng.sample(range(1000), n)
        for position in range(n):
            check(songs, position)


def test_random_playlists_in_no_order():
    rng = random.Random(22)
    for _ in range(300):
        n = rng.randint(1, 60)
        songs = rng.sample(range(-500, 500), n)
        check(songs, rng.randrange(n))


@pytest.mark.not_for("cpp", "rust", reason="a compiled answer gets a copy of the lists, so nobody can count what it reads")
def test_reads_few_ids_of_long_playlists():
    rng = random.Random(23)
    n = 200_000
    songs = rng.sample(range(10 * n), n)
    limit = 2 * (math.ceil(math.log2(n)) + 2)
    for position in (0, 1, n // 3, n - 2, n - 1):
        before = CountingList(songs)
        after = CountingList(songs[:position] + songs[position + 1 :])
        got = m.deleted_position(before, after)
        assert got == position, f"on a playlist of {n} songs with song {position} deleted, got {got!r}, expected {position}"
        reads = before.reads + after.reads
        assert reads <= limit, (
            f"deleted_position read {reads} ids of two playlists of about {n} songs; "
            f"halving reads about {2 * math.ceil(math.log2(n))}, and the test allows {limit}"
        )


def test_many_searches_in_long_playlists():
    rng = random.Random(24)
    n, searches = (500_000, 2_000) if langs.compiled() else (200_000, 200)
    songs = rng.sample(range(10 * n), n)
    elapsed = 0.0
    for position in (n // 3, n - 1):
        after = songs[:position] + songs[position + 1 :]
        start = time.perf_counter()
        got = {m.deleted_position(songs, after) for _ in range(searches // 2)}
        elapsed += time.perf_counter() - start
        assert got == {position}, f"on a playlist of {n} songs with song {position} deleted, got {got}, expected {position}"
    assert elapsed < 1, (
        f"{searches} searches in playlists of {n} songs took {elapsed:.1f} s; "
        "each one should look at about 20 positions, not walk along the lists"
    )
