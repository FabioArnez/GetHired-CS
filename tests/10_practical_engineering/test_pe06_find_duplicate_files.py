import os
import tracemalloc

import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def write(root, rel, data):
    p = os.path.join(str(root), rel)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "wb") as f:
        f.write(data if isinstance(data, bytes) else data.encode())
    return p


def J(root, *rels):
    return [os.path.join(str(root), r) for r in rels]


def expect(root, *groups):
    return sorted(sorted(J(root, *g)) for g in groups)


# ---------------------------------------------------------------- level 1
def test_level1_example(tmp_path):
    write(tmp_path, "a.txt", "hello")
    write(tmp_path, "b.txt", "hello")
    write(tmp_path, "sub/c.txt", "hello")
    write(tmp_path, "sub/d.txt", "world")
    got = m.find_duplicates(str(tmp_path))
    assert got == expect(tmp_path, ["a.txt", "b.txt", "sub/c.txt"]), f"got {got}"


def test_level1_no_duplicates_and_empty_dir(tmp_path):
    assert m.find_duplicates(str(tmp_path)) == []
    write(tmp_path, "a", "x")
    write(tmp_path, "b", "y")
    assert m.find_duplicates(str(tmp_path)) == []


def test_level1_same_size_different_content(tmp_path):
    write(tmp_path, "a", "abcd")
    write(tmp_path, "b", "abce")
    write(tmp_path, "c", "abcd")
    assert m.find_duplicates(str(tmp_path)) == expect(tmp_path, ["a", "c"])


def test_level1_several_groups_sorted(tmp_path):
    write(tmp_path, "z/two_1", "22")
    write(tmp_path, "a/two_2", "22")
    write(tmp_path, "m/one_b", "1")
    write(tmp_path, "b/one_a", "1")
    write(tmp_path, "c/one_c", "1")
    write(tmp_path, "solo", "333")
    got = m.find_duplicates(str(tmp_path))
    assert got == expect(tmp_path, ["a/two_2", "z/two_1"], ["b/one_a", "c/one_c", "m/one_b"]), f"got {got}"
    assert [g[0] for g in got] == sorted(g[0] for g in got), "groups must be sorted by first path"
    assert all(isinstance(p, str) for g in got for p in g)


def test_level1_accepts_pathlike_and_trailing_slash(tmp_path):
    write(tmp_path, "a", "q")
    write(tmp_path, "d/b", "q")
    want = expect(tmp_path, ["a", "d/b"])
    assert m.find_duplicates(tmp_path) == want
    assert m.find_duplicates(str(tmp_path)) == want


def test_level1_bad_root(tmp_path):
    f = write(tmp_path, "f", "x")
    with pytest.raises(NotADirectoryError):
        m.find_duplicates(os.path.join(str(tmp_path), "missing"))
    with pytest.raises(NotADirectoryError):
        m.find_duplicates(f)


# ---------------------------------------------------------------- level 2
def test_level2_empty_files_are_duplicates(tmp_path):
    write(tmp_path, "e1", b"")
    write(tmp_path, "d/e2", b"")
    write(tmp_path, "e3", b"")
    write(tmp_path, "full", b"x")
    assert m.find_duplicates(str(tmp_path)) == expect(tmp_path, ["d/e2", "e1", "e3"])


def test_level2_symlinks_ignored(tmp_path):
    write(tmp_path, "real/a", "same")
    write(tmp_path, "real/b", "same")
    write(tmp_path, "lonely", "unique!")
    try:
        os.symlink(os.path.join(str(tmp_path), "real/a"), os.path.join(str(tmp_path), "link_a"))
        os.symlink(os.path.join(str(tmp_path), "lonely"), os.path.join(str(tmp_path), "link_lonely"))
        os.symlink(os.path.join(str(tmp_path), "real"), os.path.join(str(tmp_path), "link_dir"))
        os.symlink(str(tmp_path), os.path.join(str(tmp_path), "real", "cycle"))
    except (OSError, NotImplementedError):
        pytest.skip("symlinks not available")
    got = m.find_duplicates(str(tmp_path))
    assert got == expect(tmp_path, ["real/a", "real/b"]), f"symlinks must be ignored, got {got}"


def test_level2_prefix_and_late_difference(tmp_path):
    base = bytes(range(256)) * 40  # 10240 bytes
    write(tmp_path, "a", base)
    write(tmp_path, "b", base + b"\x00")  # a is a prefix of b
    write(tmp_path, "c", base[:-1] + b"\x00")  # differs only in the last byte
    write(tmp_path, "d", base)
    assert m.find_duplicates(str(tmp_path)) == expect(tmp_path, ["a", "d"])


def test_level2_binary_content_and_names_irrelevant(tmp_path):
    data = b"\xff\xfe\x00\r\n\x80"
    write(tmp_path, "x.bin", data)
    write(tmp_path, "sub/deep/er/no_extension", data)
    write(tmp_path, "y.txt", data.replace(b"\r\n", b"\n"))  # newline translation must not merge these
    assert m.find_duplicates(str(tmp_path)) == expect(tmp_path, ["sub/deep/er/no_extension", "x.bin"])


# ---------------------------------------------------------------- level 3
def test_level3_chunk_size_is_respected_for_correctness(tmp_path):
    write(tmp_path, "a", b"0123456789")
    write(tmp_path, "b", b"0123456789")
    write(tmp_path, "c", b"0123456780")  # differs after several chunks of 3
    for cs in (1, 3, 10, 4096):
        assert m.find_duplicates(str(tmp_path), chunk_size=cs) == expect(tmp_path, ["a", "b"]), cs


def test_level3_unique_size_files_are_never_opened(tmp_path):
    write(tmp_path, "a", "dup!")
    write(tmp_path, "b", "dup!")
    secret = write(tmp_path, "secret", "unique size")
    os.chmod(secret, 0)
    try:
        if os.access(secret, os.R_OK):
            pytest.skip("cannot make a file unreadable (running as root?)")
        assert m.find_duplicates(str(tmp_path)) == expect(tmp_path, ["a", "b"])
    finally:
        os.chmod(secret, 0o600)


def test_level3_unique_size_not_opened_spy(tmp_path, monkeypatch):
    write(tmp_path, "a", "dup!")
    write(tmp_path, "b", "dup!")
    write(tmp_path, "solo1", "unique size 1")
    write(tmp_path, "solo2", "another size!!")
    opened = []
    real_open = open

    def spy(file, *a, **k):
        opened.append(os.path.basename(str(file)))
        return real_open(file, *a, **k)

    monkeypatch.setattr("builtins.open", spy)
    monkeypatch.setattr("io.open", spy)
    assert m.find_duplicates(str(tmp_path)) == expect(tmp_path, ["a", "b"])
    assert not {"solo1", "solo2"} & set(opened), f"opened files with a unique size: {opened}"


def test_level3_memory_stays_small_for_big_files(tmp_path):
    size = 6 * 1024 * 1024
    block = os.urandom(1024)
    for name in ("big1", "big2"):
        with open(os.path.join(str(tmp_path), name), "wb") as f:
            for _ in range(size // 1024):
                f.write(block)
    tracemalloc.start()
    try:
        got = m.find_duplicates(str(tmp_path))
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()
    assert got == expect(tmp_path, ["big1", "big2"])
    assert peak < 2 * 1024 * 1024, f"peak Python memory {peak / 1e6:.1f} MB for 6 MB files: read in chunks, not whole files"


def test_level3_many_files(tmp_path):
    for i in range(300):
        write(tmp_path, f"d{i % 7}/f{i}", f"content-{i % 100:03d}")
    got = m.find_duplicates(str(tmp_path))
    assert len(got) == 100 and all(len(g) == 3 for g in got)
    assert sorted(p for g in got for p in g) == sorted(
        os.path.join(str(tmp_path), f"d{i % 7}", f"f{i}") for i in range(300)
    )


# ---------------------------------------------------------------- level 4
def test_level4_min_size(tmp_path):
    write(tmp_path, "s1", "ab")
    write(tmp_path, "s2", "ab")
    write(tmp_path, "e1", b"")
    write(tmp_path, "e2", b"")
    write(tmp_path, "b1", "abcdef")
    write(tmp_path, "b2", "abcdef")
    assert m.find_duplicates(str(tmp_path), min_size=3) == expect(tmp_path, ["b1", "b2"])
    assert m.find_duplicates(str(tmp_path), min_size=2) == expect(tmp_path, ["b1", "b2"], ["s1", "s2"])
    assert m.find_duplicates(str(tmp_path), min_size=1) == expect(tmp_path, ["b1", "b2"], ["s1", "s2"])
    assert m.find_duplicates(str(tmp_path)) == expect(tmp_path, ["b1", "b2"], ["e1", "e2"], ["s1", "s2"])


def test_level4_unreadable_file_is_skipped(tmp_path):
    write(tmp_path, "a", "same")
    write(tmp_path, "b", "same")
    bad = write(tmp_path, "bad", "same")  # same size, so the solution will try to read it
    write(tmp_path, "x", "other!")
    write(tmp_path, "y", "other!")
    os.chmod(bad, 0)
    try:
        if os.access(bad, os.R_OK):
            pytest.skip("cannot make a file unreadable (running as root?)")
        got = m.find_duplicates(str(tmp_path))
    finally:
        os.chmod(bad, 0o600)
    assert got == expect(tmp_path, ["a", "b"], ["x", "y"]), f"got {got}"
