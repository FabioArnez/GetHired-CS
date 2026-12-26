+++
title = "Recursion: a function that calls itself"
summary = "One recursive call and the call stack, then calls that branch: the tree of calls and what it costs."
+++

Some problems contain a smaller copy of themselves: a list inside a list, a range that splits into two halves, a
choice followed by the same choice on what is left. A function that calls itself solves them in a few lines,
and these two lessons teach you to read such a function, to write one, and to say what it costs in time and in
memory.

You need the lesson on calls and frames from the first module, and for the second lesson the idea of counting
steps. Trees and several later modules build on what you learn here: the base case, trusting the call on the
smaller input, one frame for every call, and the tree of calls.
