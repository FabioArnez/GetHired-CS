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

# >>> HIDE
HINTS = [
    "Any integer may be a mark, so no integer is free to serve as a separator. What can you write that tells the "
    "reader beforehand how many marks to take?",
    "One count per student is not enough: with the total alone, ([7], [9]) and ([7, 9], []) look the same. Each "
    "of the two lists needs its own count.",
    "Packing, for each student: length of the homework list, its marks, length of the test list, its marks.",
    "Reading: keep a position `i` that stands on a count. Take the first list, move `i` behind it, take the second "
    "list, move `i` again, then append the tuple of both.",
]
# <<< HIDE


def pack_marks(students: list[tuple[list[int], list[int]]]) -> list[int]:
    # >>> SOLUTION
    flat: list[int] = []
    for homework, tests in students:
        for marks in (homework, tests):  # two lists per student, so two counts
            flat.append(len(marks))
            flat.extend(marks)  # copied as they are: the reader never inspects them
    return flat
    # <<< SOLUTION


def unpack_marks(flat: list[int]) -> list[tuple[list[int], list[int]]]:
    # >>> SOLUTION
    students: list[tuple[list[int], list[int]]] = []
    i = 0  # at the start of every round: the count of a homework list
    while i < len(flat):
        middle = i + 1 + flat[i]  # where the count of the test list stands
        homework = flat[i + 1 : middle]
        end = middle + 1 + flat[middle]  # where the next student begins
        tests = flat[middle + 1 : end]
        students.append((homework, tests))
        i = end
    return students
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time and space in both directions. `i` only moves forwards. Cutting the front off with
#   `flat = flat[end:]` copies the rest for every student: O(n^2).
# The twist: a record has two parts of variable length, so it needs two counts. The border between the two lists is
#   information, and it must be written somewhere. Writing both counts first, then all the marks of the student,
#   works just as well.
# How to check a format without running it: try to find two different classes with the same packed list. Without
#   the second count, ([7], [9]) and ([7, 9], []) are such a pair.
# No students at all is the empty list. One student without marks is [0, 0]. They differ without a special case.
# Reuse: `unpack` of the lesson returns homework, tests, homework, tests, ... as a list of groups. Pairing the
#   groups up, `zip(groups[::2], groups[1::2])`, gives the class.
# Follow-ups: three lists per student (three counts); a number of lists that differs per student (write that number
#   first, as one more count); a damaged line (check every count against what is left before you use it).
# <<< HIDE
