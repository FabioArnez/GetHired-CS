+++
title = "Graphs: networks of nodes and edges"
summary = "Walk a network or a grid, find the fewest steps, order tasks by their dependencies, and find the cheapest route."
+++

Friends, roads, the cells of a map, tasks that depend on each other: whenever a problem is about things and the
links between them, it is a graph problem. This module starts with the one walk that everything else builds on,
a stack or a queue of nodes to visit and a set of the nodes already seen. It uses that walk on networks and on
grids, turns it into a search for the fewest steps, and then orders the nodes of a graph whose edges have a
direction. Two deeper lessons add edges with a cost (Dijkstra's algorithm) and a lab in which you build
union-find, the structure that tracks which nodes are connected while new links keep arriving.

You need dicts and sets, stacks and queues from the module on Python's structures, and the walks of a tree with
a stack and with a queue from the module on trees: a graph walk is a tree walk that must also cope with cycles.
The lesson on cheapest routes uses a heap as well.
