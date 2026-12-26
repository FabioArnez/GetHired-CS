"""lpy14 · Pack the Marks of a Class  (easy · 12 min)

Lesson: Packing lists into one line, and getting them back (learn/02_python_structures)
Kind: write it yourself.

Problem
-------
For every student a teacher keeps a tuple of two lists: the marks for homework and the marks for tests. Either
list may be empty. A class is a list of such tuples.

Write two functions:

  * `pack_marks(students)` returns ONE flat list of integers that stands for the whole class;
  * `unpack_marks(flat)` takes such a flat list and returns the class it stands for.

You choose the format. The condition is the round trip: `unpack_marks(pack_marks(students)) == students` for every
class. Marks are integers, and any integer may occur: 0, negative ones and large ones too.

Rules:

  * Every element of the packed list is an `int`: no lists, tuples, strings or None in it.
  * The packed list carries all the information. The functions do not remember anything between calls.
  * `pack_marks` does not change its input.

Examples
--------
    students = [([7, 9], [8]), ([], [6, 6]), ([], [])]
    unpack_marks(pack_marks(students))  ->  [([7, 9], [8]), ([], [6, 6]), ([], [])]

    unpack_marks(pack_marks([]))        ->  []             (no students)
    unpack_marks(pack_marks([([], [])]))  ->  [([], [])]   (one student without marks)

    pack_marks([([7], [9])]) and pack_marks([([7, 9], [])]) must be different lists.

Constraints
-----------
At most 10^5 students and 10^6 marks in all.

Aim for
-------
O(n) time in both directions, for n numbers in the packed list.
"""

from __future__ import annotations


def pack_marks(students: list[tuple[list[int], list[int]]]) -> list[int]:
    # TODO: your code here
    raise NotImplementedError


def unpack_marks(flat: list[int]) -> list[tuple[list[int], list[int]]]:
    # TODO: your code here
    raise NotImplementedError
