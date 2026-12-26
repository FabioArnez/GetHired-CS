+++
id = "link2"
title = "Rewiring: change the links without losing the list"
minutes = 45
tier = "core"
requires = ["link1"]
leads_to = ["alg31", "alg32"]
summary = "Insert and delete nodes by changing links in a safe order, with a dummy node so that the first node is no special case."
+++

**After this lesson you can** insert and delete nodes by changing links in the right order, and remove the
special case of the first node with a dummy node in front of the list.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
The two lines after `new = ListNode(9)` are meant to put the node 9 between the nodes 1 and 2. Work out what
the program prints.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

a = ListNode(1, ListNode(2))
new = ListNode(9)
a.next = new
new.next = a.next
print(new.next.val, new.next is new)
```

`a.next = new` overwrites the only link to the node 2. One line later `a.next` no longer means the node 2: it
is the new node. So `new.next = a.next` ties the new node to itself. The node 2 is lost, because nothing refers
to it any more, and a walk from `a` would visit 1, 9, 9, 9 and never end. If you answered `2 False`, you read
`a.next` in the last line as it was two lines earlier.
:::

## Two links, and their order

Putting the node `new` behind the node `a` takes two changes: the `next` of `new` must become the node that
followed `a`, and the `next` of `a` must become `new`.

```text
before                              after

 a                                   a
 |                                   |
 v                                   v
[1] -------------> [2]              [1]              [2]
                                     |                ^
       new --> [9]                   +----> [9] ------+
                                             ^
                                             |
                                            new
```

The program has one way to reach the node 2: through `a.next`. So `a.next` must be read before it is
overwritten. That fixes the order:

1. **Point the new node first.** `new.next = a.next`. Nothing that was in the list changes. The node 2 now has
   two links leading to it.
2. **Then turn the old link.** `a.next = new`.

The general rule, which every rewiring in this lesson follows: **save what you are about to cut off.** Before
you assign to some `x.next`, look at the node that it points to now. If that link is the only way to reach the
node, tie something else to the node first: the `next` of the new node, as here, or a plain name.

Both changes are single assignments, so an insertion behind a node you hold costs O(1), wherever in the list
it happens. In a Python list, `insert` in the middle moves half the values.

## Deleting: skip over the node

To delete the node behind `a`, tie `a.next` to the node one further on:

```python
a.next = a.next.next
```

```text
before                             after

[1] ---> [2] ---> [3]              [1] --------------> [3]
 ^                                  ^                   ^
 a                                  a         [2] ------+
```

Python works out the right-hand side first: the node two links on from `a`, or `None` if the deleted node was
the last. Then it changes the link of `a`. The deleted node still points into the list, which does no harm:
nothing points to it, so no walk can reach it and Python frees it. One assignment: O(1).

The rule from the last lesson applies: every dot needs a node on its left. `a.next.next` is safe only when
`a.next` is a node, which means: when there is something to delete.

Insertion and deletion have one thing in common. Both change the `next` of the node **before** the place where
something happens. A singly linked list cannot be walked backwards, so you must already be standing there. The
loops of this lesson therefore **stand one node early**: they hold a name `prev` and look at `prev.next`.

Step through two insertions and two deletions. An inserted node is drawn a row lower, under the gap it goes
into, and the arrows show the links.

::: trace
Each function gets the node before the place. Watch the order of the two lines in `insert_after`, and where the
arrow of `prev` goes in `delete_after`.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def insert_after(prev, val):
    new = ListNode(val)
    new.next = prev.next  #? new.next.val
    prev.next = new

def delete_after(prev):
    prev.next = prev.next.next  #? prev.next.val

head = ListNode(3, ListNode(5, ListNode(8)))
insert_after(head, 4)
insert_after(head.next.next, 6)
delete_after(head)
delete_after(head.next)
print(head.val, head.next.val, head.next.next.val)
```

No node was moved, and no node other than `prev` and the new one was changed. The two deleted nodes vanished
from the drawing at the moment nothing referred to them any more.
:::

::: predict
`prev` deletes the node behind it twice, with one step in between. What does the program print?

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(1, ListNode(2, ListNode(3, ListNode(4))))
prev = head
prev.next = prev.next.next
prev = prev.next
prev.next = prev.next.next
print(head.val, head.next.val, head.next.next)
```

The first deletion skips the node 2: the list is 1 → 3 → 4. Then `prev` steps to the node that follows it now,
which is 3, and the second deletion skips the node 4. Its right-hand side, `prev.next.next`, is the `next` of
the last node: `None`. So the list is 1 → 3, and the third value printed is `None`. If you had `prev` step to
the node 2, you used the old link, and the node 2 is no longer in the list.
:::

Now make the links yourself.

::: hand show=head,new
Change this list in three stages, one link at a time. First put the new node 7 between the nodes 5 and 8: that
takes two links, in the order that never cuts the rest of the list off. Then delete the node 2 with one link.
Then delete the last node, 6, with one link. For each link, click the node whose `next` changes and then the
node it must point to (or None). Press Done after the fourth link.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(4, ListNode(5, ListNode(8, ListNode(2, ListNode(6)))))
new = ListNode(7)
prev = head.next
new.next = prev.next  #! link new -> prev.next
prev.next = new  #! link prev -> new
prev = new.next
prev.next = prev.next.next  #! link prev -> prev.next.next
prev.next = None  #! link prev -> None
```

Apart from the new node's own link, every link you changed belonged to the node before the place: 5 for the
insertion, 8 for both deletions. The nodes 2 and 6 were never touched themselves. They left the list when the
link that led to them was turned away.
:::

## The first node is a special case

Here is a problem that needs many deletions. *Remove every node whose value is larger than `limit`, and return
the first node of what is left.*

Standing one node early works for every node that has a node before it. The first node has none. Deleting it
means moving `head`, which is a different kind of line, so the plain solution has two loops for one job:

```python
def remove_above(head, limit):
    while head and head.val > limit:      # the special case: the first node must go
        head = head.next
    prev = head
    while prev and prev.next:             # every other node: stand one node early
        if prev.next.val > limit:
            prev.next = prev.next.next
        else:
            prev = prev.next
    return head
```

It is correct. But the first loop is easy to forget, and a test whose first value stays in the list does not
notice that it is missing. Insertion has the same special case: a node that must go in front of the first one
has no node to stand on either.

## A dummy node in front

The cure is one extra node in front of the list: a **dummy** node, also called a **sentinel**. Its value is
never read. Its only job is to be the node before the first real node. Now every real node has a node before
it, and the special case is gone.

```text
dummy       head
  |          |
  v          v
 [0] -----> [8] ---> [3] ---> [9] ---> [7] ---> [4] ---> None
```

A loop that rewires a list has four parts:

1. **Put a dummy in front.** `dummy = ListNode(0, head)`.
2. **Stand one node early.** `prev = dummy`, and the loop runs while `prev.next` is a node. The node under
   examination is always `prev.next`.
3. **Rewire or step, never both.** A round either changes `prev.next` or moves `prev` forward.
4. **Return `dummy.next`.** That is the first real node, whichever node it is by now.

```python
def remove_above(head, limit):
    dummy = ListNode(0, head)             # 1. put a dummy in front
    prev = dummy                          # 2. stand one node early
    while prev.next:
        if prev.next.val > limit:
            prev.next = prev.next.next    # 3. rewire: skip the node behind prev ...
        else:
            prev = prev.next              # 3. ... or step. Never both.
    return dummy.next                     # 4. the first real node, whichever it is now
```

Here it is on 8 → 3 → 9 → 7 → 4 with `limit = 5`, one row per round. The dummy is written as 0.

| round | `prev` | `prev.next` | what happens | the list afterwards |
|---|---|---|---|---|
| 1 | 0 | 8 | rewire | 0 → 3 → 9 → 7 → 4 |
| 2 | 0 | 3 | step | 0 → 3 → 9 → 7 → 4 |
| 3 | 3 | 9 | rewire | 0 → 3 → 7 → 4 |
| 4 | 3 | 7 | rewire | 0 → 3 → 4 |
| 5 | 3 | 4 | step | 0 → 3 → 4 |
| end | 4 | `None` | return `dummy.next`: the node 3 | |

Round 1 deleted the first real node with the same line that deleted the others. Rounds 3 and 4 show why a round
must not do both things: after a deletion, `prev.next` is a node that has not been examined yet. Had `prev`
stepped forward after round 3, the node 7 would have been passed over.

Step through the same function on another list. Its first two nodes must go, one after the other.

::: trace
The node on the far left is the dummy. `prev` stays on it for as long as the node behind it has to go. The view
asks what `prev.next.val` is after each deletion: that is the node the next round examines.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def remove_above(head, limit):
    dummy = ListNode(0, head)
    prev = dummy
    while prev.next:
        if prev.next.val > limit:
            prev.next = prev.next.next  #? prev.next.val
        else:
            prev = prev.next
    return dummy.next

head = ListNode(7, ListNode(9, ListNode(2,
                ListNode(8, ListNode(4)))))
head = remove_above(head, 5)
print(head.val, head.next.val)
```

Three deletions, all made by the same line, the first two at the front of the list. The function returned
`dummy.next`, the node 2. The name `head` inside the function was still tied to the node 7, which is not in the
list any more.
:::

::: predict
This version of the loop steps forward in every round, also after a deletion. It is meant to remove every value
above 5. What does the program print?

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def remove_above(head, limit):
    dummy = ListNode(0, head)
    prev = dummy
    while prev.next:
        if prev.next.val > limit:
            prev.next = prev.next.next
        prev = prev.next
    return dummy.next

head = remove_above(ListNode(6, ListNode(7, ListNode(2, ListNode(1)))), 5)
print(head.val, head.next.val)
```

Round 1 deletes the node 6, and then `prev` steps from the dummy onto the node 7. From now on 7 is the node
that `prev` stands on, and the loop only ever examines `prev.next`. The node 7 is never tested, so it stays: the
list is 7 → 2 → 1. Rewire or step, never both.
:::

::: quiz
Nodes have the fields `val` and `next`, and `ListNode(0, head)` makes a node whose `next` is `head`. This
function is meant to remove every node whose value is above `limit`. It ends with `return head`. For which list
does the caller get a wrong result when `limit` is 5?

```python
def remove_above(head, limit):
    dummy = ListNode(0, head)
    prev = dummy
    while prev.next:
        if prev.next.val > limit:
            prev.next = prev.next.next
        else:
            prev = prev.next
    return head
```

- [ ] 2 → 9 → 3 :: The node 9 is skipped correctly, and the first node stays. So `head` and `dummy.next` are the same node at the end, and the caller gets 2 → 3.
- [x] 9 → 2 → 3 :: Yes. The dummy's link is turned to the node 2, but the name `head` is still tied to the node 9, and the node 9 still points to 2. The caller gets 9 → 2 → 3, as if nothing had been removed.
- [ ] 2 → 3 → 9 :: Deleting the last node changes the link of the node 3, and the first node stays. `head` is still the first node of the result.
- [ ] None of them: `head` and `dummy.next` are always the same node :: They are the same node only for as long as the first node stays in the list. Look for the list whose first node has to go.
:::

## Building a result behind a tail

A dummy has a second use: as the front of a list that you are building. In the last lesson, building at the back
needed `if head is None:` for the first node, because an empty list has no last node to hang anything behind.
Start the result with a dummy, and it always has a last node. At first that is the dummy itself.

A problem of this kind. *Reorder a list so that every node with an even value comes before every node with an
odd value. Within each group the nodes keep their order. Move the nodes: do not make new ones.*

The plan is two result lists, each with a dummy in front and a name on its last node:

1. **Walk the list.** Hang each node behind the tail of its group, and move that tail onto it.
2. **Join.** Tie the last even node to the first odd node.
3. **Close the end.** Set the `next` of the last odd node to `None`.

Run it. Then put a `#` in front of the line of step 3 and run it again: the values start to repeat. Then, still
without step 3, change the input to `[3, 2, 5, 4, 7]`, which ends with an odd value: the output is right, and
nothing shows that a line is missing.

```python run
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def evens_first(head):
    even_dummy = ListNode(0)              # the front of the even group
    even_tail = even_dummy
    odd_dummy = ListNode(0)               # the front of the odd group
    odd_tail = odd_dummy
    cur = head
    while cur:
        if cur.val % 2 == 0:
            even_tail.next = cur          # 1. hang the node behind the tail of its group ...
            even_tail = cur               #    ... and move that tail onto it
        else:
            odd_tail.next = cur
            odd_tail = cur
        cur = cur.next
    even_tail.next = odd_dummy.next       # 2. join: the odd nodes follow the last even node
    odd_tail.next = None                  # 3. close the end
    return even_dummy.next

head = None
for x in reversed([3, 2, 5, 4]):
    head = ListNode(x, head)
cur = evens_first(head)
for _ in range(10):                       # at most 10 values, in case the links run in a circle
    if cur is None:
        break
    print(cur.val, end=" ")
    cur = cur.next
```

On 3 → 2 → 5 → 4, one row per round (each group is written without its dummy):

| `cur` | even group afterwards | odd group afterwards |
|---|---|---|
| 3 | (empty) | 3 |
| 2 | 2 | 3 |
| 5 | 2 | 3 → 5 |
| 4 | 2 → 4 | 3 → 5 |

The join gives 2 → 4 → 3 → 5. Is a node lost when `odd_tail.next = cur` overwrites a link? No: the link that is
overwritten belongs to a node that the walk has passed, and the node it led to is already held by the other
group. And `cur = cur.next` reads the link of `cur` before any later round changes it.

Step 3 is the one that gets forgotten, and you have seen what happens then. During the walk no node's own
`next` is cleared, so the last odd node still has the link it had in the original list. Here that is the link
from 5 to 4, and 4 now leads to 3: the result runs 2 → 4 → 3 → 5 → 4 → 3 → 5 and so on, in a circle, and a
walk over it never ends. When the original list ends with an odd node, that old link is `None` already, and
the mistake stays hidden.

::: quiz
Nodes have the fields `val` and `next`, and `ListNode(0)` makes a node whose `next` is `None`. This function
moves the nodes with even values in front of the nodes with odd values. It gives the right result for
1 → 2 → 3. For 1 → 2, a walk over its result never ends. Which line is missing directly before the `return`?

```python
def evens_first(head):
    even_dummy = ListNode(0)
    even_tail = even_dummy
    odd_dummy = ListNode(0)
    odd_tail = odd_dummy
    cur = head
    while cur:
        if cur.val % 2 == 0:
            even_tail.next = cur
            even_tail = cur
        else:
            odd_tail.next = cur
            odd_tail = cur
        cur = cur.next
    even_tail.next = odd_dummy.next
    return even_dummy.next
```

- [ ] `even_tail.next = None` :: The line above the `return` has only now tied the last even node to the odd group. This would cut the odd nodes off again.
- [x] `odd_tail.next = None` :: Yes. The last odd node keeps the link it had in the original list. In 1 → 2 that is the link from 1 to 2, and 2 now leads back to 1. In 1 → 2 → 3 the last odd node is 3, whose link was `None` all along.
- [ ] `cur.next = None` :: When the loop has ended, `cur` is `None`, so this line would raise `AttributeError`. Ask which node is the last one of the result.
- [ ] `odd_dummy.next = None` :: The odd dummy is not part of the result, so clearing its link changes nothing that the caller can see. The circle is made of real nodes.
:::

## By hand: turn every link around

One more rewiring, done by hand, to see the rule "save what you are about to cut off" from the other side.

::: hand show=head keep=nodes
Reverse this list by hand, so that it reads 5 → 1 → 7 → 3. Go through the nodes in their present order, starting
at the head. For each node, click it and then the node that stands before it now. The first node has no node
before it: for that one, click None, because it will be the last node. After your fourth link the gym moves
`head` to the node 5. Then press Done.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(3, ListNode(7, ListNode(1, ListNode(5))))
nodes = [head, head.next, head.next.next, head.next.next.next]
before = None
for node in nodes:
    node.next = before  #! link node -> before
    before = node
head = before
```

After your first link, nothing in the list led to the node 7 any more. The drawing kept the nodes 7, 1 and 5
for you. A program has no drawing: before it turns the link of a node around, it must tie a name to the node
that the link led to, or the rest of the list is gone. Writing that as a loop, with O(1) extra memory, is the
gym exercise alg31.
:::

## What it costs

Each insertion or deletion is O(1) once you stand on the node before the place. Getting there is a walk, O(n).
A loop that walks the list once and rewires as it goes is O(n) time in total. All of it happens in place: the
extra memory is a few names and one or two dummy nodes, O(1).

Compare the Python list. The comprehension `[x for x in nums if x <= limit]` is also O(n), but it builds a
second list of up to n values. And deleting the values one by one with `del nums[i]` moves the rest of the list
every time: O(n²) in all.

::: note Coming from C, C++ or Java
In C you would avoid the special case with a pointer to a pointer (`Node **pp = &head`) and write through it.
Python has no address of a name, so the dummy node is the standard tool: it turns "the place where the first
link is stored" into an ordinary `next` field. Nothing needs to be freed: when the function returns, no name is
tied to the dummy any more, and it disappears together with the deleted nodes.
:::

## Your turn

::: arrange
Build a program that removes repeated values from a sorted list, so that every value stays once. It stands on a
node and deletes the node behind it for as long as that node holds the same value. The first node always
stays, so no dummy is needed.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(2, ListNode(2, ListNode(5, ListNode(5))))
cur = head
while cur and cur.next:
    if cur.next.val == cur.val:
        cur.next = cur.next.next
    else:
        cur = cur.next
print(head.val, head.next.val, head.next.next)
```
:::

::: exercise llink03 complete
The dummy, the loop and the names for the two nodes of a pair are given. Fill in the three links, in an order
that loses nothing, and the step.
:::

::: exercise llink04 write
Now the whole pattern on your own. The new node may have to go in front of the first one: decide how to avoid a
special case for that.
:::

::: explain
A function deletes some nodes from a singly linked list and returns the first node of the result. Why do many
solutions start with `dummy = ListNode(0, head)`, an extra node whose `next` is the first node, and end with
`return dummy.next`? Say which special case this removes, and why `return head` would be wrong.
---
To delete a node you change the `next` of the node before it, and the first node has no node before it, so
deleting it needs separate code that moves `head`. With a dummy in front, every real node has a node before
it, and the same line deletes the first node as any other. The result is `dummy.next` because the first node
may have changed: `head` can still be tied to a node that was deleted.
:::

## How to recognise it

Reach for rewiring when a problem says "in place", "do not create new nodes" or "O(1) extra space" and asks
you to remove, insert or reorder nodes. Use a dummy in front whenever the first node of the result may be a
different node from the first node of the input. Use a dummy and a tail when the result is put together from
nodes taken one at a time, from one list or from several.

You do not need any of it when the list is only read: then the plain walk of the last lesson is enough. And
before every assignment to a `next`, ask the question of this lesson: what did that link lead to, and can I
still reach it?

Next, use it under the clock in the gym: alg31 turns every link of a list around, which you have done by hand,
and alg32 builds one sorted list from two with a dummy and a tail.
