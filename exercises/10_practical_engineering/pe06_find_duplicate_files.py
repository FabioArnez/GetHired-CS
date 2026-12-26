"""pe06 · Find Duplicate Files  (medium · 25 min)

Skills: filesystem walking, bucketing by a cheap key before an expensive one, chunked hashing, edge cases    Similar: LeetCode 609
Why it matters: reported Anthropic live-coding tasks include finding duplicate files (prep-site report, not an
official list). It is a "practical" round: no trick, but the interviewer watches whether you avoid reading every
byte of every file, hash in chunks instead of loading files into memory, and handle symlinks, empty files and
unreadable files. The same pattern (cheap key first, exact check last) is dataset de-duplication for training
corpora, which every LLM lab does. This exact task is illustrative, not a guaranteed question.

Problem
-------
Implement `find_duplicates(root, chunk_size=65536, min_size=0)`. It walks the directory tree under `root` (a `str`
or `os.PathLike`) and returns the groups of files that have byte-for-byte identical content.
The spec grows in four levels (tests test_level<N>_...); run one level with:  pytest <test file> -k level1

Level 1 - the basic API
    * Each file is reported as a `str` path: `os.path.join(str(root), <path relative to root>)`, so the paths
      start with the root exactly as given.
    * The result is a list of groups; each group is a sorted list of paths (plain string order); the groups
      are sorted by their first path. Only groups with at least 2 files are returned.
    * A tree without duplicates gives `[]`. Files with the same size but different content are not duplicates.
    * Subdirectories are searched recursively. File names do not matter, only content.
    * A `root` that is not an existing directory raises `NotADirectoryError`.

Level 2 - edge cases
    * Symlinks are ignored completely: a symlink to a file is not reported and never makes a group, and
      symlinked directories are not followed. Only regular files count.
    * Empty files all have identical content, so two or more empty files form one group.
    * Files that only differ in a late byte, or one of which is a prefix of the other, are different.

Level 3 - efficiency
    * Files can be huge: read them in pieces of `chunk_size` bytes (never `read()` a whole file), so memory use
      stays small however large the files are.
    * Two files can only be equal if they have the same size. A file whose size is unique in the whole tree
      must never be opened (the test makes one unreadable and it must not matter).
    * Compare same-size files by their SHA-256 digest (`hashlib.sha256`).

Level 4 - robustness
    * `min_size`: files smaller than `min_size` bytes are ignored (default 0 = keep everything).
    * A file that cannot be read (`OSError`, e.g. permission denied) is skipped silently; it must not stop
      the search or spoil the groups of the other files.

Examples
--------
    # root/
    #   a.txt      "hello"
    #   b.txt      "hello"
    #   sub/c.txt  "hello"
    #   sub/d.txt  "world"        <- same size as the others, different content
    find_duplicates(root)  ->  [[root/a.txt, root/b.txt, root/sub/c.txt]]   # (as os.path.join strings)

Constraints
-----------
Up to ~10^5 files, files up to many GB. Standard library only.

Aim for
-------
One pass to collect sizes (os.walk / os.scandir, no file reads); hash only files whose size is shared; read in
chunks. Say out loud: "bucket by size, then by hash, and the hash is only a filter we could confirm byte by byte".
"""

from __future__ import annotations

import os


def _sha256_of(path: str, chunk_size: int) -> str:
    # TODO: your code here
    raise NotImplementedError


def find_duplicates(root, chunk_size: int = 65536, min_size: int = 0) -> list[list[str]]:
    # TODO: your code here
    raise NotImplementedError
