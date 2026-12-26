import random

from gymlib.loader import load_for

m = load_for(__file__)


def expect_error(exc, call, *args, exact=False, **kwargs):
    """Assert that call(*args, **kwargs) raises exc (exactly exc if exact=True)."""
    shown = ", ".join([repr(a) for a in args] + [f"{k}={v!r}" for k, v in kwargs.items()])
    name = f"{call.__name__}({shown})"
    try:
        call(*args, **kwargs)
    except NotImplementedError:
        raise
    except Exception as e:  # noqa: BLE001 - we want a readable message for any wrong type
        ok = type(e) is exc if exact else isinstance(e, exc)
        assert ok, f"{name} raised {type(e).__name__}({e}), expected {'exactly ' if exact else ''}{exc.__name__}"
        return
    raise AssertionError(f"{name} returned normally, expected {exc.__name__}")


def snapshot(fs, path="/"):
    """The whole tree as nested dicts {name: content or dict}, using only ls and read."""
    out = {}
    for name in fs.ls(path):
        child = path.rstrip("/") + "/" + name
        try:
            out[name] = fs.read(child)
        except IsADirectoryError:
            out[name] = snapshot(fs, child)
    return out


def example_fs():
    fs = m.FileSystem()
    fs.mkdir("/a/b/c")
    fs.write("/a/b/c/notes.txt", "hello")
    fs.write("/a/top.txt", "t")
    return fs


# ---- Level 1 --------------------------------------------------------------------------------
def test_level1_basic_api():
    fs = m.FileSystem()
    assert fs.ls("/") == [], "a new file system has an empty root"
    fs.mkdir("/a/b/c")
    fs.write("/a/b/c/notes.txt", "hello")
    assert fs.read("/a/b/c/notes.txt") == "hello"
    assert fs.ls("/") == ["a"]
    assert fs.ls("/a") == ["b"]
    assert fs.ls("/a/b/c") == ["notes.txt"]
    assert fs.ls("/a/b/c/notes.txt") == ["notes.txt"], "ls on a file returns [its name]"


def test_level1_ls_is_sorted():
    fs = m.FileSystem()
    for name in ["zeta", "b", "B", "a10", "a2", "_x"]:
        fs.write("/" + name, name)
    fs.mkdir("/m")
    got = fs.ls("/")
    want = sorted(["zeta", "b", "B", "a10", "a2", "_x", "m"])
    assert got == want, f"ls('/') = {got}, expected {want} (plain sorted order of files and dirs)"
    assert fs.ls("/m") == [], "an empty directory lists as []"


def test_level1_write_overwrites_and_empty_files():
    fs = m.FileSystem()
    fs.write("/f", "one")
    fs.write("/f", "two")
    assert fs.read("/f") == "two", "write must overwrite, not append"
    fs.write("/empty", "")
    assert fs.read("/empty") == "", "an empty file is still a file"
    assert fs.ls("/empty") == ["empty"], "ls on an empty file returns [name] (do not test truthiness)"
    assert fs.ls("/") == ["empty", "f"]


def test_level1_mkdir_creates_parents_and_is_idempotent():
    fs = m.FileSystem()
    fs.mkdir("/x/y/z")
    fs.write("/x/y/z/f.txt", "keep")
    fs.mkdir("/x/y/z")  # already exists: no-op
    fs.mkdir("/x/y")
    fs.mkdir("/")
    assert fs.read("/x/y/z/f.txt") == "keep", "mkdir on an existing directory must keep its contents"
    fs.mkdir("/x/w")
    assert fs.ls("/x") == ["w", "y"]


def test_level1_path_normalisation():
    fs = m.FileSystem()
    fs.mkdir("//a///b/")
    assert fs.ls("/") == ["a"], "'//a///b/' means '/a/b'"
    assert fs.ls("/a") == ["b"]
    fs.write("/a//b//f.txt", "data")
    assert fs.read("/a/b/f.txt") == "data"
    assert fs.read("//a/b/f.txt") == "data"
    assert fs.ls("/a/b/") == ["f.txt"]
    assert fs.ls("///") == ["a"], "'///' is the root"
    assert fs.ls("/a/b/f.txt/") == ["f.txt"]


def test_level1_names_are_case_sensitive():
    fs = m.FileSystem()
    fs.write("/File", "upper")
    fs.write("/file", "lower")
    assert fs.read("/File") == "upper" and fs.read("/file") == "lower"


# ---- Level 2 --------------------------------------------------------------------------------
def test_level2_append():
    fs = m.FileSystem()
    fs.append("/log", "a")  # creates the file
    fs.append("/log", "b")
    fs.append("//log/", "c")
    assert fs.read("/log") == "abc"
    fs.write("/e", "")
    fs.append("/e", "x")
    assert fs.read("/e") == "x"


def test_level2_relative_paths_raise_value_error():
    fs = example_fs()
    for bad in ["a/b", "", "a"]:
        expect_error(ValueError, fs.mkdir, bad)
        expect_error(ValueError, fs.write, bad, "x")
        expect_error(ValueError, fs.append, bad, "x")
        expect_error(ValueError, fs.read, bad)
        expect_error(ValueError, fs.ls, bad)


def test_level2_file_not_found():
    fs = example_fs()
    before = snapshot(fs)
    expect_error(FileNotFoundError, fs.read, "/nope")
    expect_error(FileNotFoundError, fs.read, "/a/b/missing.txt")
    expect_error(FileNotFoundError, fs.ls, "/nope")
    expect_error(FileNotFoundError, fs.ls, "/nope/deeper")
    expect_error(FileNotFoundError, fs.write, "/x/y.txt", "")
    expect_error(FileNotFoundError, fs.append, "/a/q/y.txt", "")
    assert snapshot(fs) == before, "write/append must not create parent directories"


def test_level2_not_a_directory():
    fs = example_fs()
    before = snapshot(fs)
    f = "/a/top.txt"
    expect_error(NotADirectoryError, fs.write, f + "/x", "")
    expect_error(NotADirectoryError, fs.append, f + "/x", "")
    expect_error(NotADirectoryError, fs.read, f + "/x")
    expect_error(NotADirectoryError, fs.ls, f + "/x")
    expect_error(NotADirectoryError, fs.mkdir, f + "/x")
    expect_error(NotADirectoryError, fs.mkdir, f + "/x/y")
    assert snapshot(fs) == before, "a failed call must not change the tree"


def test_level2_is_a_directory():
    fs = example_fs()
    before = snapshot(fs)
    for d in ["/a", "/a/b/", "/"]:
        expect_error(IsADirectoryError, fs.read, d)
        expect_error(IsADirectoryError, fs.write, d, "x")
        expect_error(IsADirectoryError, fs.append, d, "x")
    assert snapshot(fs) == before


def test_level2_file_exists():
    fs = example_fs()
    expect_error(FileExistsError, fs.mkdir, "/a/top.txt")
    expect_error(FileExistsError, fs.mkdir, "//a/top.txt/")
    assert fs.read("/a/top.txt") == "t"


# ---- Level 3 --------------------------------------------------------------------------------
def test_level3_delete_file_and_empty_directory():
    fs = example_fs()
    fs.delete("/a/top.txt")
    assert fs.ls("/a") == ["b"]
    expect_error(FileNotFoundError, fs.read, "/a/top.txt")
    fs.mkdir("/a/empty")
    fs.delete("//a/empty/")
    assert fs.ls("/a") == ["b"]
    fs.write("/g", "x")
    fs.delete("/g", recursive=True)  # recursive=True on a file is fine
    assert fs.ls("/") == ["a"]


def test_level3_non_empty_directory_needs_recursive():
    fs = example_fs()
    before = snapshot(fs)
    expect_error(OSError, fs.delete, "/a", exact=True)
    expect_error(OSError, fs.delete, "/a/b", exact=True)
    assert snapshot(fs) == before, "a refused delete must not change the tree"
    fs.delete("/a/b", recursive=True)
    assert fs.ls("/a") == ["top.txt"]
    expect_error(FileNotFoundError, fs.read, "/a/b/c/notes.txt")
    expect_error(FileNotFoundError, fs.ls, "/a/b")
    fs.mkdir("/a/b")
    assert fs.ls("/a/b") == [], "a directory recreated after delete starts empty"


def test_level3_delete_errors():
    fs = example_fs()
    expect_error(FileNotFoundError, fs.delete, "/nope")
    expect_error(FileNotFoundError, fs.delete, "/a/nope", recursive=True)
    expect_error(NotADirectoryError, fs.delete, "/a/top.txt/x")
    expect_error(PermissionError, fs.delete, "/")
    expect_error(PermissionError, fs.delete, "//", recursive=True)
    expect_error(ValueError, fs.delete, "a")
    assert fs.read("/a/b/c/notes.txt") == "hello"


# ---- Level 4 --------------------------------------------------------------------------------
def test_level4_move_file():
    fs = example_fs()
    fs.move("/a/top.txt", "/a/renamed.txt")
    assert fs.ls("/a") == ["b", "renamed.txt"]
    assert fs.read("/a/renamed.txt") == "t"
    fs.move("/a/renamed.txt", "//a/b/c//moved.txt")
    assert fs.ls("/a/b/c") == ["moved.txt", "notes.txt"]
    expect_error(FileNotFoundError, fs.read, "/a/renamed.txt")


def test_level4_move_directory_with_subtree():
    fs = example_fs()
    fs.move("/a/b", "/b")
    assert fs.ls("/") == ["a", "b"]
    assert fs.ls("/a") == ["top.txt"], "the source must disappear after a move"
    assert fs.read("/b/c/notes.txt") == "hello"
    fs.mkdir("/a/b")
    assert fs.ls("/a/b") == [], "recreating the old path gives a new, empty directory"
    fs.write("/b/c/new.txt", "n")
    expect_error(FileNotFoundError, fs.read, "/a/b/c/new.txt")
    fs.delete("/a", recursive=True)
    assert snapshot(fs) == {"b": {"c": {"new.txt": "n", "notes.txt": "hello"}}}


def test_level4_move_errors_change_nothing():
    fs = example_fs()
    fs.write("/other", "o")
    before = snapshot(fs)
    expect_error(FileNotFoundError, fs.move, "/nope", "/x")
    expect_error(FileNotFoundError, fs.move, "/a/top.txt", "/no/such/dir")
    expect_error(NotADirectoryError, fs.move, "/a/b", "/other/b")
    expect_error(FileExistsError, fs.move, "/a/top.txt", "/other")
    expect_error(FileExistsError, fs.move, "/other", "/a/b")
    expect_error(FileExistsError, fs.move, "/other", "/")
    expect_error(OSError, fs.move, "/a", "/a/b/c/inside", exact=True)
    expect_error(OSError, fs.move, "/a/b", "/a/b/new", exact=True)
    expect_error(OSError, fs.move, "/a", "//a/")  # onto itself
    expect_error(OSError, fs.move, "/", "/x")  # root: PermissionError (any OSError accepted)
    expect_error(ValueError, fs.move, "a", "/x")
    expect_error(ValueError, fs.move, "/other", "x")
    assert snapshot(fs) == before, "a failed move must leave the tree untouched"


def test_level4_string_prefix_is_not_a_subdirectory():
    fs = m.FileSystem()
    fs.mkdir("/a/sub")
    fs.move("/a", "/ab")  # "/ab".startswith("/a") but /ab is not inside /a
    assert fs.ls("/") == ["ab"]
    fs.move("/ab/sub", "/ab/subdir")
    assert fs.ls("/ab") == ["subdir"]


# ---- All levels: random differential test against a simple flat reference --------------------
class FlatFS:
    """Brute-force reference: a flat dict {tuple of names: None for a dir, str for a file}."""

    def __init__(self):
        self.e = {(): None}

    @staticmethod
    def _t(path):
        assert path.startswith("/")
        return tuple(p for p in path.split("/") if p)

    def _parents(self, t):
        for i in range(len(t)):
            if t[:i] not in self.e:
                raise FileNotFoundError
            if self.e[t[:i]] is not None:
                raise NotADirectoryError

    def _under(self, t):
        return [k for k in self.e if len(k) > len(t) and k[: len(t)] == t]

    def mkdir(self, path):
        t = self._t(path)
        for i in range(1, len(t) + 1):
            if t[:i] not in self.e:
                self.e[t[:i]] = None
            elif self.e[t[:i]] is not None:
                raise FileExistsError if i == len(t) else NotADirectoryError

    def write(self, path, content, append=False):
        t = self._t(path)
        self._parents(t)
        if t in self.e and self.e[t] is None:
            raise IsADirectoryError
        self.e[t] = (self.e.get(t, "") if append else "") + content

    def append(self, path, content):
        self.write(path, content, append=True)

    def read(self, path):
        t = self._t(path)
        self._parents(t)
        if t not in self.e:
            raise FileNotFoundError
        if self.e[t] is None:
            raise IsADirectoryError
        return self.e[t]

    def ls(self, path):
        t = self._t(path)
        self._parents(t)
        if t not in self.e:
            raise FileNotFoundError
        if self.e[t] is not None:
            return [t[-1]]
        return sorted(k[-1] for k in self._under(t) if len(k) == len(t) + 1)

    def delete(self, path, recursive=False):
        t = self._t(path)
        if not t:
            raise PermissionError
        self._parents(t)
        if t not in self.e:
            raise FileNotFoundError
        under = self._under(t)
        if under and not recursive:
            raise OSError
        for k in under + [t]:
            del self.e[k]

    def move(self, src, dst):
        s, d = self._t(src), self._t(dst)
        if not s:
            raise PermissionError
        self._parents(s)
        if s not in self.e:
            raise FileNotFoundError
        if d[: len(s)] == s:
            raise OSError
        self._parents(d)
        if d in self.e:
            raise FileExistsError
        for k in [s] + self._under(s):
            self.e[d + k[len(s):]] = self.e.pop(k)


def random_path(rng):
    names = [rng.choice(["a", "b", "ab", "f.txt"]) for _ in range(rng.randint(0, 3))]
    path = "".join("/" * rng.choice([1, 1, 1, 2]) + n for n in names) or "/"
    return path + "/" if rng.random() < 0.2 else path


def random_call(rng):
    op = rng.choice(["mkdir", "mkdir", "write", "write", "append", "read", "ls", "delete", "move"])
    if op in ("write", "append"):
        return op, (random_path(rng), rng.choice(["", "x", "yz"])), {}
    if op == "delete":
        return op, (random_path(rng),), {"recursive": rng.random() < 0.5}
    if op == "move":
        return op, (random_path(rng), random_path(rng)), {}
    return op, (random_path(rng),), {}


def test_all_levels_random_against_flat_reference():
    rng = random.Random(1)
    for trial in range(150):
        fs, ref, log = m.FileSystem(), FlatFS(), []
        for _ in range(30):
            op, args, kwargs = random_call(rng)
            log.append(f"{op}{args}{' ' + str(kwargs) if kwargs else ''}")
            where = f"trial {trial}, calls:\n  " + "\n  ".join(log)
            try:
                want, want_err = getattr(ref, op)(*args, **kwargs), None
            except OSError as e:
                want, want_err = None, e
            try:
                got, got_err = getattr(fs, op)(*args, **kwargs), None
            except NotImplementedError:
                raise
            except Exception as e:  # noqa: BLE001
                got, got_err = None, e
            if want_err is not None:
                assert isinstance(got_err, OSError), (
                    f"expected an OSError subclass (reference raised {type(want_err).__name__}), "
                    f"got {type(got_err).__name__ if got_err else 'no error'} at\n{where}"
                )
            else:
                assert got_err is None, f"unexpected {type(got_err).__name__}({got_err}) at\n{where}"
                if op in ("read", "ls"):
                    assert got == want, f"{op} returned {got!r}, expected {want!r} at\n{where}"
            assert snapshot(fs) == snapshot(ref), f"tree differs from the reference after\n{where}"
