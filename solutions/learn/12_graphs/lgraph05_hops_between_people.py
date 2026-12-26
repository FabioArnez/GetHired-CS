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

# >>> HIDE
HINTS = [
    "Step 3: the person who was taken from the queue has a final distance. If that person is `b`, the answer is "
    "`dist[person]`.",
    "Step 4: a friend who is not a key of `dist` is met for the first time. Such a friend is one hop further away "
    "than `person`, and has to wait in the queue for a turn.",
    "Step 4 in code: `if friend not in dist:`, then `dist[friend] = dist[person] + 1` and `queue.append(friend)`.",
    "Step 5: when the loop ends, everybody who can be reached from `a` has left the queue, and `b` was not among "
    "them. Return -1.",
]
# <<< HIDE


def hops(friends: dict[str, list[str]], a: str, b: str) -> int:
    dist = {a: 0}  # 1. the start has distance 0 and waits in the queue
    queue = deque([a])
    while queue:
        person = queue.popleft()  # 2. take a person from the front
        # 3. stop at the goal: if this person is b, return the distance.
        # >>> SOLUTION
        if person == b:
            return dist[person]
        # <<< SOLUTION
        for friend in friends[person]:
            # 4. a friend without a distance gets the person's distance plus 1 and joins the back of the queue.
            # >>> SOLUTION
            if friend not in dist:
                dist[friend] = dist[person] + 1
                queue.append(friend)
            # <<< SOLUTION
    # 5. the queue ran empty and b never came out of it.
    # >>> SOLUTION
    return -1
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(V + E) time, O(V) space. Every person joins the queue at most once, and every list is read once.
# The twist against the lesson's `distances`: one goal. The search stops when the goal LEAVES the queue, and it
#   has to say -1 when the queue runs empty first.
# Testing `friend == b` already when the friend JOINS the queue is also right (the distance is final from that
#   moment), but then `a == b` needs its own test before the loop. Testing at the front covers both.
# Marking a friend when it joins (`dist[friend] = ...` before `append`) keeps everyone out of the queue a second
#   time. Marking only when a person is taken out lets the same person wait in the queue many times.
# Follow-up an interviewer may ask: "and who is on the chain?" Keep `came_from[friend] = person` and walk it back
#   from b, as in the lesson.
# <<< HIDE
