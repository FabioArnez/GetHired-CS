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


class FileSystem:
    def __init__(self) -> None:
        # TODO: decide how to store the tree (say it out loud first). Private helper methods,
        #       e.g. to split a path or to walk to its parent directory, are welcome.
        raise NotImplementedError

    # ---- Level 1 ----------------------------------------------------------------------------
    def mkdir(self, path: str) -> None:
        """Create the directory and missing parents; an existing directory is a no-op."""
        # TODO: your code here
        raise NotImplementedError

    def write(self, path: str, content: str) -> None:
        """Create or overwrite the file at path with content."""
        # TODO: your code here
        raise NotImplementedError

    def read(self, path: str) -> str:
        """Return the content of the file at path."""
        # TODO: your code here
        raise NotImplementedError

    def ls(self, path: str) -> list[str]:
        """Sorted child names of a directory, or [name] for a file."""
        # TODO: your code here
        raise NotImplementedError

    # ---- Level 2 ----------------------------------------------------------------------------
    def append(self, path: str, content: str) -> None:
        """Append content to the file at path, creating the file if it is missing."""
        # TODO: your code here
        raise NotImplementedError

    # ---- Level 3 ----------------------------------------------------------------------------
    def delete(self, path: str, recursive: bool = False) -> None:
        """Remove a file or directory; a non-empty directory needs recursive=True."""
        # TODO: your code here
        raise NotImplementedError

    # ---- Level 4 ----------------------------------------------------------------------------
    def move(self, src: str, dst: str) -> None:
        """Rename the file or directory at src (with its subtree) to dst, which must not exist."""
        # TODO: your code here
        raise NotImplementedError
