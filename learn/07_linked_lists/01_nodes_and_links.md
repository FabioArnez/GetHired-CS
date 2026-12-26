+++
id = "link1"
title = "Nodes and links: a list made of objects"
minutes = 40
tier = "core"
requires = ["run1", "pyds1"]
leads_to = []
summary = "Read, build and walk a singly linked list, and say what each operation costs next to a Python list."
+++

**After this lesson you can** read, build and walk a singly linked list, and say what each of its operations
costs compared with a Python list.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick. Its first four lines are a kind of definition that this course has not used so far. For now,
read `ListNode(9)` as "make an object that holds the value 9", and `ListNode(4, c)` as "make an object that
holds 4 and also knows the object `c`".

::: predict
Work out what this program prints.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

c = ListNode(9)
b = ListNode(4, c)
a = ListNode(7, b)
print(a.next.val, a.next.next.val)
```

Each of the three objects holds a value in `val` and, in `next`, the object that comes after it: `a` is followed
by `b`, and `b` by `c`. So `a.next` is the object `b`, and `a.next.val` is 4. One step further, `a.next.next` is
`c`, whose value is 9. Read a chain of dots from left to right, one object at a time.
:::

## The little you need about classes

Lists and dicts are kinds of object that Python gives you. A **class** describes a kind of object of your
own: it is a recipe for objects with named **fields**. The recipe above says that an object of the class
`ListNode` has two fields, `val` and `next`. You need three things from it:

- `ListNode(3)` makes a new object. Python runs `__init__` with `val = 3` and `next = None` (the default), and
  the lines `self.val = val` and `self.next = next` store the two in the new object. `self` is that new object.
  `ListNode(4, c)` does the same with `next = c`.
- `node.val` reads a field.
- `node.next = other` changes a field: from now on the `next` of that object is the object `other`.

A field is a name that lives inside an object, and it follows the rule from the lesson on names and objects
(run1): an assignment ties a name to an object and never copies the object. Run this. Then add the line
`a.next.val = 1` before the last `print`: the change made through `a.next` shows through `b`, because `a.next`
and `b` are two names for one object.

```python run
class ListNode:
    def __init__(self, val, next=None):
        self.val = val       # a field: the value this object holds
        self.next = next     # a field: another ListNode, or None

a = ListNode(7)              # make an object: val is 7, next is None
b = ListNode(4)
print(a.val, a.next)         # read two fields: 7 None

a.next = b                   # change a field: the next of a is now the object b
print(a.next.val)            # follow the field, then read: 4
print(a.next is b)           # True: one object, two names for it
print(b.val)
```

That is all of classes this module uses.

## A linked list: every node knows the next one

A **node** is one such object: a value, and a **link** to the node that follows it, kept in the field `next`. A
**singly linked list** is a chain of nodes with one link each, pointing forwards. Three things make up the list:

- The **head** is the first node. The program keeps a name for it, usually `head`. It keeps no other name: every
  other node is reached through the links.
- Each node's `next` is the node after it.
- The `next` of the last node, the **tail**, is `None`. That `None` marks the end. An empty list has no nodes at
  all: `head` is `None`.

```text
head
 |
 v
+---+---+      +---+---+      +---+------+
| 7 | .-+----> | 4 | .-+----> | 9 | None |
+---+---+      +---+---+      +---+------+
 val next       val next       val next
```

Compare this with the Python list from the lesson on lists (pyds1): a row of numbered slots, side by side in one
block of memory. The nodes of a linked list are separate objects that can lie anywhere in memory, and nothing
numbers them. Python found slot `i` of a list with one calculation. Here the only way to the third node is to
start at the head and follow two links.

## Walking: follow the links until `None`

Almost everything you do with a linked list starts with a walk from the head to the end. It has four parts:

1. **Start at the head.** `cur = head` gives the first node a second name. `head` itself stays where it is.
2. **Stop at `None`.** `while cur:` runs for as long as `cur` is a node. In a test a node counts as true and
   `None` as false, so this is short for `while cur is not None:`.
3. **Use the node.** Read `cur.val`.
4. **Step along the link.** `cur = cur.next` moves the name `cur` to the following node. It moves a name and
   changes no object: the list stays as it was.

```python
def total(head):
    result = 0
    cur = head               # 1. start at the head
    while cur:               # 2. stop at None
        result += cur.val    # 3. use the node
        cur = cur.next       # 4. step along the link
    return result
```

Here it is on the list 7 → 4 → 9, one row per round:

| round | `cur` is the node | `result` afterwards | `cur` after the step |
|---|---|---|---|
| 1 | 7 | 7 | the node 4 |
| 2 | 4 | 11 | the node 9 |
| 3 | 9 | 20 | `None`, so the loop ends |

Every node is visited once, so a walk over n nodes costs O(n) time. It uses one extra name: O(1) space.

Now step through a walk that looks for the largest value. The view draws the nodes as a chain, with the names
`head` and `cur` under the nodes they are tied to. It asks three times where `cur` will be after the step.

::: trace
`head` never moves. `cur` moves one node to the right per round, and the loop ends when it has left the list.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(5, ListNode(8, ListNode(2, ListNode(6))))
largest = head.val
cur = head
while cur:
    if cur.val > largest:
        largest = cur.val
    cur = cur.next  #? cur.val
print(largest)
```

Four rounds for four nodes. After the last round `cur` was `None`: that is the only way this loop ends. `head`
was still tied to the first node, so the list could be walked again.
:::

::: quiz
The nodes of a linked list have the fields `val` and `next`, and the `next` of the last node is `None`. This
function is meant to add 1 to every value and then return the first node. What does it return for a list of
three nodes?

```python
def add_one(head):
    while head:
        head.val += 1
        head = head.next
    return head
```

- [ ] The first node, and all three values are one larger :: The values are one larger, yes. Now look at the name `head` when the loop ends: which line moved it, and what is it tied to when `while head:` turns false?
- [ ] The last node :: A loop that ends on the last node would need the test `while head.next:`. This one keeps going for as long as `head` is a node, so it stops one step later.
- [x] `None` :: Yes. The loop moved the name `head` itself along the list, and it only stops once `head` is `None`. The three nodes were changed correctly, but the function has no name left for the first one.
- [ ] Nothing: it raises `AttributeError` :: An error needs a dot after `None`. The test `while head:` is checked before every round, so `head.val` and `head.next` only run while `head` is a node.
---
This slip is called **losing the head**. Walk with a second name, `cur = head`, and keep `head` for the moment
you need the first node again. Here the caller still has its own name for the first node, because moving a
parameter is invisible to the caller (the lesson on names and objects). Where `head` is the only name for the
list, the same loop loses the whole list: Python frees every node that nothing refers to any more.
:::

## A different loop: `while cur.next:`

Sometimes you want to stop **on** the last node, not after it, for example to hang a new node behind it. Then
the test looks one link ahead:

```python
def last_node(head):         # head must be a node, not None
    cur = head
    while cur.next:          # is there a node after cur?
        cur = cur.next
    return cur
```

The two loops differ by one round, and in what they need:

| loop | ends with `cur` on | rounds for n nodes | on an empty list (`head` is `None`) |
|---|---|---|---|
| `while cur:` | `None`, past the end | n | no rounds, no error |
| `while cur.next:` | the last node | n − 1 | `AttributeError`: `None` has no `next` |

::: predict
The test of this loop is `cur.next`, not `cur`. What does the program print?

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(3, ListNode(1, ListNode(4, ListNode(2))))
count = 0
cur = head
while cur.next:
    count += 1
    cur = cur.next
print(count, cur.val)
```

The loop makes a step only when there is a node to step to. From the first node that happens three times, and
then `cur` is the node 2, whose `next` is `None`. So `count` is 3, one less than the number of nodes, and `cur`
still is a node. With `while cur:` the count would be 4 and the last line would fail, because `cur` would be
`None`.
:::

## Every dot needs a node on its left

The most common error message in linked-list code is this one:

```text
AttributeError: 'NoneType' object has no attribute 'next'
```

It means that the code ran `x.next` (or `x.val`, with `'val'` at the end of the message) while `x` was `None`.
`None` is an object of the type `NoneType`, and it has no field `next` or `val`. You can see the error coming
before you run anything. For every dot in a loop, ask: **can the thing on its left be `None` here?** The test
of the loop, or an `if`, must have ruled that out.

| the body uses | so the test must make sure that | test |
|---|---|---|
| `cur.val`, `cur.next` | `cur` is a node | `while cur:` |
| `cur.next.val`, `cur.next.next` | `cur` and `cur.next` are nodes | `while cur and cur.next:` |

`and` checks from left to right and stops at the first false part, so `cur and cur.next` never reads `cur.next`
when `cur` is `None`. The order matters: `cur.next and cur` would read `cur.next` first.

::: predict
This loop is meant to stop at the first node that is followed by a smaller value. In this list no node is. The
`try` catches the error that ends the loop. What does the program print?

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(1, ListNode(5, ListNode(8)))
cur = head
try:
    while cur.next.val > cur.val:
        cur = cur.next
    print("stopped at", cur.val)
except AttributeError:
    print("AttributeError at", cur.val)
```

The test has two dots in a row: `cur.next.val`. It goes well at the nodes 1 and 5. At the node 8, `cur.next` is
`None`, and `None.val` raises the error, so the second `print` runs. The first dot was safe, because `cur` was
a node. Nothing made sure that `cur.next` was one. The repair is to ask first:
`while cur.next and cur.next.val > cur.val:`.
:::

Now do a walk yourself. The next block shows a drawing and no code.

::: hand show=head
The values of this list are in increasing order. A walk looks for the value 9. It starts at `head`, follows the
links, and stops at the first node whose value is 9 or larger, because the values after that node are larger
still. Click the nodes in the order in which the walk visits them, including the node at which it stops. Then
press Done.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(2, ListNode(5, ListNode(8, ListNode(11, ListNode(14)))))
target = 9
passed = 0
cur = head
while cur.val < target:
    passed += 1  #! pick cur
    cur = cur.next
stop = cur  #! pick cur
```

Four nodes, one after the other, although the values are sorted. In a sorted Python list a binary search would
have jumped to the middle slot first. A linked list has no way to jump: the only way to a node is through all
the nodes before it. The node 14 was never visited.
:::

## Building a list: at the front or at the back

**At the front.** A new node becomes the first node in two moves: its `next` is tied to the old first node, and
then `head` moves to the new node. `ListNode(x, head)` makes the node with its `next` already set, so one line
does both:

```python
head = None                      # an empty list
for x in [1, 2, 3]:
    head = ListNode(x, head)     # the new node points at the old head, then head moves to it
```

No walk and no other node is involved: O(1) for each value, however long the list is.

::: predict
Each new node is put in front of the list. What does this print?

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = None
for x in [1, 2, 3]:
    head = ListNode(x, head)
print(head.val, head.next.val, head.next.next.val)
```

The value that arrives last ends up first: the list is 3 → 2 → 1. The node 1 was made while `head` was `None`,
so its `next` is `None` and it is the tail. To get the values in the order of a Python list, feed them in
backwards: `for x in reversed(values):`. The helper `from_list` in the exercises of this module does exactly
that.
:::

Do three of these insertions by hand.

::: hand show=head,new
Three new nodes arrive one at a time: 9, then 4, then 7. Each must become the first node of the list. For each
new node, click the new node and then the node that its `next` must point to. After your move the gym moves
`head` to the new node and brings the following one. Press Done when all three are in the list.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(6, ListNode(2))
for x in [9, 4, 7]:
    new = ListNode(x)
    new.next = head  #! link new -> head
    head = new
```

Each insertion was one link, whether the list had two nodes or four. Nothing that was already in the list was
touched or moved. Compare that with `nums.insert(0, x)` on a Python list, which moves every value one slot to
the right.
:::

**At the back.** To add behind the last node you must be standing on it. Walking there costs O(n) each time, so
keep a second name, `tail`, on the last node and move it along. The first node is a special case: while the
list is empty there is no tail to hang anything on, and `head` has to be set.

```python
head = None
tail = None
for x in [3, 1, 4]:
    node = ListNode(x)
    if head is None:
        head = node              # the first node: it is head and tail at once
    else:
        tail.next = node         # hang the new node behind the old tail
    tail = node                  # the new node is the last one now
```

This keeps the order of arrival: 3 → 1 → 4. Each value costs O(1), because `tail` saves the walk.

::: trace
Watch the two names. `head` is set once and stays. Lines 13 and 14 both mention `tail`, and before each of them
the view asks what `tail.val` will be afterwards: one of the two lines changes a node, the other moves a name.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = None
tail = None
for x in [3, 1, 4]:
    node = ListNode(x)
    if head is None:
        head = node
    else:
        tail.next = node  #? tail.val
    tail = node  #? tail.val
print(head.val, tail.val)
```

`tail.next = node` changed an object, the old last node, and `tail` stayed on it. `tail = node` then moved the
name. In the other order `tail` would already be the new node, and `tail.next = node` would tie the new node to
itself.
:::

## What it costs, next to a Python list

`n` is the number of values. The linked list is held by `head` only, unless the row says otherwise.

| operation | Python list | linked list |
|---|---|---|
| read the value at position i | O(1): the place of the slot is computed | O(n): follow i links from the head |
| add at the front | O(n): every value moves one slot | O(1): one new node, one link |
| remove the first value | O(n): every value moves one slot | O(1): `head = head.next` |
| add at the back | O(1), averaged over many appends | O(n) to walk to the tail; O(1) if you keep `tail` |
| search for a value | O(n) | O(n) |
| count the values | O(1): the length is stored | O(n): walk and count, unless you keep a counter |
| memory | one slot of 8 bytes per value | one whole object per value |

Two rows deserve a remark. Search: a sorted Python list can be searched in O(log n) with binary search, but a
sorted linked list cannot, because binary search has to jump to the middle, and jumping is index arithmetic.
Memory: the links are not free. On the Python that this gym runs on (CPython 3.12), a node of the class above
takes about 80 bytes, against 8 bytes for a slot of a list. The values themselves come on top in both.

Run this. Then change `40_000` to `80_000` and run it again: `front_of_list` takes about four times as long,
`front_of_linked` and `middle_of_linked` about twice as long, and `middle_of_list` does not change.

```python run
import time

class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

def front_of_list(n):
    nums = []
    for x in range(n):
        nums.insert(0, x)           # every value already there moves one slot
    return nums

def front_of_linked(n):
    head = None
    for x in range(n):
        head = ListNode(x, head)    # one new node; nothing else is touched
    return head

def middle_of_list(nums, n):
    return nums[n // 2]             # computed: one step

def middle_of_linked(head, n):
    cur = head
    for _ in range(n // 2):         # no arithmetic: follow n // 2 links
        cur = cur.next
    return cur.val

n = 40_000
for build, middle in ((front_of_list, middle_of_list), (front_of_linked, middle_of_linked)):
    start = time.perf_counter()
    data = build(n)
    print(f"{build.__name__}: {(time.perf_counter() - start) * 1000:.1f} ms")
    start = time.perf_counter()
    for _ in range(100):
        middle(data, n)
    print(f"{middle.__name__}, 100 times: {(time.perf_counter() - start) * 1000:.2f} ms")
```

::: quiz
A program holds a singly linked list of one million nodes by one name, `head`, and nothing else. Which of
these takes the same small amount of work however long the list is?

- [ ] Reading the value of the last node :: In a Python list `nums[-1]` is computed. Here the program holds only the first node, and the only way to the last one is through every node in between.
- [x] Putting a new node in front of the first one :: Right. The new node's `next` is tied to the old first node and `head` moves to the new node. No other node is read or changed: O(1).
- [ ] Counting the nodes :: A Python list stores its length. Nothing in a chain of nodes stores how many there are, so counting is a walk to the end.
- [ ] Reading the value at position 500 000 :: A position is not an address here. Getting there means following 500 000 links, one at a time.
:::

## Where linked lists matter

- **Queues.** A queue adds at one end and removes at the other. With a name for the head and one for the tail,
  both ends cost O(1). Python's `collections.deque`, from the lesson on stacks and queues, is built this way:
  it is a chain of linked blocks of slots. The lab at the end of this module builds a queue of this kind from
  nodes.
- **Caches that forget the oldest entry.** A cache with room for a fixed number of entries throws out the entry
  that has gone unused the longest. It keeps the entries in a linked list in order of use, because moving one
  entry to the front must cost O(1). The gym exercise alg35 builds one.
- **Interviews.** Linked-list questions are popular because they show whether you can change links between
  objects without losing track of them. The next two lessons are about that.

In everyday Python you will seldom write a linked list yourself. A `list` or a `deque` covers almost every need.

::: note Coming from C, C++ or Java
`ListNode` is the `struct Node { int val; Node* next; }` you know, and `None` is the null pointer. Three things
differ. There is no `->` and no `*`: every Python name is already a reference, so `cur.next` follows the link.
There is no `delete` or `free`: a node disappears when nothing refers to it any more. And following a null
link is not undefined behaviour: it raises `AttributeError`, as a `NullPointerException` would in Java.
:::

## Your turn

::: arrange
Build a program that counts the nodes of a list with a walk, and still has its head afterwards.

```python
class ListNode:
    def __init__(self, val, next=None):
        self.val = val
        self.next = next

head = ListNode(4, ListNode(7, ListNode(1)))
count = 0
cur = head
while cur:
    count += 1
    cur = cur.next
print(count, head.val)
```
:::

The exercise files of this module define `ListNode` in a shorter way, with `@dataclass`. It is the same class
with the same two fields: Python writes the `__init__` for you. Each file also gives you two helpers, so that
examples and tests can be written with Python lists. `from_list([1, 2, 3])` builds the list 1 → 2 → 3 and
returns its head, and `to_list(head)` walks a list and returns its values as a Python list. The gym's
linked-list exercises come with the same class and the same helpers.

::: exercise llink01 complete
The walk is set up for you, with a test that looks one link ahead. Fill in what happens at each node, and the
step.
:::

::: exercise llink02 write
Now on your own: walk two lists at the same time and build a third one at the back. Decide first which dots
can meet a `None`.
:::

::: explain
Putting a new value at the front costs O(n) in a Python list and O(1) in a linked list. Why? And what does the
linked list give up in exchange?
---
A Python list keeps its values side by side in numbered slots, so a new value at position 0 forces every other
value to move one slot to the right. A linked list has no positions to keep in order: the new node is tied to
the old first node, `head` moves to the new node, and no other node is touched. In exchange there is no index
arithmetic: reaching position i means following i links, which is O(n), and every value needs a whole node,
which takes several times the memory of a slot.
:::

## How to recognise it

A problem is about a linked list when it hands you a `head` and speaks of nodes and `next`. Start from the four
parts of the walk, and before you write a dot ask whether the thing on its left can be `None`. Reach for a
linked structure of your own when values are added and removed at the ends, or in the middle at a place you
already hold, and never read by position.

It is the wrong structure when you read by position or search sorted data: a Python list reads position i in
O(1) and can be searched with binary search, and a linked list can do neither.

This lesson only read lists and built them. The next one, "Rewiring", changes the links of a list that already
exists, which is what the gym's linked-list exercises ask for.
