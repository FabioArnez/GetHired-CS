+++
title = "Backtracking: try, check, undo"
summary = "List every arrangement or selection with one path that grows and shrinks, cut hopeless branches early, and search a grid for a path."
+++

Some problems do not ask for one number. They ask for every code, every team, every way to set the pieces on a
board, or for one path among very many. Backtracking is the search that answers them: go down the tree of
choices with one path, record it when it is complete, take the last choice back and try the next one. The first
lesson turns that into a template of three steps. The second adds the check that cuts a branch before the
search goes down it, state that must be undone together with the path, and the search for a path on a grid.

You need the lesson on branching recursion (the tree of calls, one level for each decision), and for the second
lesson the lesson on grids as graphs (a cell, its four neighbours and the bounds check).
