"""pe02 · An In-Memory File System  (medium · 35 min)

Skills: class design, trie of dicts, path parsing, precise error semantics       Similar: LeetCode 588, LeetCode 71
Why it matters: practical-engineering rounds check that you can turn a loose spec into a clean
class whose edge cases are all decided, not that you know a trick. "Implement a basic file system
interface in Python" appears in one first-hand Google DeepMind research-engineer report (Glassdoor);
the levelled format below mirrors CodeSignal-style progressive assessments (the platform Mistral uses).

Problem
-------
Implement `class FileSystem` that stores directories and text files in memory. `FileSystem()`
starts with only the root directory "/". Solve it level by level; the tests are grouped the
same way (test_level1_..., test_level2_..., ...), so you can pass them incrementally.

Paths (all levels)
    * Every method takes absolute paths: a `str` starting with "/". Anything else (e.g. "a/b",
      "") raises ValueError.
    * "/" alone is the root: it always exists and is a directory.
    * Empty components are ignored, so "//a///b/" means "/a/b" (repeated and trailing "/" are
      harmless). Names are case-sensitive; you may assume "." and ".." never appear.

Level 1: the basic API
    mkdir(path) -> None         create the directory and any missing parents (like `mkdir -p`);
                                an already existing directory is fine (no-op, contents kept).
    write(path, content) -> None
                                create the file or overwrite it; `content` is a str ("" allowed).
    read(path) -> str           the file's content.
    ls(path) -> list[str]       directory: the names of its children, sorted ascending
                                (plain `sorted` on str); file: `[name of the file]`.

Level 2: append, and errors like a real file system
    append(path, content) -> None
                                add `content` to the end of the file, creating it if missing
                                (like opening with mode "a").
    Raise these built-in exceptions (all subclasses of OSError), with any message:
    * FileNotFoundError  the path, or one of its parent directories, does not exist.
                         write/append never create parent directories; only mkdir does.
    * NotADirectoryError a component that has to be a directory is a file, e.g.
                         write("/f/x", ...), read("/f/x"), ls("/f/x") or mkdir("/f/x") when /f is a file.
    * IsADirectoryError  read, write or append on a directory (including "/").
    * FileExistsError    mkdir(path) when path is an existing file.

Level 3: delete
    delete(path, recursive=False) -> None
    * A file, or an empty directory, is removed.
    * A non-empty directory is removed with everything under it only if recursive=True;
      otherwise raise plain OSError (not a subclass), like `rmdir` does: e.g.
      `OSError(errno.ENOTEMPTY, "Directory not empty", path)`. Nothing is changed.
    * The root can never be deleted: PermissionError. Missing path: FileNotFoundError.

Level 4: move
    move(src, dst) -> None      rename the file or directory at src (with its whole subtree) to dst.
    * src must exist: FileNotFoundError. src "/" cannot be moved: PermissionError.
    * dst equal to src, or inside src (moving "/a" to "/a/b/c"): plain OSError, since the tree
      would become detached. Careful: "/ab" is NOT inside "/a".
    * dst's parent must be an existing directory (FileNotFoundError / NotADirectoryError).
    * dst must not exist yet, no overwriting (this includes dst "/"): FileExistsError.
    * A failed move changes nothing.

If one call breaks several rules at once, raising any of the applicable errors is accepted;
the tests only check exact types for calls that break exactly one rule.

Examples
--------
    fs = FileSystem()
    fs.mkdir("/a/b/c")
    fs.write("/a/b/c/notes.txt", "hello")
    fs.append("/a/b/c/notes.txt", " world")
    fs.read("//a/b/c//notes.txt")      ->  'hello world'
    fs.ls("/a/b/")                     ->  ['c']
    fs.ls("/a/b/c/notes.txt")          ->  ['notes.txt']
    fs.read("/a/b")                    ->  IsADirectoryError
    fs.write("/x/y.txt", "")           ->  FileNotFoundError   (/x does not exist)
    fs.delete("/a")                    ->  OSError             (not empty)
    fs.move("/a/b", "/b")
    fs.ls("/")                         ->  ['a', 'b']
    fs.delete("/a", recursive=True)
    fs.read("/b/c/notes.txt")          ->  'hello world'

Constraints
-----------
Up to ~10^4 calls, paths up to ~50 components, names are non-empty strings without "/".

Aim for
-------
State the data structure before coding. Every call in O(depth of the path), plus O(k log k) for
an ls of k names; delete and move of a whole directory also O(depth), independent of subtree size.
Keep each error rule in one place (a path-walking helper) instead of repeating checks per method.
"""

from __future__ import annotations

import errno

# >>> HIDE
HINTS = [
    "Model the tree directly: a directory is a dict {name: child}, a file is just its content (a str). "
    "The root is one dict. How will you tell a file from a directory? (Careful: '' and {} are both falsy.)",
    "Write two helpers. `_parts(path)`: check it starts with '/', split on '/', drop empty strings. "
    "`_parent(path)`: walk every component except the last from the root, raising FileNotFoundError if a "
    "name is missing and NotADirectoryError if it is a file; return (parent_dict, last_name). Almost every "
    "method becomes 'find the parent, then inspect parent[name]'.",
    "delete is `del parent[name]` and move is `dst_parent[dst_name] = src_parent.pop(src_name)`: whole "
    "subtrees change place by reference in O(depth). Before moving, reject dst when its component list "
    "starts with src's component list (compare lists, not strings: '/ab'.startswith('/a') is True).",
]
# <<< HIDE


class FileSystem:
    def __init__(self) -> None:
        # >>> SOLUTION
        # Trie of dicts: a directory is a dict {name: child}; a file is its content (a str).
        # isinstance(node, dict) is the file/directory test; never use truthiness ("" and {}).
        self._root: dict[str, dict | str] = {}
        # === STUB
        # # TODO: decide how to store the tree (say it out loud first). Private helper methods,
        # #       e.g. to split a path or to walk to its parent directory, are welcome.
        # raise NotImplementedError
        # <<< SOLUTION
    # >>> HIDE
    # ---- helpers: every error rule about paths lives here, once ------------------------------
    @staticmethod
    def _parts(path: str) -> list[str]:
        if not isinstance(path, str) or not path.startswith("/"):
            raise ValueError(f"path must be absolute (start with '/'), got {path!r}")
        # "/a//b/".split("/") == ['', 'a', '', 'b', '']: dropping the empty strings is the whole
        # normalisation of repeated and trailing slashes.
        return [p for p in path.split("/") if p]

    def _walk_dirs(self, names: list[str], path: str) -> dict:
        """Follow `names` from the root; each one must be an existing directory."""
        node = self._root
        for name in names:
            if name not in node:
                raise FileNotFoundError(errno.ENOENT, "No such file or directory", path)
            node = node[name]
            if not isinstance(node, dict):
                raise NotADirectoryError(errno.ENOTDIR, "Not a directory", path)
        return node

    def _parent(self, path: str) -> tuple[dict, str | None]:
        """(directory that should contain `path`, last name); the name is None for the root."""
        parts = self._parts(path)
        if not parts:
            return self._root, None
        return self._walk_dirs(parts[:-1], path), parts[-1]

    def _file_parent(self, path: str) -> tuple[dict, str]:
        """Parent for a file operation: the target must not be a directory."""
        parent, name = self._parent(path)
        if name is None or isinstance(parent.get(name), dict):
            raise IsADirectoryError(errno.EISDIR, "Is a directory", path)
        return parent, name
    # <<< HIDE

    # ---- Level 1 ----------------------------------------------------------------------------
    def mkdir(self, path: str) -> None:
        """Create the directory and missing parents; an existing directory is a no-op."""
        # >>> SOLUTION
        parts = self._parts(path)
        node = self._root
        for i, name in enumerate(parts):
            child = node.get(name)
            if child is None:
                child = node[name] = {}
            elif not isinstance(child, dict):
                # A file is in the way: at the last component "the path exists", earlier
                # it means "this component is not a directory".
                if i == len(parts) - 1:
                    raise FileExistsError(errno.EEXIST, "File exists", path)
                raise NotADirectoryError(errno.ENOTDIR, "Not a directory", path)
            node = child
        # <<< SOLUTION

    def write(self, path: str, content: str) -> None:
        """Create or overwrite the file at path with content."""
        # >>> SOLUTION
        parent, name = self._file_parent(path)
        parent[name] = content
        # <<< SOLUTION

    def read(self, path: str) -> str:
        """Return the content of the file at path."""
        # >>> SOLUTION
        parent, name = self._file_parent(path)
        if name not in parent:
            raise FileNotFoundError(errno.ENOENT, "No such file or directory", path)
        return parent[name]
        # <<< SOLUTION

    def ls(self, path: str) -> list[str]:
        """Sorted child names of a directory, or [name] for a file."""
        # >>> SOLUTION
        parent, name = self._parent(path)
        if name is None:
            node = self._root
        elif name not in parent:
            raise FileNotFoundError(errno.ENOENT, "No such file or directory", path)
        else:
            node = parent[name]
        if isinstance(node, dict):
            return sorted(node)  # a new list: callers cannot mutate our tree through it
        return [name]
        # <<< SOLUTION

    # ---- Level 2 ----------------------------------------------------------------------------
    def append(self, path: str, content: str) -> None:
        """Append content to the file at path, creating the file if it is missing."""
        # >>> SOLUTION
        parent, name = self._file_parent(path)
        parent[name] = parent.get(name, "") + content
        # <<< SOLUTION

    # ---- Level 3 ----------------------------------------------------------------------------
    def delete(self, path: str, recursive: bool = False) -> None:
        """Remove a file or directory; a non-empty directory needs recursive=True."""
        # >>> SOLUTION
        parent, name = self._parent(path)
        if name is None:
            raise PermissionError(errno.EPERM, "Cannot delete the root directory", path)
        if name not in parent:
            raise FileNotFoundError(errno.ENOENT, "No such file or directory", path)
        node = parent[name]
        if isinstance(node, dict) and node and not recursive:
            raise OSError(errno.ENOTEMPTY, "Directory not empty", path)
        # Dropping the one reference frees the whole subtree: O(1) here, the GC does the rest.
        del parent[name]
        # <<< SOLUTION

    # ---- Level 4 ----------------------------------------------------------------------------
    def move(self, src: str, dst: str) -> None:
        """Rename the file or directory at src (with its subtree) to dst, which must not exist."""
        # >>> SOLUTION
        src_parts, dst_parts = self._parts(src), self._parts(dst)
        src_parent, src_name = self._parent(src)
        if src_name is None:
            raise PermissionError(errno.EPERM, "Cannot move the root directory", src)
        if src_name not in src_parent:
            raise FileNotFoundError(errno.ENOENT, "No such file or directory", src)
        # Compare component lists, not strings: "/ab" starts with "/a" but is not inside it.
        if dst_parts[: len(src_parts)] == src_parts:
            raise OSError(errno.EINVAL, "Cannot move a directory into itself", dst)
        dst_parent, dst_name = self._parent(dst)
        if dst_name is None or dst_name in dst_parent:
            raise FileExistsError(errno.EEXIST, "File exists", dst)
        # All checks passed, so nothing can fail after we start mutating: the move is atomic.
        dst_parent[dst_name] = src_parent.pop(src_name)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Design (say this first, it is half the grade in a practical round):
#   * Trie of dicts: each directory is a dict {name: child}, a file is its content. Walking a path
#     is one dict lookup per component, so every call is O(depth). ls sorts the k names: O(k log k).
#     delete and move re-link one reference: O(depth) whatever the subtree size.
#   * Alternative: a flat dict {"/a/b/f": content, "/a/b": DIR}. Simpler to start, but ls must scan
#     all N keys (or keep a sorted key list and bisect), and deleting or moving a directory rewrites
#     every key under it: O(subtree). Good to mention as the trade-off you rejected.
#   * Once you need metadata (size, mtime, permissions), switch the leaves to small classes, e.g.
#     @dataclass File(content: str, mode: int) and Dir(children: dict, mode: int); same algorithm.
#   * One helper (_parent) owns the FileNotFoundError / NotADirectoryError rules; methods then only
#     decide what the last component must be. Interviewers notice when checks are not copy-pasted.
#
# Common bugs:
#   * Truthiness as the type test: `if node:` treats the empty file "" and the empty dir {} alike.
#   * write() silently creating parent directories (real open() raises FileNotFoundError).
#   * mkdir("/f/x") with /f a file: NotADirectoryError, but mkdir("/f") itself: FileExistsError.
#   * ls on a file returning its content instead of [name]; forgetting to sort.
#   * move into its own subtree: pop() detaches /a, then /a/b no longer exists (or you create a
#     cycle). Check with component lists: string prefixes wrongly reject "/a" -> "/ab".
#   * Mutating before all checks passed (popping src, then discovering dst exists): a failed
#     move must leave the tree untouched.
#   * Returning the internal dict or a view from ls: the caller can then corrupt your state.
#
# Follow-ups interviewers ask:
#   * Sizes / `du`: store len(content) per file; a directory's size is the sum over its subtree.
#     Recompute by DFS (O(subtree)) or keep a cached size per directory and add the delta to every
#     ancestor on write/append/delete/move: O(depth) per update, O(1) query.
#   * glob / find("/a/**/*.txt"): DFS matching one component per level with
#     fnmatch.fnmatchcase; "**" means "zero or more directories" (branch: consume it or not).
#   * Permissions: mode bits per node; traversal needs x on every directory, create/delete needs
#     w on the parent, read needs r on the file. Raise PermissionError. Owners and groups next.
#   * Relative paths, a current directory, "." and "..": normalise with a stack (push names, pop on
#     "..", never above "/") before walking (LeetCode 71).
#   * Links: hard links make the tree a DAG (reference count before freeing); symlinks need a
#     resolution depth limit to stop loops (ELOOP).
#   * Thread safety: one lock around each public method is simple and correct. Finer: a lock per
#     directory, taken in a global order (e.g. by path) so two concurrent moves cannot deadlock.
#   * Real POSIX rename overwrites an existing file at dst, and `mv a dir/` moves a *into* dir.
#     Ask which semantics the interviewer wants before coding; here we forbid overwriting.
# Related: alg78 (trie), alg35 (LRU cache: another "design a class" round).
# <<< HIDE
