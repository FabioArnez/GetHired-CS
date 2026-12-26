"""lmat02 · One Step of the Fire  (easy · 15 min)

Lesson: Matrices: rows, columns, mirrors and layers (learn/15_greedy_matrices_bits)
Kind: write it yourself.

Problem
-------
`forest` is a grid: a list of rows, each a list of one-character strings. A cell holds

    "T"   a tree
    "F"   a tree that is on fire
    "."   bare ground

In one step the fire spreads: every tree that has a burning cell directly above it, below it, to its left or
to its right catches fire. Cells that burn keep burning, bare ground stays bare, and diagonal neighbours do
not count. Only the cells that burn at the START of the step spread the fire: a tree that catches fire in
this step does not set its own neighbours alight until the next step.

Return the forest after one step as a NEW grid, a new list of new rows. The grid that was passed in must be
exactly as it was before the call.

Examples
--------
    fire_step([["F", "T", "T", "T"]])   ->  [["F", "F", "T", "T"]]      one cell further, not the whole row

    fire_step([["T", "T", "T"],             [["T", "F", "T"],
               ["T", "F", "T"],     ->       ["F", "F", "F"],
               [".", "T", "T"]])             [".", "F", "T"]]

    fire_step([["F", ".", "T"]])        ->  [["F", ".", "T"]]           bare ground stops the fire
    fire_step([])                       ->  []

Constraints
-----------
0 <= rows <= 200. All rows have the same length, between 1 and 200.

Aim for
-------
O(rows * cols) time. Decide where the old values live while you write the new ones, and check every
neighbour against the edges of the grid before you index.
"""

from __future__ import annotations


def fire_step(forest: list[list[str]]) -> list[list[str]]:
    # TODO: your code here
    raise NotImplementedError
