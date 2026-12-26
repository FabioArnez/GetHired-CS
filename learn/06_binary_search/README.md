+++
title = "Binary search: halve what is left"
summary = "One loop that finds where a yes-or-no test switches, then the same loop on data that is not plainly sorted and on answers that are in no list at all."
+++

Binary search is not about lists. It is about a yes-or-no test whose answers switch exactly once, from "no" to
"yes": every look at the middle throws away half of what is left, until only the place of the switch remains.
These three lessons give you one loop that you can trust, then use it where the data is not plainly sorted, and
then where there is no list at all and the candidates are the possible answers themselves.

You need the sorting and binary search lesson of the Python structures module, which introduced halving a sorted
list and `bisect`, and the idea of counting steps from the cost module.
