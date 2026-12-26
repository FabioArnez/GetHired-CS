+++
id = "lab3"
title = "Lab: build a linked deque"
minutes = 55
kind = "lab"
tier = "core"
requires = ["link2", "lab1"]
leads_to = ["alg35"]
summary = "Build a double-ended queue from doubly linked nodes between two sentinels, with O(1) removal of any node you hold."
+++

**After this lab you can** build a doubly linked list with two sentinel nodes, add and remove at both ends in
O(1), and take out a node from the middle in O(1) when you hold that node.

## What you will build, and why

The lists of this module had one link per node, pointing forwards. That makes the front cheap and the back
awkward: to remove the last node you need the node before it, and the only way there is a walk from the head.

In this lab every node gets a second link, `prev`, that points to the node before it. Such a list is **doubly
linked**. You use it to build a **deque** (say "deck"), a queue with two open ends: your class `LinkedDeque`
adds and removes at the front and at the back, all in O(1). Then you add the two operations that a linked list
does better than any array: taking a node out of the middle, and moving it to the front, in O(1) each.

This is how the finished class is used:

```text
d = LinkedDeque()
d.push_back(4)
d.push_back(8)
d.push_front(1)                 the deque holds 1, 4, 8
d.to_list()            ->  [1, 4, 8]
d.pop_back()           ->  8
d.pop_front()          ->  1
len(d)                 ->  1

d = LinkedDeque()
a = d.push_back("a")            a push returns the node that now holds the value
b = d.push_back("b")
c = d.push_back("c")
d.remove(b)            ->  "b"  no search: the node itself says where it is
d.to_list()            ->  ["a", "c"]
d.move_to_front(c)
d.to_list()            ->  ["c", "a"]
```

`LinkedDeque` is a class with fields and methods, like the dynamic array of the first lab (its section "A class
in five minutes" has the reminders). As in every lab, the lesson shows no finished code: you get the design,
the rules that must hold, and tests for each of the five steps.

## The design: a chain between two sentinels

The file gives you the class `Node`. `Node(4)` makes a node with three fields: `val`, which is 4, and `prev`
and `next`, which are both `None` until you set them. In the earlier lessons `prev` was often the name of a
variable that walked one node behind. Here it is a field that every node has.

The lesson on rewiring put a dummy node, also called a **sentinel**, in front of a list, so that the first node
was no longer a special case. Your deque has two sentinels. `head` stands before the first value and `tail`
after the last. They hold no value, and they are never removed. An empty deque is the two sentinels, linked to
each other:

```text
an empty LinkedDeque                                         count = 0

  head                   tail
+------+     next     +------+
|      | -----------> |      |
|      | <----------- |      |
+------+     prev     +------+
```

Every value sits in a node of its own, somewhere between the two:

```text
a LinkedDeque that holds 4, 8, 1                             count = 3

  head                                                     tail
+------+      +------+      +------+      +------+      +------+
|      | ---> |  4   | ---> |  8   | ---> |  1   | ---> |      |      next: to the right
|      | <--- |      | <--- |      | <--- |      | <--- |      |      prev: to the left
+------+      +------+      +------+      +------+      +------+
               first                        last
```

The first value is in the node after `head`, and the last value in the node before `tail`. The `prev` of
`head` and the `next` of `tail` stay `None`, and nothing ever follows them. The deque also keeps a count of
its values in a field, so that `len(d)` does not have to walk.

### Four rules that every method keeps

These are the invariants: true before every call, and true again after it.

1. **The ends are where the sentinels say.** The `next` of `head` is the first node with a value, and the
   `prev` of `tail` is the last one. In an empty deque they are each other.
2. **Every arrow has its return arrow.** If the `next` of a node A is the node B, then the `prev` of B is A.
3. **Every node with a value has a node on both sides.** Its `prev` and its `next` are never `None`: at the
   ends they are the sentinels.
4. **The count is the number of nodes with a value.**

Rule 3 is what the sentinels are for. Without them, the first node would have nothing before it, the last
node nothing after it, and an empty deque would have neither, so every method would start with `if` tests for
those cases. With them, a method does the same few link changes whatever the deque holds. One question is left
for the two pops, and for them only: is there a value to remove at all?

Rule 2 is the one that breaks in practice. A method that sets one arrow and forgets its return arrow leaves a
deque that reads correctly from front to back and wrongly from back to front. The tests walk the chain in both
directions after every operation for that reason.

## Two operations do everything

Every method of the class, apart from the walk in `to_list`, is one of two small operations.

**Link a node in between two neighbours.** Four links have to be set:

```text
link the new node X in between the neighbours A and B

before:      A ---> B                     X is new: its prev and next are None
             A <--- B

after:       A ---> X ---> B
             A <--- X <--- B

the four links:     1. the prev of X is now A
                    2. the next of X is now B
                    3. the next of A is now X        (it was B)
                    4. the prev of B is now X        (it was A)
```

The order matters, for the reason you met in the lesson on rewiring: save what you are about to cut off. Links
1 and 2 belong to the new node, which is not part of the chain yet, so they can do no harm. Links 3 and 4 change
the chain. Before you change either of them, have a name of its own for each neighbour. If your only way to B
is "the `next` of A", that way leads to X once link 3 is set, and link 4 then makes X its own `prev`.

**Unlink a node.** Two links have to be set, and the node itself leads to both neighbours:

```text
unlink the node X                         A is the prev of X, and B is the next of X

before:      A ---> X ---> B
             A <--- X <--- B

after:       A ----------> B              X is out of the chain
             A <---------- B

the two links:      1. the next of A is now B        (it was X)
                    2. the prev of B is now A        (it was X)
```

Nothing in this operation asks where X is in the chain, or walks anywhere. That is the whole point of the
second link. It is tidy to set the two links of X itself to `None` afterwards, so that a removed node cannot
lead anyone back into the chain.

The methods are these two operations at different places:

- `push_back(x)` links a new node in between the last node and `tail`. In an empty deque "the last node" is
  `head`, and the same lines work.
- `push_front(x)` links a new node in between `head` and the first node.
- `pop_front()` and `pop_back()` unlink the first or the last node and return its value. In an empty deque that
  node would be a sentinel, which must never go: raise `IndexError` first.
- `remove(node)` unlinks the node it is given.
- `move_to_front(node)` unlinks the node and links the same node in again after `head`.

When two methods need the same lines, write those lines once, as a method of their own, and call it from both
(`self.some_name(...)`). A method that only the class itself uses is by convention given a name that starts
with one underscore.

## Why the last two steps matter

Steps 1 to 3 give you what `collections.deque` already does. Steps 4 and 5 give you what it cannot do. A
Python list or a `collections.deque` removes from the middle in O(n), because the values behind the gap have to
move or the structure has to be walked. Your deque removes any node in O(1), on one condition: the caller holds
the node, and does not have to search for it. That is why both pushes return the new node.

A program that keeps its things in order of use, and must pull any one of them out or to the front at once, is
built on this pair of operations. The gym exercise `alg35` (LRU Cache) is the classic case. How the nodes are
found there, and what is done with them, is that exercise's own work. This lab gives you the list underneath.

## Build it

::: exercise llab03 build
Open the file and read its docstring: it states every method, what it returns, what it costs and how the two
sentinels must be named. Then work through the five steps in order, and run the tests after each one. The
tests check every link in both directions, and they count how many links your methods follow: a method that
walks along the chain where it should not fails.
:::

## What it costs, and why it is built this way

::: quiz
A doubly linked deque keeps its nodes between two sentinel nodes: `head` in front of the first value and `tail`
behind the last. The sentinels hold no value and are never removed. What do they buy?

- [ ] They make `pop_back` O(1): without them the deque would have to walk to its last node :: The speed comes from the `prev` links and from having a name at the back end. A deque without sentinels that keeps names for its first and last node is as fast. It needs more `if` tests, though.
- [x] Every node that holds a value has a node on both sides, so linking in and unlinking need no special case for an empty deque or for the first and last value :: Right. Without sentinels, adding to an empty deque, removing the only value, and removing at either end would each need their own branch. With them, one sequence of link changes covers all of these.
- [ ] They save memory, because the first and the last value need no node of their own :: Every value still has its node. The sentinels are two extra nodes: they cost a little memory, and they pay it back in simpler code.
- [ ] They make `len` O(1), because the deque can measure the distance between them :: Measuring that distance would be a walk over all n nodes. `len` is O(1) because the deque keeps a count that every push and pop updates.
:::

The next question goes back to a list with one link per node, as in the earlier lessons of this module.

::: predict
A singly linked list has a name for its first node only. To remove the last node, a program has to reach the
node before it, because the `next` of that node must become `None`. This loop looks for it and counts its
steps. What does it print?

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(4, ListNode(8, ListNode(1, ListNode(6, ListNode(3)))))
steps = 0
cur = head
while cur.next.next:
    cur = cur.next
    steps += 1
print(cur.val, cur.next.val, steps)
```

The loop stops on the node 6, whose `next` is the last node 3, after 3 steps. For n nodes it takes n − 2 steps,
so removing the last node of a singly linked list is O(n). Keeping a name for the last node does not help: from
the last node there is no way back to the one before it. A `prev` link is that way back, and with it the node
before the last is reached in one step.
:::

::: quiz
A program keeps n items in order and often has to take one item out of the middle. In version A the items are
in a Python list and the program knows the index of the item. In version B they are in a doubly linked list
and the program holds the node of the item. What does one removal cost?

- [ ] O(1) in both versions: in each one the program knows where the item is :: Knowing the index finds the slot in one step. But a list must not have a gap. What happens to every value behind the removed one?
- [x] O(n) in version A and O(1) in version B :: Right. The list closes the gap by moving every later value one slot to the left, which is up to n moves. The linked list makes the two neighbours of the node point at each other: two link changes, however long the list is.
- [ ] O(1) in version A and O(n) in version B: a linked list has to be walked to reach a node :: A walk is needed to find a node by its position or its value. Here the program already holds the node, and the node's own `prev` and `next` lead to the only two nodes that have to change.
- [ ] O(n) in both versions: removing from the middle always means moving the rest :: In a row of slots the rest has to move. In a linked list no node moves: the order is in the links, and two links are all that changes.
:::

::: explain
In a singly linked list every node knows the node after it. In a doubly linked list every node also knows the
node before it, in a field `prev`. Explain why "remove this node, which I am holding" is O(1) only in the doubly
linked list, and what the second link costs.
---
To take a node out, the node before it has to be made to point past it. A node of a singly linked list cannot
say which node is before it, so the program must walk from the head until it finds it: O(n). With `prev`, the
node leads straight to both of its neighbours, and making them point at each other is two link changes: O(1).
The price is one more reference in every node, and twice as many links to keep right: every insertion sets
four links, not two, and each arrow needs its return arrow.
:::

::: note What Python's `collections.deque` does differently
It is doubly linked too, but its links join blocks of 64 slots, not single values. That saves memory and makes
the two ends fast. It never hands out its nodes, so it cannot remove from the middle in O(1): `del d[i]` and
`d.remove(x)` are O(n). For a queue or a stack, use `collections.deque` or a list. Build the nodes yourself, as
in this lab, when you need to take things out of the middle in O(1).
:::

## What you have now

You have built a list that is cheap at both ends and, for a node you hold, cheap in the middle. You have also
used sentinels on both sides, which turn four special cases into none. In an interview you will rarely write
all of this, but the two small operations, link in and unlink, come up whenever a problem asks for an order
that changes all the time.
