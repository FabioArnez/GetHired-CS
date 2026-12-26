+++
id = "link3"
title = "Two pointers on a list: fast and slow, and a fixed gap"
minutes = 40
tier = "core"
requires = ["link2"]
leads_to = ["alg34", "alg33", "alg85"]
summary = "Find the middle of a linked list, or a place counted from its end, in one pass and with O(1) memory."
+++

**After this lesson you can** find the middle of a linked list, or a position counted from its end, in one pass
and with O(1) extra memory.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Two names walk the same list. Trace the loop round by round and work out what the program prints.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = None
for x in [50, 40, 30, 20, 10]:
    head = ListNode(x, head)        # the list is 10 -> 20 -> 30 -> 40 -> 50

slow = head
fast = head
while fast and fast.next:
    slow = slow.next
    fast = fast.next.next
print(slow.val)
```

In every round `slow` moves one link and `fast` two. Round 1: `slow` is on 20 and `fast` on 30. Round 2: `slow`
is on 30 and `fast` on 50. The node 50 has no node after it, so the loop ends, and `slow` is on the middle node
of the five. The program never counted the nodes.
:::

## The problem: no index and no length

The middle of a Python list is `nums[len(nums) // 2]`: the length is stored and the slot is computed, two O(1)
steps. A linked list has neither. All you hold is `head`, and the only way to learn the length is to walk to
the end.

The plain solution does that. It walks the list twice:

```python
def middle_two_passes(head):        # head must be a node
    n = 0
    cur = head
    while cur:                      # pass 1: count the nodes
        n += 1
        cur = cur.next
    cur = head
    for _ in range(n // 2):         # pass 2: walk to position n // 2
        cur = cur.next
    return cur.val
```

This is a good solution: O(n) time, because the two walks are added and not multiplied, and O(1) extra memory.
(Copying the values into a Python list and indexing it would also work, at the price of O(n) extra memory.) The
technique of this lesson does the job in one walk. It is not cheaper in any way that the O-notation shows. It is
worth learning for three reasons: interviewers ask for "one pass" and expect it, it is shorter once you know it,
and it still works where counting cannot, as the end of the lesson shows.

## Fast and slow: one walks, one runs

Two names walk the same list at different speeds. `slow` moves one link per round and `fast` two. Both start at
the head, so after r rounds `slow` is at position r and `fast` at position 2r: **`fast` is always twice as far
from the head as `slow`.** When `fast` has reached the end, `slow` has covered half the distance, which is the
middle.

1. **Start both at the head.**
2. **Check that `fast` can jump.** The body runs `fast.next.next`, two dots in a row, and every dot needs a
   node on its left: `while fast and fast.next:`.
3. **Move `slow` one link and `fast` two.**
4. **When `fast` has run out of list, read `slow`.**

```python
def middle_value(head):             # head must be a node
    slow = head                     # 1. start both at the head
    fast = head
    while fast and fast.next:       # 2. check that fast can jump
        slow = slow.next            # 3. slow one link ...
        fast = fast.next.next       #    ... fast two
    return slow.val                 # 4. fast has run out: slow is in the middle
```

The lessons on two pointers (two1) used the same word for something else: there a pointer was an index into a
Python list, and the two started at opposite ends and closed in. A singly linked list can only be walked
forwards from the head, so here both pointers start at the head. What keeps them apart is speed, or, later in
this lesson, a head start.

Here is the loop on the list 10 → 20 → 30 → 40 → 50, which has five nodes, and on the same list with a sixth
node, 60, at the end. Positions count from 0.

| | five nodes: `slow` | five nodes: `fast` | six nodes: `slow` | six nodes: `fast` |
|---|---|---|---|---|
| start | 10 (position 0) | 10 (0) | 10 (0) | 10 (0) |
| round 1 | 20 (1) | 30 (2) | 20 (1) | 30 (2) |
| round 2 | 30 (2) | 50 (4), the last node | 30 (2) | 50 (4) |
| round 3 | | | 40 (3) | `None` (6), past the end |

With five nodes the loop ends after round 2, because `fast.next` is `None`. With six it ends after round 3,
because `fast` itself is `None`. An odd number of nodes leaves `fast` on the last node, an even number leaves
it one step past the end. That is why the test needs both parts, and `fast` first.

Step through it on a list of six nodes. The view asks where `slow` will be after each of its moves.

::: trace
`slow` and `fast` start on the same node. Watch the distance between them grow by one node per round.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def middle_value(head):
    slow = head
    fast = head
    while fast and fast.next:
        slow = slow.next  #? slow.val
        fast = fast.next.next
    return slow.val

head = ListNode(3, ListNode(8, ListNode(5,
                ListNode(1, ListNode(9, ListNode(4))))))
print(middle_value(head))
```

Three rounds for six nodes. `fast` left the list after the third round, and `slow` stood on the node 1, at
position 3. A list of six has two nodes in the middle, at positions 2 and 3: this loop ends on the second.
:::

## Which middle, for an even length

A list with an even number of nodes has two middle nodes. The test of the loop decides on which of them `slow`
ends.

| test of the loop | `slow` ends at position | for 6 nodes | on an empty list |
|---|---|---|---|
| `while fast and fast.next:` | n // 2 | position 3, the second middle | no rounds, `slow` is `None` |
| `while fast.next and fast.next.next:` | (n − 1) // 2 | position 2, the first middle | `AttributeError` |

The second test asks for one node more: it lets `fast` jump only if it lands on a node. So it stops one round
earlier whenever the number of nodes is even, and it needs `head` to be a node. For an odd number of nodes the
two tests end in the same place, the one true middle.

Choose by what you will do next. To read the middle, either will do, as long as you say which one you return.
To cut the list into two halves you need the last node of the first half, which is the first middle.

::: quiz
A list holds 1 → 2 → 3 → 4 → 5 → 6, and nodes have the fields `val` and `next`. On which node is `slow` when
this loop ends?

```python
slow = head
fast = head
while fast and fast.next:
    slow = slow.next
    fast = fast.next.next
```

- [ ] The node 3 :: That is the first of the two middle nodes. Count the rounds: `fast` goes to 3, then to 5, and the node 5 still has a node after it, so one more round is played.
- [x] The node 4 :: Yes. Three rounds: `fast` goes to 3, to 5 and then past the end to `None`, while `slow` goes to 2, 3 and 4. With this test `slow` ends at position n // 2, the second of the two middle nodes.
- [ ] The node 6 :: `slow` moves one link per round and there are three rounds. The pointer that reaches the end is `fast`.
- [ ] None of them: the loop raises `AttributeError` when `fast` passes the end :: `fast` does become `None` after the third round. But the test reads `fast` first, and `and` stops there, so `fast.next` is never read on `None`.
:::

::: predict
The test of this loop asks for one node more than usual. What does the program print?

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(1, ListNode(2, ListNode(3, ListNode(4))))
slow = head
fast = head
while fast.next and fast.next.next:
    slow = slow.next
    fast = fast.next.next
print(slow.val, fast.val)
```

Round 1 is played, because the node 1 has two nodes after it: `slow` goes to 2 and `fast` to 3. Now `fast.next`
is the node 4, but `fast.next.next` is `None`, so the loop ends. `slow` is on the first of the two middle
nodes, and `fast` is still on a node. With the usual test, `while fast and fast.next:`, one more round would
be played and `slow` would end on 3.
:::

Now play the rounds yourself.

::: hand show=head,slow
`slow` and `fast` both start on the first node. In every round `slow` moves one link and `fast` moves two. A
round is played only while `fast` is on a node that has a node after it. The drawing shows `slow` only: keep
track of `fast` yourself. For each round that is played, click the node on which `slow` lands. Press Done when
no further round is played.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(4, ListNode(9, ListNode(2, ListNode(7, ListNode(5, ListNode(1, ListNode(8)))))))
slow = head
fast = head
while fast and fast.next:
    slow = slow.next  #! pick slow.next
    fast = fast.next.next
```

Three rounds. `fast` went to 2, to 5 and to 8, the last node, which has no node after it. `slow` stands on 7,
with three nodes on either side of it.
:::

## What it costs

`fast` reaches the end after about n / 2 rounds, and each round does a fixed amount of work: **O(n) time**.
Two names, whatever the length: **O(1) extra space**. The list is read once and is not changed.

Run both solutions. Then change `200_000` to `400_000` and run again: both times double. The one-pass version
is usually ahead by a constant factor, because it gets through the list in fewer rounds of a loop, but neither
grows faster than the other.

```python run
import time

class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def middle_two_passes(head):
    n = 0
    cur = head
    while cur:
        n += 1
        cur = cur.next
    cur = head
    for _ in range(n // 2):
        cur = cur.next
    return cur.val

def middle_one_pass(head):
    slow = head
    fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    return slow.val

head = None
for x in reversed(range(200_000)):
    head = ListNode(x, head)
for f in (middle_two_passes, middle_one_pass):
    start = time.perf_counter()
    answer = f(head)
    print(f"{f.__name__}: {answer} in {(time.perf_counter() - start) * 1000:.1f} ms")
```

::: quiz
To find the middle of a singly linked list of n nodes, one solution counts the nodes and then walks to position
n // 2. Another walks a slow and a fast pointer and never counts. Which statement about the two is true?

- [ ] Counting first is O(n²), because it walks the list twice :: Two walks one after the other are added: n steps and then n / 2 steps. A cost is multiplied only when one walk runs inside each round of the other.
- [ ] Counting first needs O(n) extra memory, the two pointers O(1) :: Counting keeps one number and one name. Nothing is stored for each node.
- [x] Both are O(n) time and O(1) extra memory :: Right. The two-pointer walk makes one pass where counting makes two, and that is the whole difference. In an interview, say the counting version as the plain solution and then offer the one-pass version.
- [ ] Counting first returns the wrong node when the length is even :: Position n // 2 is the second of the two middle nodes, the same node on which `slow` ends under the test `while fast and fast.next:`.
:::

## A fixed gap: counting from the end

A second question that a Python list answers with index arithmetic: what is the k-th value from the end?
`nums[-k]` is O(1). In a linked list, counting from the end seems to need the length.

It does not. Walk two pointers at the same speed, the second one k nodes behind the first. The distance between
them never changes. So when the front one leaves the list, the back one is k nodes from the end.

1. **Open the gap.** Move `front` k links ahead of the head.
2. **Move both together** until `front` has left the list.
3. **Read `back`.** It is k nodes from the end.

```python
def kth_from_end(head, k):          # 1 <= k <= number of nodes
    front = head
    for _ in range(k):              # 1. open the gap: front is k nodes ahead
        front = front.next
    back = head
    while front:                    # 2. move both together until front has left the list
        front = front.next
        back = back.next
    return back.val                 # 3. back is k nodes from the end
```

On 4 → 8 → 1 → 6 → 3 with `k = 2`:

| | `front` | `back` |
|---|---|---|
| after opening the gap | 1 (position 2) | 4 (position 0) |
| round 1 | 6 (3) | 8 (1) |
| round 2 | 3 (4) | 1 (2) |
| round 3 | `None` (5, past the end) | 6 (3) |

`back` is on 6, the second value from the end. The reasoning in one line: `front` is at position n when it
leaves a list of n nodes, `back` is k behind it, at position n − k, and that is the k-th node from the end.

If `k` is larger than the number of nodes, `front` runs off the list while the gap is still being opened, and
`front.next` raises `AttributeError`. Say what you assume about `k`, or check for it.

::: trace hide=_
`k` is 2. First `front` goes ahead alone. Then both move, and the view asks where `back` is after each of its
moves.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def kth_from_end(head, k):
    front = head
    for _ in range(k):
        front = front.next
    back = head
    while front:
        front = front.next
        back = back.next  #? back.val
    return back.val

head = ListNode(7, ListNode(2, ListNode(9,
                ListNode(4, ListNode(6)))))
print(kth_from_end(head, 2))
```

From the moment both moved, there were always two links between `back` and `front`. When `front` left the
list, `back` stood on the node 4, the second from the end. One walk, and no count of the nodes.
:::

To change the list at that place you need the node before it, as in the last lesson. You get it by ending the
walk one round earlier: with the test `while front.next:` the loop stops when `front` is on the last node, not
past it, and `back` is one node further from the end.

::: predict
`front` gets a head start of two links. Then both move until `front` is on the last node. What does the
program print?

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = None
for x in [6, 5, 4, 3, 2, 1]:
    head = ListNode(x, head)        # the list is 1 -> 2 -> 3 -> 4 -> 5 -> 6

front = head
for _ in range(2):
    front = front.next
back = head
while front.next:
    front = front.next
    back = back.next
print(back.val, front.val)
```

After the head start `front` is on 3 and `back` on 1. The loop moves both three times, until `front` is on 6,
the last node: `back` is on 4. The gap is still two links, but `front` stopped on the last node, not after it,
so `back` is the third node from the end: the node before the last two. With `while front:` one more round
would run and `back` would end on 5.
:::

## One node early: delete the middle node

Deleting needs the node before the one that goes. To delete the middle node (for an even length, the second of
the two), let `slow` start one node early: on a dummy in front of the list, as in the last lesson. Then it also
ends one node early.

```python
def delete_middle(head):            # head must be a node
    dummy = ListNode(0, head)       # a dummy in front, in case the first node is the one to go
    slow = dummy                    # slow starts one node early ...
    fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    slow.next = slow.next.next      # ... so it ends on the node before the middle: skip the middle
    return dummy.next
```

On 1 → 2 → 3 → 4 → 5, `fast` goes to 3 and to 5 while `slow` goes from the dummy to 1 and to 2. The node behind
2 is the middle, 3, and it is skipped. A list of one node shows what the dummy is for: no round is played,
`slow` is still on the dummy, the only node is skipped, and the function returns `dummy.next`, which is `None`.

::: quiz
Nodes have the fields `val` and `next`, and the `next` of the last node is `None`. This function is meant to
delete the middle node of a list (the node at position n // 2, counting from 0). Both of its pointers start on
the first node. What does it do to the list 1 → 2 → 3 → 4 → 5?

```python
def delete_middle(head):
    slow = head
    fast = head
    while fast and fast.next:
        slow = slow.next
        fast = fast.next.next
    slow.next = slow.next.next
    return head
```

- [ ] It deletes the node 3, as intended :: `slow` ends ON the node 3 here. Look at which node the line `slow.next = slow.next.next` removes: the one `slow` stands on, or the one behind it?
- [x] It deletes the node 4 :: Yes. The loop leaves `slow` on the middle node itself, and the last line skips the node behind `slow`. To delete a node you must stand one node before it. A working version starts `slow` one node early, on a dummy node in front of the list.
- [ ] It deletes the node 2 :: The link that changes is the `next` of the node `slow` stands on, so the node that leaves is behind `slow`, never in front of it.
- [ ] It deletes nothing, because `slow` is only a name :: `slow.next = ...` does not move the name. It changes a field of the node that `slow` is tied to, and that node is part of the list.
:::

## One more question for the same pair

The slow and fast pair can also decide whether a list has an end at all. If the `next` of some node leads back
to an earlier node, a walk goes round for ever and never meets `None`. Counting the nodes cannot notice this:
the count never finishes. Two pointers at different speeds can, with O(1) memory. How they do it is the gym
exercise alg33, and this lesson leaves it to you.

::: note Coming from C, C++ or Java
Nothing here is specific to Python: the loops are the ones you would write with `Node*`. Two habits change. A
null check before every `->` becomes a test such as `while fast and fast.next:`, which reads from left to right
and stops at the first `None`. And a mistake does not corrupt memory: following a link from `None` raises
`AttributeError` at once, with the line number.
:::

## Your turn

::: arrange
Build a program that prints the value one third of the way into a list: `slow` moves one link per round and
`fast` three, so the test has to check three nodes.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(1, ListNode(2, ListNode(3, ListNode(4, ListNode(5, ListNode(6))))))
slow = head
fast = head
while fast and fast.next and fast.next.next:
    slow = slow.next
    fast = fast.next.next.next
print(slow.val)
```
:::

::: exercise llink05 complete
The gap is opened for you, and the loop has a test that stops one round early. Fill in the moves, and the three
links that cut the list and join it again.
:::

::: exercise llink06 write
Now on your own, with a slow and a fast pointer. Decide first which of the two middle nodes you need when the
length is even.
:::

::: explain
A slow pointer moves one link per round and a fast pointer two, both starting at the head. Why is the slow one
in the middle when the fast one reaches the end? And why does the loop test `fast and fast.next`, not `fast`
alone?
---
After r rounds the slow pointer is at position r and the fast one at position 2r, so the slow one has always
covered half the distance of the fast one. When the fast one is at the end, half of that is the middle. The body
runs `fast.next.next`, which needs `fast` and `fast.next` to be nodes. With an odd number of nodes the fast
pointer ends on the last node, where `fast.next` is `None`. With an even number it ends on `None` itself. The
test has to catch both.
:::

## How to recognise it

Reach for two pointers on a linked list when a problem asks for a place that you would compute from the length:
"the middle", "the second half", "the k-th from the end", "the last k nodes". The words "one pass" and "O(1)
extra space" confirm it. Different speeds find a fraction of the length. A fixed gap finds a distance from the
end. When the list has to change at that place, start the back pointer on a dummy, or stop one round early, so
that it ends on the node before.

You do not need it for a Python list, where `len` and an index give the same places in O(1). And when you may
walk the list twice, counting first is a correct answer with the same cost: say so, then show the one-pass
version.

Next, use it under the clock in the gym: alg34 removes a node counted from the end, with a fixed gap and the
dummy of the last lesson. alg33 asks the slow and fast pair whether a list ever ends. alg85 starts by finding
the middle of a list and goes on from there.
