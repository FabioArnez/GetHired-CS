"""lpy04 · Which Version Is Newer?  (easy · 15 min)

Lesson: Strings and tuples: values that cannot change (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
A version is a string of whole numbers separated by dots, such as "2.10.1". The numbers have no sign and may
be written with leading zeros: "1.05" means the numbers 1 and 5.

Two versions are compared number by number, from the left. The first place where the numbers differ decides
which version is newer. A number that is missing counts as 0, so "1.2" and "1.2.0" are the same version.

Return -1 if version `a` is older than version `b`, 1 if `a` is newer, and 0 if they are the same version.

Examples
--------
    compare_versions("1.2", "1.10")      ->  -1     (2 is less than 10, although "2" > "10" as text)
    compare_versions("2.0", "1.9.9")     ->  1      (the first numbers already differ)
    compare_versions("1.2", "1.2.0")     ->  0      (the missing third number counts as 0)
    compare_versions("1.05", "1.5")      ->  0      (05 and 5 are the same number)
    compare_versions("3", "3.0.1")       ->  -1
    compare_versions("7", "7")           ->  0

Constraints
-----------
A version has at least one number and at most 3 * 10^5 numbers. Every number has at most 9 digits.

Aim for
-------
O(n + m) time for versions of n and m characters. Decide first what you compare: pieces of text, or numbers.

Similar: LeetCode 165
"""

from __future__ import annotations


def compare_versions(a: str, b: str) -> int:
    # TODO: your code here
    raise NotImplementedError
