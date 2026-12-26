+++
id = "back1"
title = "Backtracking: choose, explore, undo"
minutes = 45
tier = "core"
requires = ["rec2"]
leads_to = ["alg62", "alg63", "alg66"]
summary = "List every sequence or selection a problem allows, with one path that grows and shrinks: choose, explore, undo."
+++

**After this lesson you can** write a search that lists every sequence or every selection a problem allows,
with one list that grows on the way down and shrinks on the way back, and say how many results it will produce
before you run it.

## Start with a guess

Try this before any explanation. A wrong guess is fine: it shows what you expect a list to do when many calls
share it.

::: predict
`extend` calls itself inside a loop, and every call works on the same list `path`. Work out the four lines
this program prints.

```python
path = []

def extend(left):
    if left == 0:
        print(path)
        return
    for part in (1, 2):
        if part <= left:
            path.append(part)
            extend(left - part)
            path.pop()

extend(3)
print(path)
```

The first three lines are the three ways to write 3 as a sum of 1s and 2s when the order counts: `[1, 1, 1]`,
`[1, 2]` and `[2, 1]`. The last line is `[]`. Every `append` is followed, once the call below it has returned,
by a `pop`. So each call hands the list back as it found it, and the first call hands back an empty list. One
list did all the work: it grew on the way down, shrank on the way back, and was never copied.
:::

## From counting the ways to listing them

The lesson on recursion that branches drew the tree of calls of a search: one level for each decision, one
branch for each choice. Its functions answered with one number, such as the number of ways to pack a rucksack.
Many problems ask for the ways themselves: every code that a lock allows, every team that can be sent, every
order in which the jobs can run. The answer is then a list of results, and each result is a list of its own.

The tree stays the same. Here it is for "write 3 as a sum of 1s and 2s". A node shows the parts chosen on the
way down to it, which is called the **path**. `left` is what the parts still have to add up to.

```text
                       []                        left = 3
                    /      \
                 [1]        [2]                  left = 2 and 1
                /   \          \
          [1, 1]    [1, 2]     [2, 1]            left = 1, 0 and 0
            /
      [1, 1, 1]                                  left = 0
```

A path with `left = 0` is a result. There are three, and the search has to reach every one of them.

How does a call know its path? The function `flips` of that lesson passed a new string down with every call
(`chosen + "H"`). With lists that would be `path + [part]`: a new list for every call. It works. But the state
of a search is often more than a path: a set of the items that are used, a board with pieces on it, marks on a
grid. Building all of that again for every call is expensive, and it is not needed. The search goes depth
first, so at any moment only one path exists: the one from the top of the tree to the call that is running.
One list can hold it, if every call puts the list back in order before it returns.

## The pattern: choose, explore, undo

A search of this kind is called **backtracking**: it follows one path as far as it goes, then steps back and
tries the next choice. Around every recursive call it does three things.

1. **Choose.** Append one choice to `path`.
2. **Explore.** Call the function again. That call lists every result that starts with the path as it is now.
3. **Undo.** Pop the choice. `path` is what it was before step 1, and the loop can try the next choice.

The base case is a path that is complete: **record a copy** of it.

```python
def sums(n):
    result = []
    path = []                           # ONE list for the whole search

    def extend(left):                   # left: what the parts still have to add up to
        if left == 0:                   # the path is complete:
            result.append(path[:])      # record a copy of it
            return
        for part in (1, 2):
            if part <= left:
                path.append(part)       # choose
                extend(left - part)     # explore
                path.pop()              # undo

    extend(n)
    return result
```

`extend` is defined inside `sums` so that it can use `path` and `result`, the way `feasible` read the variables
of the function around it in the lesson on binary search on the answer.

The promise that makes one list enough: **when a call of `extend` returns, `path` is exactly as it was when
that call started.** A call keeps the promise by popping after every append, and it relies on the calls below
it, which keep the same promise.

Here is `sums(3)`, one row for every change of `path`:

| step | `path` afterwards | what happens next |
|---|---|---|
| choose 1 | `[1]` | |
| choose 1 | `[1, 1]` | |
| choose 1 | `[1, 1, 1]` | `left` is 0: record `[1, 1, 1]` |
| undo | `[1, 1]` | a 2 does not fit, so this call is finished |
| undo | `[1]` | |
| choose 2 | `[1, 2]` | `left` is 0: record `[1, 2]` |
| undo | `[1]` | both parts are tried, so this call is finished |
| undo | `[]` | |
| choose 2 | `[2]` | |
| choose 1 | `[2, 1]` | `left` is 0: record `[2, 1]` |
| undo | `[2]` | a 2 does not fit |
| undo | `[]` | both parts are tried: the search is over |

Read the middle column from top to bottom. It is a walk through the tree above: down an edge with every
"choose", back up the same edge with every "undo".

Now step through the same function with the parts 2 and 3. With these parts a path can get stuck: when 1 is
left, no part fits. A call in that position chooses nothing, records nothing and returns. Such a path is called
a **dead end**. In this program `path` and `result` are variables of the main program, which keeps the drawing
of the calls small: a call shows only its `left`.

::: trace calls=extend
The parts 2 and 3 must add up to 6. Lines 10 to 12 are choose, explore and undo. Watch `path` next to the
drawing of the calls: it always holds the choices on the way from the first call to the call that is running.
Three times the view asks what `path` holds after an undo.

```python
path = []
result = []

def extend(left):
    if left == 0:
        result.append(path[:])
        return
    for part in (2, 3):
        if part <= left:
            path.append(part)
            extend(left - part)
            path.pop()  #? path

extend(6)
print(result)
```

Eight calls, two results. Twice a call was `extend(1)`, a dead end: its loop chose nothing, and the call
returned without recording anything. The search did not start again from the top. It went back one step, to
the path it had before, and tried the next part there. That step back is what gives backtracking its name.
:::

## Record a copy, never the list itself

The base case says `result.append(path[:])`, not `result.append(path)`. The next question shows why.

::: predict
This search for the ways to write 3 as a sum of 1s and 2s records `path` itself, where it should record
`path[:]`. What does the program print?

```python
def sums(n):
    result = []
    path = []

    def extend(left):
        if left == 0:
            result.append(path)
            return
        for part in (1, 2):
            if part <= left:
                path.append(part)
                extend(left - part)
                path.pop()

    extend(n)
    return result

print(sums(3))
```

It prints `[[], [], []]`. `result.append(path)` does not store what `path` looks like at that moment. It ties
one more position of `result` to the list object that `path` names, as the lesson "Names are labels, not
boxes" showed. The search records three times, so `result` holds the same list three times, and the search
goes on changing that list. At the end every choice has been undone and the list is empty, three times over.
`path[:]` builds a new list with the same items: a picture of the path that later steps cannot reach.
:::

When the results are strings, `"".join(path)` is the copy: it builds a new string from the items of the path.

## Two shapes of decision

Before you write a search, decide what one level of its tree decides. There are two shapes.

**Sequences: "which item goes at this position?"** The order matters: `[1, 2]` and `[2, 1]` are different
results. Every level fills one position, and the loop offers every item that the rules allow there. The sums
above have this shape.

**Selections: "which item comes next, never going back?"** In a team, a hand of cards or a set of toppings
the order does not matter: A with B is the same team as B with A. If the search filled positions, it would
build that team twice, once in each order. So a selection is built in one order only, the order of the input.
Every call gets a **start index** and may choose only from the items at `start` or later. When it has chosen
item `i`, the call below it starts at `i + 1`.

A worked example. *List all teams of exactly `k` people out of a list of people, every team once.*

```python
def teams(people, k):
    result = []
    path = []

    def extend(start):                       # only the people from position start on may be chosen
        if len(path) == k:
            result.append(path[:])
            return
        for i in range(start, len(people)):
            path.append(people[i])           # choose
            extend(i + 1)                    # explore: nobody at position i or before it
            path.pop()                       # undo

    extend(0)
    return result
```

`teams(["A", "B", "C", "D"], 2)` returns AB, AC, AD, BC, BD and CD: six teams, each as a list such as
`["A", "B"]`. BA is never built, because a call that has chosen B looks only at C and D.

There is a second way to build each selection once, which you know from the rucksack of the lesson on
recursion that branches: go through the items one by one and decide **in or out** for each. That tree has two
branches at every call and one level for each item. The start index gives a tree with fewer calls, and it is
the form to use when the selection has a fixed size.

The next block draws the tree of choices of `teams` for four people. Perform the search on it yourself.

::: hand show=root,path
This is the tree of choices of a search for all teams of two out of the people A, B, C and D, every team once.
A node shows the path so far, and the letter on an edge is the person chosen there. The search stands on the
top node, marked `start`, with an empty `path`. Click the other nodes in the order in which the search reaches
them. From the node where it stands, the search goes down to the leftmost node below it that it has not
visited yet. When there is none, it goes back up to the node above. The list `path` shows what the search
holds while it waits for your click. Press Done when the search has tried everything.

```python
class Node:
    def __init__(self, label, children=None):
        self.label = label
        self.children = children or {}

root = Node("start", {
    "A": Node("A", {"B": Node("AB"), "C": Node("AC"), "D": Node("AD")}),
    "B": Node("B", {"C": Node("BC"), "D": Node("BD")}),
    "C": Node("C", {"D": Node("CD")}),
    "D": Node("D"),
})
path = []

def search(node):
    for person, child in node.children.items():
        path.append(person)  #! pick child
        search(child)
        path.pop()

search(root)
```

After AD the list was empty again: two undos, one for D and one for A, before B could be chosen. The tree gets
thinner to the right, because a path that starts with B may not go back to A. The node D is a dead end:
nobody comes after D, so that path can never become a team of two. The search finds that out by itself, when
the loop of that call has nothing to offer.
:::

::: quiz
A search is meant to list teams of 3 people out of 5, where the order inside a team does not matter. It fills
three positions, and at each position its loop offers every person who is not yet in the path. How many lists
does it record, and how many different teams are among them?

- [ ] 10 lists, 10 different teams :: That is what a search with a start index records. This one offers every person who is not in the path at every position, so it also builds B, A, C after A, B, C.
- [x] 60 lists, 10 different teams :: Right. 5 choices, then 4, then 3 make 60 sequences, and every team of 3 is among them in each of its 3 × 2 × 1 = 6 orders.
- [ ] 125 lists, 10 different teams :: 5 × 5 × 5 counts sequences in which a person may come twice. This loop leaves out the people who are in the path already: how many choices are left at the second position?
- [ ] 60 lists, 60 different teams :: The 60 lists are all different as sequences. As teams they are not: the list A, B, C and the list C, A, B hold the same three people.
:::

## When an item may be used only once in a sequence

Some sequences use every item at most once: a running order, a seating plan, who gives a present to whom. The
loop must then leave out the items that are in the path already. Testing `x in path` would scan the path every
time. A list of flags answers in one step: `used[x]` is `True` while item `x` is in the path. The flags are
part of the state of the search, like the path, so they follow the same rhythm: **choose** makes two changes,
and **undo** takes both of them back.

::: predict
Three people, numbered 0, 1 and 2, each put their name into a hat and then draw one name each. `path[i]` is
the name that person `i` draws. Nobody may draw their own name, and every name is drawn once. Work out what
this program prints.

```python
def draws(n):
    result = []
    path = []
    used = [False] * n                 # used[x]: has name x been drawn?

    def extend():
        i = len(path)                  # the person who draws next
        if i == n:
            result.append(path[:])
            return
        for x in range(n):
            if used[x] or x == i:      # drawn already, or their own name
                continue
            path.append(x)             # choose: two changes
            used[x] = True
            extend()                   # explore
            used[x] = False            # undo: both changes
            path.pop()

    extend()
    return result

print(draws(3))
```

It prints `[[1, 2, 0], [2, 0, 1]]`. Person 0 may draw 1 or 2. After 1, person 1 may draw 0 or 2. The path
`[1, 0]` is a dead end: only name 2 is left for person 2, and that is their own. The path `[1, 2]` leaves name
0 for person 2, which gives the first result. After 2, person 1 can only draw 0 (2 is used and 1 is their
own), and person 2 gets 1. If the undo forgot `used[x] = False`, name 0 would still count as drawn after the
dead end, no path could be completed any more, and the program would print `[]`.
:::

## What it costs

A search that lists every result cannot be faster than writing the results down, and each result is copied
once when it is recorded. So **count the results first**: the cost is at least the number of results times the
length of one result. The calls above the leaves of the tree add to that, but as long as most paths lead to a
result they do not change the picture.

To count, multiply the choices level by level. A sequence of n positions with m choices at each has mⁿ
results. "In or out" for n items has 2ⁿ. Putting n different items in order has n choices, then n − 1, then
n − 2 and so on: n × (n − 1) × … × 1, written **n!** and read "n factorial".

| what is listed | number of results | n = 10 | n = 15 | n = 20 |
|---|---|---|---|---|
| the teams of 3 out of n people | n × (n − 1) × (n − 2) / 6 | 120 | 455 | 1 140 |
| every way to say "in" or "out" for n items | 2ⁿ | 1 024 | 32 768 | 1 048 576 |
| every order of n different items | n! | 3 628 800 | about 1.3 million million | about 2.4 million million million |

Python manages roughly 10⁷ to 10⁸ simple steps in a second. A million results of length 20 are within reach,
so a search over "in or out" works up to about n = 20. A search over orders works up to about n = 10 and is
hopeless at n = 15. That is why problems of this kind come with small limits, and why the limit tells you
which tree the author had in mind.

Besides the results, the search needs only the path and one frame for each level of the tree: O(n) extra
space. In an interview you would say: "there are 2ⁿ selections and copying one takes up to n steps, so
O(n × 2ⁿ) time, and O(n) space besides the output".

::: quiz
A correct backtracking search lists every order in which 12 different parcels can be delivered. What is the
right thing to say about its running time?

- [ ] It is fast: the path is 12 long and the loop has 12 rounds, about 144 steps :: That is the work of one call on one level. Count the leaves of the tree: 12 choices for the first parcel, 11 for the second, and so on.
- [ ] 2¹² = 4 096 orders, so it finishes at once :: 2ⁿ counts the ways to say "in" or "out" for n items. An order is something else: how many choices are there for the first parcel, and how many are left for the second?
- [x] 12! is about 479 million orders, each 12 long: far too slow :: Right. That is thousands of millions of steps, and the search cannot beat the size of its own output. The honest answer names that number and asks whether every order is needed, or only the best one or the number of them.
- [ ] The `used` flags make every test one step, so the search is O(n) :: The flags make one test cheap. They do not make the tree smaller: every order is still a leaf, and every leaf is reached and copied.
:::

::: note Words you will hear
A selection in which the order does not matter is a **combination**, and an arrangement in order is a
**permutation**. The tree of choices is also called the decision tree or the state-space tree, and the undo
step is often called "un-choose". Python's `itertools` module has `product`, `combinations` and `permutations`
ready-made. In an interview you are asked to write the search yourself, and as soon as a rule cuts branches
away, which is the subject of the next lesson, the ready-made functions cannot follow it.
:::

## Your turn

::: arrange
Build a search that prints every code of two digits out of 1, 2, 3 and 4 in which the second digit is larger
than the first. It is a selection: the call below a digit `d` may only choose digits after `d`.

```python
def rising(last, path):
    if len(path) == 2:
        print(path)
        return
    for d in range(last + 1, 5):
        path.append(d)
        rising(d, path)
        path.pop()

rising(0, [])
```
:::

::: exercise lback01 complete
A search for sequences with a rule between neighbours. The loop is written for you. Fill in the record step,
the rule, and choose, explore, undo.
:::

::: exercise lback02 write
Now a whole search on your own. Decide first what one level of the tree decides, and what a call must know to
tell which choices are allowed.
:::

::: explain
A backtracking search keeps one list `path` for all its calls. It pops its choice after every recursive call,
and it records `path[:]` and not `path` when a path is complete. What goes wrong without the pop, and what goes
wrong without the copy?
---
Without the pop a choice stays in the list after its branch is finished, so the next choice of the loop is
added behind it: the list no longer holds the path from the top of the tree to the running call, and the
results come out too long or wrong. Without the copy every recorded result is the one list object that the
search keeps changing, so all results are equal to each other at every moment and, once every choice has been
undone, all of them are empty. The pop keeps the shared list right for the next branch, and the copy protects
a finished result from the rest of the search.
:::

## How to recognise it

Reach for this pattern when a problem asks for **all** of something that is built from a series of choices:
"list every", "print all", "generate all", "return all possible". The limits are small, about 20 items for
selections and about 10 for orders, because the output itself is that large.

Then ask which shape it is. If the order of the items in a result matters, each level fills a position, with
`used` flags when an item may appear only once. If it does not matter, each call gets a start index, or each
level decides "in or out" for one item.

It is the wrong tool when the problem wants only a number ("how many ways") or only the best result, and the
count is large: listing a million million results to count them is hopeless. Such problems usually repeat the
same smaller question many times, and a table that remembers the answers, the subject of the module on
dynamic programming, does them in a fraction of the time.

Next, in the gym: alg66 (Letter Combinations of a Phone Number) builds sequences from a different menu at
every position, alg62 (Subsets) lists every selection of any size, and alg63 (Permutations) lists every order.
