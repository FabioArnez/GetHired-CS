+++
title = "Dynamic programming: solve every small problem once"
summary = "From a recursion that repeats its calls to a table: over positions, over amounts, over every earlier position, over grids and two strings."
+++

Some problems are built from smaller problems of the same kind, and the same few small problems are needed
again and again. A plain recursion then does the same work millions of times. Dynamic programming does it
once: every small problem gets a cell in a table, and a loop fills the table from the small problems to the
large one. These lessons teach the five questions that turn such a problem into a table, and then the tables
that interviews ask for: a list in which a cell needs the few cells before it, a table over amounts in which
every item is taken or left, a list in which a cell looks back at every earlier position, and tables with
rows and columns for grids and for two strings. The last lesson, on harder tables, is extra depth.

You need the lesson on recursion that branches: the tree of calls, calls that repeat, and a dict that
remembers their answers. Lists, loops and counting steps are all the rest.
