+++
title = "Sorting and intervals"
summary = "How merge sort and quicksort work inside, and three moves for intervals: sort by start and sweep, count start and end events, walk two sorted lists."
+++

So far `sorted` was a closed box that costs O(n log n). The first lesson of this module opens the box: it shows
how merge sort and quicksort put a list in order, and it can wait if you are short of time. The other two
lessons are about intervals, pairs of a start and an end such as bookings, shifts and meetings. Nearly every
interval question in an interview is answered by one of three moves: sort by start and sweep once while
carrying the furthest end so far, turn the intervals into start and end events and keep a running count, or
walk two sorted lists with two pointers.

You need the lesson on sorting and binary search ("sort first, then one pass") and, for the last lesson, the
first lesson on two pointers. The lesson on how sorting works also uses recursion.
