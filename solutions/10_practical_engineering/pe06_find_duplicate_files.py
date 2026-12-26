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

# >>> HIDE
import hashlib
from collections import defaultdict

HINTS = [
    "Reading every file completely is the slow way. What do you know about a file without opening it at all?",
    "Two files with different sizes can never be equal: group paths by os.path.getsize / st_size first, and drop buckets of size 1.",
    "Inside a bucket, key each file by its sha256 hexdigest; feed the hash with `while chunk := f.read(chunk_size): h.update(chunk)`.",
    "Skip symlinks with os.path.islink (os.walk does not follow directory symlinks by default, but lists them in dirnames), wrap the size/open calls in try/except OSError, and sort at the end.",
]
# <<< HIDE


def _sha256_of(path: str, chunk_size: int) -> str:
    # >>> SOLUTION
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):  # never holds more than one chunk in memory
            h.update(chunk)
    return h.hexdigest()
    # <<< SOLUTION


def find_duplicates(root, chunk_size: int = 65536, min_size: int = 0) -> list[list[str]]:
    # >>> SOLUTION
    root = str(root)
    if not os.path.isdir(root):
        raise NotADirectoryError(root)

    # Pass 1: bucket by size. Only metadata is touched, no file is opened.
    by_size: dict[int, list[str]] = defaultdict(list)
    for dirpath, _dirnames, filenames in os.walk(root):  # followlinks=False: symlinked dirs are not entered
        for name in filenames:
            path = os.path.join(dirpath, name)
            if os.path.islink(path):  # symlinks to files show up in filenames: skip them
                continue
            try:
                size = os.path.getsize(path)
            except OSError:
                continue
            if size >= min_size and os.path.isfile(path):  # skips sockets, fifos, ...
                by_size[size].append(path)

    # Pass 2: inside each shared-size bucket, bucket by content hash.
    groups: list[list[str]] = []
    for paths in by_size.values():
        if len(paths) < 2:  # unique size => cannot have a duplicate, never open it
            continue
        by_hash: dict[str, list[str]] = defaultdict(list)
        for path in paths:
            try:
                by_hash[_sha256_of(path, chunk_size)].append(path)
            except OSError:
                continue  # unreadable file: skip it
        groups.extend(sorted(g) for g in by_hash.values() if len(g) >= 2)
    return sorted(groups)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: walking is O(N) stat calls. Only files whose size is shared are read, each once: O(total bytes in
#   those files). Typical trees (photos, datasets) have mostly distinct sizes, so most files are never read.
# Why sha256 and not a byte-by-byte compare of every pair: N files in a bucket need N hashes but N^2/2 pair
#   comparisons. Hash collisions: for SHA-256 an accidental collision is astronomically unlikely (~2^-128 work
#   by birthday bound), so treating equal digests as equal is standard. A paranoid variant confirms each group
#   with filecmp.cmp(shallow=False) before reporting it (cheap, only on true candidates). Do NOT use a
#   64-bit or CRC hash as the final answer; MD5/SHA-1 have known deliberate collisions (fine only as a pre-filter).
# Common bugs: reading whole files with f.read() (OOM on a 50 GB file); hashing files of unique size; following
#   symlinks (double counting, or infinite loops with directory cycles); forgetting that empty files are equal;
#   returning singleton groups; opening files in text mode (newline translation and decode errors).
# Follow-ups interviewers ask:
#   * Millions of huge files, hashing is the bottleneck?  Three stages: size -> hash of the first chunk (or first
#     and last 4 KB) -> full hash. Most different files diverge in the first chunk, so you avoid reading the rest.
#   * Use all cores?  Hashing is I/O plus hashlib (which releases the GIL on big buffers), so a
#     ThreadPoolExecutor over the files of a bucket helps; on spinning disks parallel reads can hurt.
#   * Files change while you scan?  You get a snapshot at best: re-stat (size, mtime) after hashing and re-hash if it moved.
#   * Hard links (same inode)?  Same content, but deleting one frees no space: key on (st_dev, st_ino) to report or skip them.
#   * Tree does not fit in memory?  Sort/spill (path, size) records to disk (external sort), or hash into an sqlite table.
# Related: alg01 (hash map bucketing), pe05 (concurrency for the parallel variant).
# <<< HIDE
