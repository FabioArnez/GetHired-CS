+++
title = "Linked lists: values held together by links"
summary = "A list made of separate objects that point to each other: walk it, rewire it, and find places in it with two pointers."
+++

A Python list keeps its values side by side in one row. A linked list keeps each value in an object of its own
that knows only which object comes next, which makes adding at the front or cutting a piece out cheap, and
reading position i expensive. These lessons teach how to walk such a list, how to change its links without
losing part of it, and how two pointers find the middle or a place counted from the end; a lab then builds a
linked structure from nothing.

You need the lesson on names and objects, because a link is a name for an object, and the lesson on lists,
because every cost here is compared with the cost in a Python list.
