"""lgraph05 · Hops Between Two People  (easy · 8 min)

Lesson: Breadth-first search: the fewest steps (learn/12_graphs)
Kind: complete the missing lines. The loop is given.

Problem
-------
`friends` is a dict from every person to the list of that person's friends. Friendship is mutual: if Bo is in
Ann's list, Ann is in Bo's. A message is passed on from friend to friend. Return the smallest number of hops
that takes it from `a` to `b`, or -1 if no chain of friends joins the two.

A person is 0 hops away from themselves. Every person is a key of `friends`, possibly with an empty list.

Examples
--------
    friends = {"ann": ["bo", "cy"], "bo": ["ann", "di"], "cy": ["ann"], "di": ["bo"], "ed": []}

    hops(friends, "ann", "di")    ->  2      (ann, bo, di)
    hops(friends, "cy", "di")     ->  3      (cy, ann, bo, di)
    hops(friends, "ann", "ann")   ->  0
    hops(friends, "ann", "ed")    ->  -1     (ed has no friends)

Aim for
-------
O(V + E) time for V people and E friendships, O(V) extra space.
"""

from __future__ import annotations

from collections import deque


def hops(friends: dict[str, list[str]], a: str, b: str) -> int:
    dist = {a: 0}  # 1. the start has distance 0 and waits in the queue
    queue = deque([a])
    while queue:
        person = queue.popleft()  # 2. take a person from the front
        # 3. stop at the goal: if this person is b, return the distance.
        # TODO: your code here
        raise NotImplementedError
        for friend in friends[person]:
            # 4. a friend without a distance gets the person's distance plus 1 and joins the back of the queue.
            # TODO: your code here
            raise NotImplementedError
    # 5. the queue ran empty and b never came out of it.
    # TODO: your code here
    raise NotImplementedError
