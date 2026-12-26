+++
id = "hash4"
title = "Start only where a chain starts"
minutes = 35
tier = "core"
requires = ["cost1", "hash1"]
leads_to = ["alg07"]
summary = "Follow linked items from the first item of each chain only, and explain why a loop inside a loop is still O(n)."
+++

**After this lesson you can** follow items that link to a next item without walking any stretch twice: find the
items where a chain starts, walk from those only, and explain why the loop inside the loop still costs O(n).

## Start with a guess

In a relay race each runner carries a baton and hands it to the next one. The dict `next_runner` stores who
hands over to whom. Try the question before you read on. A wrong guess costs nothing, and having tried first
makes the explanation stick.

::: predict
`next_runner` maps each runner to the runner who takes over from them. The program follows the hand-overs from
every runner in the dict and counts its steps. What does it print?

```python
next_runner = {"ann": "bob", "bob": "cy", "cy": "dee", "dee": "eve"}
steps = 0
for first in next_runner:
    runner = first
    while runner in next_runner:
        runner = next_runner[runner]
        steps += 1
print(steps)
```

From ann the walk makes 4 steps, from bob 3, from cy 2 and from dee 1: 10 in all. The `while` loop stops at eve,
who hands over to nobody and so is not a key of the dict. There are only 4 hand-overs, yet the program followed
10, because the walk from bob repeats the end of the walk from ann.
:::

## Links and chains

An item that says which item comes next has a **link** to it. Items joined by links, one after the other, form
a **chain**. Its **start** is the item that no other item links to. Its **end** is the item that links to
nothing.

```text
next_runner = {"cy": "dee", "ann": "bob", "fay": "gus", "bob": "cy"}

    ann -> bob -> cy -> dee              fay -> gus
   start               end              start   end
```

Look at what the dict does not tell you. The links stand in no useful order, and nothing says who runs first.

The problem for this lesson: *list every team in running order.* Each runner takes the baton from at most one
other runner, and no team hands it back to somebody who has already run.

The direct attempt walks from every runner, as the program above did. For one team of n runners it makes
(n − 1) + (n − 2) + ... + 1 steps, which is n(n − 1)/2:

| runners in one team | hand-overs | steps when you walk from every runner |
|---|---|---|
| 5 | 4 | 10 |
| 1 000 | 999 | 499 500 |
| 100 000 | 99 999 | about 5 000 000 000 |

The attempt is not only slow. The walk from bob gives "bob, cy, dee", which is not a team at all. It is the rear
part of one. Both faults have the same cure: do not walk from bob.

## How do I recognise a start?

A start is an item that nobody links to. The dict answers "who comes after bob?" in one step. The question here
runs the other way: "does anybody come **before** bob?" In terms of the dict: is bob one of its **values**?

A dict finds keys, not values. So collect the values in a set, once, and ask the set. That gives three steps:

1. **Collect the successors.** The successor of an item is the item that comes right after it. Put every
   successor into a set.
2. **Skip what is not a start.** An item in that set has somebody before it. The walk from its chain's start
   will come past it.
3. **Walk from the start to the end.** Follow the links for as long as the current item has one.

```python
def teams(next_runner):
    has_previous = set(next_runner.values())    # 1. collect the successors
    result = []
    for first in next_runner:
        if first in has_previous:               # 2. skip what is not a start
            continue
        team = [first]
        runner = first
        while runner in next_runner:            # 3. walk from the start to the end
            runner = next_runner[runner]
            team.append(runner)
        result.append(team)
    return result
```

On the dict of the drawing, `has_previous` is {bob, cy, dee, gus}. One row per round of the `for` loop:

| `first` | in `has_previous`? | the walk | steps |
|---|---|---|---|
| cy | yes, skip | | 0 |
| ann | no, a start | ann, bob, cy, dee | 3 |
| fay | no, a start | fay, gus | 1 |
| bob | yes, skip | | 0 |

Four steps for four hand-overs. Now step through the same program on another race.

::: trace
Watch which runners the `for` loop passes over, and where each walk goes. The view asks whether a runner has
somebody before them, and three times for the next runner of a walk.

```python
next_runner = {"jo": "pat", "al": "jo", "ed": "li", "pat": "su"}
has_previous = set(next_runner.values())
result = []
for first in next_runner:
    if first in has_previous:  #? first in has_previous
        continue
    team = [first]
    runner = first
    while runner in next_runner:
        runner = next_runner[runner]  #? runner
        team.append(runner)
    result.append(team)
print(result)
```

jo came first in the dict and was passed over, because al hands over to jo. One round later the walk from al came
past jo. The two walks made 3 + 1 = 4 steps, one for each entry of the dict.
:::

::: quiz
`next_runner` is a dict with n entries, from each runner to the runner who takes over. A colleague finds the
first runner of every team without building a set. The answers are right. What does the function cost?

```python
def first_runners(next_runner):
    firsts = []
    for runner in next_runner:
        if runner not in next_runner.values():
            firsts.append(runner)
    return firsts
```

- [ ] O(n), because `in` on a dict takes one step on average :: That holds for `runner in next_runner`, which asks about the keys. Look at what stands after `in` here.
- [x] O(n²), because `in` on the values is a scan :: Right. A dict computes where a key is, never where a value is, so each test compares up to n values one by one. `set(next_runner.values())`, built once before the loop, brings it down to O(n).
- [ ] O(n²), because `next_runner.values()` copies all the values each time :: Nothing is copied: `values()` only gives a view of what the dict holds. The cost is in the test that uses the view.
- [ ] O(1), because the function never follows a link :: It does not walk along the chains, but the loop alone visits all n runners.
:::

Now carry out the whole plan yourself. This time the hand-overs stand in two rows: `giver[i]` hands over to
`taker[i]`.

::: hand show=giver,taker,result
The runner in `giver[i]` hands the baton to the runner in `taker[i]`, the cell with the same number. Go through
`giver` from left to right. If a giver also occurs somewhere in `taker`, pass over it. If not, a team starts there:
click that cell of `giver`, then the cell of `giver` that holds the runner who took over, and so on, until the baton
reaches somebody who gives it to nobody. Then go on to the right of the cell where this team started. `result`
collects the teams; the last runner of each team is added for you. Press Done when you have gone through the whole
row.

```python
giver = ["cy", "ann", "hal", "dee", "fay", "bob", "gus"]
taker = ["dee", "bob", "ida", "eve", "gus", "cy", "hal"]
result = []
for k in range(len(giver)):
    if giver[k] in taker:
        continue
    i = k
    while i is not None:
        name, after = giver[i], taker[i]  #! pick giver[i]
        if i == k:
            result.append([])
        result[-1].append(name)
        i = giver.index(after) if after in giver else None
    result[-1].append(after)
```

Seven clicks for seven cells, and no cell was clicked twice. That is the reason why this plan is fast, and the
next section turns it into an argument.
:::

## Why the loop inside the loop is O(n)

A `while` inside a `for` looks like n × n. Count before you believe it.

::: predict
This program follows links between numbers, but only from numbers that nothing links to. `steps` records how many
links were followed in each round of the `for` loop. What does it print?

```python
link = {4: 9, 7: 1, 1: 4, 5: 8}
has_previous = set(link.values())
steps = []
for first in link:
    count = 0
    if first not in has_previous:
        item = first
        while item in link:
            item = link[item]
            count += 1
    steps.append(count)
print(steps, sum(steps))
```

The numbers 9, 1, 4 and 8 have something before them, so 4 and 1 are skipped. From 7 the walk goes to 1, 4 and
9, which is 3 steps. From 5 it goes to 8, which is 1 step. The rounds are very uneven, and the total is 4: the
number of links in the dict.
:::

Do not ask how long the `while` loop can run in **one** round. In a single round it can run through all n links.
Ask how often it runs **over the whole run**:

- Every step of the `while` loop follows one link.
- A link belongs to one chain, and a chain has one start. So exactly one walk comes past that link, once.

With n links, all the walks together make exactly n steps, however unevenly they are spread over the rounds. A
round can be long only because other rounds do nothing. The rest is one pass to build the set and n rounds with
one question each. In all, that is a small constant times n: **O(n)** time. The set holds up to n items: **O(n)**
space.

This way of counting, the total over the whole run and not the worst round times the number of rounds, is called
an **amortised** argument. It is the one that makes `append` on a list cheap. In an interview: "the inner loop
looks nested, but each link is followed once, by the walk from its chain's start, so the total is O(n)."

## What the argument rests on

**At most one item before each item.** Suppose several people all forward their post to the same address, which
forwards it again, and so on. The chains now run into one another. Every one of these people is a start, and
every walk repeats the shared part. Run this. Then double `n`: the first two step counts double as well, and the
third becomes four times as large.

```python run
def count_steps(link):
    has_previous = set(link.values())
    steps = 0
    for first in link:
        if first in has_previous:
            continue
        item = first
        while item in link:
            item = link[item]
            steps += 1
    return steps

n = 1000
people = [f"p{k}" for k in range(n)]
one_chain = dict(zip(people, people[1:]))            # p0 -> p1 -> p2 -> ... -> p999
pairs = dict(zip(people[::2], people[1::2]))         # p0 -> p1, p2 -> p3, ...
first_half, second_half = people[:n // 2], people[n // 2:]
shared = dict(zip(second_half, second_half[1:]))     # one chain p500 -> ... -> p999 ...
for person in first_half:
    shared[person] = second_half[0]                  # ... and 500 people who all forward to p500

for label, link in (("one chain", one_chain), ("pairs", pairs), ("shared end", shared)):
    print(f"{label:10}: {len(link):4} links, {count_steps(link):7} steps")
```

In the first two dicts every link is followed once. In the third, 500 walks each go through the same 499 links:
the start test alone does not help there. The cure is a memory of the kind you know: a dict with the answer for
every item passed so far, so that a walk can stop as soon as it meets an item whose answer is known.

**No ring.** If ann hands over to bob, bob to cy and cy back to ann, then everybody has somebody before them.
Nobody in the ring is a start, so no walk ever begins there. No walk comes in from outside either: that would
give one of the three a second runner before them. So the start test never sends a walk into a ring. The ring is
missing from the answer, and no error says so. (A walk from every item would go round it for ever.) The problems
in this lesson promise that there is no ring. If a problem does not, ask.

::: quiz
This function follows links from every item that nothing links to. For which kind of dict with n links does it
make about n² steps, give or take a constant factor?

```python
def count_steps(link):
    has_previous = set(link.values())
    steps = 0
    for item in link:
        if item not in has_previous:
            while item in link:
                item = link[item]
                steps += 1
    return steps
```

- [ ] All n links form one long chain :: Such a chain has a single start. Count how many rounds of the `for` loop get past the `if`, and add up their steps.
- [ ] The links form one long chain and stand in the dict from the last to the first :: The order of the dict decides in which round the walk happens. Does it change how many walks there are?
- [ ] The links form one ring: the last item links back to the first :: Walk through the first round. Every item of a ring is in `has_previous`, so what does the `if` say?
- [x] Half of the items all link to the first item of a chain made of the other half :: Yes. Those n/2 items are all starts, and each walk goes through the same n/2 links: about n²/4 steps. "One walk from each start" is O(n) only when no two chains share a part.
:::

## Your turn

::: arrange
Build a function that counts the chains in a dict of links. Every chain has exactly one start, so there is no
need to walk at all.

```python
def count_chains(link):
    has_previous = set(link.values())
    chains = 0
    for item in link:
        if item not in has_previous:
            chains += 1
    return chains

print(count_chains({4: 9, 7: 1, 1: 4, 5: 8}))
```
:::

::: exercise lhash07 complete
Pages of a website have moved, some of them several times. The loop over the addresses is given. Fill in the
three steps: collect, skip, walk.
:::

::: exercise lhash08 write
Now the whole plan on your own. Two things to decide first: where a trail may begin, and what to do with a clue
that has no link at all.
:::

::: explain
A function collects every item that some other item links to in a set. Then it loops over all n items and, from
each item that is not in the set, follows the links with a `while` loop to the end of the chain. No two items
link to the same next item. Why is this O(n), although a `while` loop stands inside a `for` loop?
---
Count the steps of the `while` loop over the whole run, not per round. Each step follows one link. Because no two
items link to the same next item, every link lies in one chain with one start, so exactly one walk follows it,
once. All walks together make at most n steps, and the loop over the items adds n more. One round may be long,
but then the other items of that chain are skipped in one step each.
:::

## How to recognise it

- Items that point to a next item, and a question about whole rows of them: the full route, the last stop, the
  best total, how many rows there are.
- A slow solution that walks from every item and keeps finding the rear part of a walk it has already made.

Then ask the question of this lesson: **what does an item look like that has nothing before it?** If a set can
answer that in one step, walk from those items only. The link need not be stored in a dict: it may be implicit,
computed from the value itself.

The plan does not fit when an item can link to several others, or when many items lead into the same one. Then
the items form a network, and a later module on graphs walks those with a set of what has been visited.

Next, in the gym: alg07, Longest Consecutive Sequence. Nobody hands you the links there. Find out first what a
chain is, and then why your nested loop is still O(n), because the interviewer will ask.
