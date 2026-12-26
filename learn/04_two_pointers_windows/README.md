+++
title = "Two pointers and sliding windows"
summary = "Walk a list with two positions instead of two nested loops."
+++

Many slow solutions use two nested loops to look at every pair of positions in a list, or at every stretch of
neighbouring items. This module replaces the nested loops with two positions that move through the data once.
First the two positions start at the two ends of sorted data and close in on each other. Then they mark the two
edges of a window, a stretch of neighbouring items, that slides along a list.

You need the lessons on cost, on lists and on sorting.
