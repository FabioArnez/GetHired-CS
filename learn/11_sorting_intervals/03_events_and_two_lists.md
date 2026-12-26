+++
id = "intv2"
title = "Intervals: count what is open, and walk two lists"
minutes = 45
tier = "core"
requires = ["intv1", "two1"]
leads_to = ["alg52", "alg53", "alg82"]
summary = "Turn intervals into start and end events with a running count for 'how many at once?', and walk two sorted lists of intervals with two pointers."
+++

**After this lesson you can** answer "how much is going on at the same moment?" by turning every interval
into a start event and an end event and keeping a running count, decide in which order two events at the same
moment must be handled, and compare two sorted lists of intervals in one walk with two pointers.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
An elevator goes up from the ground floor. Each ride is `[board, leave, people]`: a group that gets in at one
floor and out at a higher one. The program makes two entries for every ride, sorts the entries, and adds them
up one after the other. What does it print?

```python
rides = [[1, 5, 4], [5, 8, 3]]
events = []
for board, leave, people in rides:
    events.append((board, people))
    events.append((leave, -people))
events.sort()
load = 0
loads = []
for floor, change in events:
    load += change
    loads.append(load)
print(loads)
```

The four entries are `(1, 4)`, `(5, -4)`, `(5, 3)` and `(8, -3)`, in that order: Python compares tuples by
their first elements, and where those are equal by the second ones, and -4 is smaller than 3. So at floor 5
the four people get out before the three get in. If you answered `[4, 7, 3, 0]`, you let the three in first,
and for a moment the elevator held seven people, which it never did. The order of two entries at the same floor
is what the first half of this lesson turns on.
:::

## "How many at once?" needs a count

The sweep of the last lesson answers "is anything going on at this moment?". Many questions ask how much is
going on: how many people are in the elevator, how many machines draw power, how many guards are on duty. The
furthest end so far cannot tell. It knows that a group goes on, not how many intervals are running inside it.

The problem of this half of the lesson: *An elevator goes up from the ground floor. `rides` lists the groups that
use it, each as `[board, leave, people]`. The elevator may carry at most `limit` people. Is the limit ever
exceeded?* People who leave at a floor get out before the people who board there get in.

The obvious way goes through the floors one by one and adds up, at each floor, the groups that are in the
elevator: floors times groups. That works for a building. With times in seconds in place of floors it is the
ticking of the last lesson again: the work grows with the length of the intervals.

Now look at what the load does. The last line of the drawing is the number of people in the elevator after each
stop at which that number changes:

```text
floor       1  2  3  4  5  6  7  8  9
3 people       |-----------|
2 people    |--------|
4 people             |--------------|
2 people                   |-----|
load        2  5     7     6     4  0
```

The load changes only at a floor where somebody gets in or out. Between two such floors it stays what it was.
So forget the intervals and keep only the moments of change. Each of them is an **event**: a position, and by
how much the count changes there.

1. **Two events per interval.** A start event that adds, and an end event that takes away:
   `(board, +people)` and `(leave, -people)`.
2. **Sort the events** by position.
3. **Walk the events with a running count.** Add each change to the count.
4. **Ask your question after each change.** Here: is the load above the limit?

```python
def over_limit(rides, limit):
    events = []
    for board, leave, people in rides:
        events.append((board, people))       # 1. a start event adds
        events.append((leave, -people))      #    and an end event takes away
    events.sort()                            # 2. sort the events
    load = 0
    for floor, change in events:             # 3. walk them with a running count
        load += change
        if load > limit:                     # 4. ask after each change
            return True
    return False
```

Here are the four rides of the drawing, `[[2, 6, 3], [1, 4, 2], [4, 9, 4], [6, 8, 2]]`, as sorted events:

| event | what happens | `load` afterward |
|---|---|---|
| `(1, 2)` | 2 people board | 2 |
| `(2, 3)` | 3 board | 5 |
| `(4, -2)` | 2 leave | 3 |
| `(4, 4)` | 4 board | 7 |
| `(6, -3)` | 3 leave | 4 |
| `(6, 2)` | 2 board | 6 |
| `(8, -2)` | 2 leave | 4 |
| `(9, -4)` | 4 leave | 0 |

With `limit = 7` the function walks through all eight events and returns `False`. With `limit = 6` it returns
`True` at the fourth event. The count ends at 0, as it must: everybody who got in got out.

Step through it on three other rides. Watch the list of events change its order when it is sorted, and say
what the load will be after each of the first three events.

::: trace
Each ride becomes two rows of `events`. After the sort, the rides are no longer needed: the walk reads the
events from top to bottom and nothing else.

```python
rides = [[1, 6, 4], [3, 8, 3], [6, 9, 5]]
limit = 8
events = []
for board, leave, people in rides:
    events.append((board, people))
    events.append((leave, -people))
events.sort()
load = 0
over = False
for floor, change in events:
    load += change  #? load
    if load > limit:
        over = True
print(over)
```

At floor 6 two things happened: four people left and five boarded. The sort had put `(6, -4)` before `(6, 5)`,
so the load went from 7 down to 3 and then up to 8, which is exactly the limit and not above it. In the other
order it would have gone from 7 up to 12.
:::

## Two events at the same moment: decide the order

At floor 6 of that walk the order of two events decided the answer. The plain `sort()` got it right, and it
is worth seeing why. Tuples are compared element by element, so where two positions are equal the smaller
change comes first, and a negative change is smaller than a positive one: **ends before starts**.

That is the right order whenever an interval is over at its end, as in the last lesson: the people who get
out at floor 6 are no longer in the elevator when the others get in, and a meeting that ends at 10 has left the
room for the meeting that starts at 10.

It is the wrong order when both ends count as part of the interval. *A library lends tablets for whole days:
a loan `[3, 5]` takes a tablet on day 3 and brings it back at the end of day 5.* The loans `[3, 5]` and
`[5, 8]` both need a tablet on day 5. With ends before starts the count goes 1, 0, 1, 0 and never shows the
two tablets of day 5. Here a start has to come before an end on the same day, and there are two ways to say
so:

- Sort with a key that puts the larger change first where positions are equal:
  `events.sort(key=lambda e: (e[0], -e[1]))`.
- Or put the end event where the interval is really over. A tablet that comes back at the end of day 5 is
  free again on day 6, so the end event is `(end + 1, -1)`, and the plain sort is right again. This works when
  the positions are whole numbers.

| the statement says | at the same position | with events `(position, change)` |
|---|---|---|
| an interval is over at its end | ends first | plain `events.sort()` |
| both ends belong to the interval | starts first | the key `(e[0], -e[1])`, or an end event at `end + 1` |

Whichever it is, make the choice yourself. The classic bug leaves it to chance:

::: predict
This version sorts the events by floor only. The two calls describe the same two rides, listed in a different
order: 4 people from floor 1 to floor 5, and 3 people from floor 5 to floor 8. The limit is 6. What does the
program print?

```python
def over_limit(rides, limit):
    events = []
    for board, leave, people in rides:
        events.append((board, people))
        events.append((leave, -people))
    events.sort(key=lambda e: e[0])
    load = 0
    for floor, change in events:
        load += change
        if load > limit:
            return True
    return False

print(over_limit([[1, 5, 4], [5, 8, 3]], 6), over_limit([[5, 8, 3], [1, 5, 4]], 6))
```

Python's sort is stable: events with equal keys stay in the order in which they were appended. In the first
call `(5, -4)` was appended before `(5, 3)`, so the four people leave first and the load never passes 4. In
the second call `(5, 3)` was appended first: the load goes to 4 + 3 = 7, and the function reports an elevator that
was never too full. An answer that depends on the order of the input is a bug that most tests miss, because
most test data has no two events at the same position.
:::

::: quiz
A hotel booking is `[first_night, last_night]`, and both nights are included. This code is meant to follow
the number of rooms in use. For the bookings `[3, 5]` and `[5, 8]` the running count goes 1, 0, 1, 0, although
both guests need a room on night 5. Which change repairs it?

```python
events = []
for first_night, last_night in bookings:
    events.append((first_night, 1))
    events.append((last_night, -1))
events.sort()
count = 0
for night, change in events:
    count += change
```

- [ ] Append the end event of each booking before its start event :: `sort()` puts the events in order whatever the order of the appends. Two events on the same night are ordered by their changes, and -1 still comes before 1.
- [x] Make the end event `(last_night + 1, -1)` :: Right. A guest who stays on night 5 frees the room for night 6. With the end event on night 6 the count goes 1, 2, 1, 0, and the plain sort needs no special rule for ties.
- [ ] Sort the events from the last night to the first, with `events.sort(reverse=True)` :: That does put 1 before -1 on night 5, but it also walks the nights backward: the first event is then a guest leaving, and the count starts at -1.
- [ ] Nothing: 1, 0, 1, 0 is right, because the first guest leaves before the second arrives :: That would be so if a booking were over at its last number. This statement says that both nights are included, so on night 5 two rooms are in use.
:::

**What it costs.** n intervals make 2n events. Sorting them is O(n log n), the walk is O(n), and the list of
events takes O(n) memory. As with the sweep, nothing depends on how long the intervals are.

The lesson on heap techniques described another way to follow what is open: sort the intervals by start and
keep the end times of the running ones in a min-heap. Events need no heap, because every end is known before
the walk begins and can be sorted together with the starts.

## Two tidy lists: walk both with two pointers

The second half of the lesson has two lists of intervals in place of one. Each list is tidy, as the opening
hours in the last lesson were: sorted by start, and inside the list no two intervals overlap. As before, an
interval is over at its end, so intervals that only touch do not overlap.

*`a` and `b` are the timetables of two courses: the lessons of each course as a tidy list. Can a student take
both courses, or do two of the lessons clash?*

```text
hour  1  2  3  4  5  6  7  8  9  10 11 12 13
a     |--------|              |-----|
b              |-----|  |--|     |--------|
```

The plain way tests every lesson of `a` against every lesson of `b`: m × n tests for lists of m and n lessons,
and the order of the lists is not used at all. The fast way is a walk with two pointers, as in the lesson on
two pointers, but here both start on the left: `i` is a position in `a`, `j` a position in `b`, and `a[i]` and
`b[j]` are the two **current** intervals.

1. **Look at the two current intervals.** Do they overlap? That is the test of the last lesson: each starts
   before the other ends.
2. **Drop the one that ends first.** Move its pointer one step on. The other pointer stays.
3. **Stop when a list runs out.**

```python
def timetables_clash(a, b):
    i = j = 0
    while i < len(a) and j < len(b):                   # 3. stop when a list runs out
        if a[i][0] < b[j][1] and b[j][0] < a[i][1]:    # 1. look at the two current intervals
            return True
        if a[i][1] <= b[j][1]:                         # 2. drop the one that ends first
            i += 1
        else:
            j += 1
    return False
```

Why is it safe to drop the interval that ends first? Say it is `a[i]`. Then `b[j]` ends at the same moment or
later. Every later interval of `b` starts when `b[j]` is over, because `b` is tidy. So every later interval
of `b` starts when `a[i]` is over as well: nothing that is still to come can overlap `a[i]`. It is finished.
`b[j]` is not finished: it ends later, and it may reach into the next interval of `a`. This is the rule of the
lesson on two pointers again: move the pointer whose position is finished.

On the two timetables of the drawing, `a = [[1, 4], [9, 11]]` and `b = [[4, 6], [7, 8], [10, 13]]`:

| `a[i]` | `b[j]` | overlap? | dropped |
|---|---|---|---|
| `[1, 4]` | `[4, 6]` | no, they only touch | `[1, 4]`: it ends first |
| `[9, 11]` | `[4, 6]` | no | `[4, 6]` |
| `[9, 11]` | `[7, 8]` | no | `[7, 8]` |
| `[9, 11]` | `[10, 13]` | yes: return `True` | |

Four looks, where testing every pair could take six. Now walk two other timetables yourself.

::: hand show=a,b intervals=a,b mark=a[i] mark=b[j]
The bars are the lessons of two courses, `a` and `b`. Each list is sorted by start, and inside a list no two
lessons overlap. Find out whether a lesson of `a` clashes with a lesson of `b`. The markers `i` and `j` show
the current lesson of each list, at first the top bar of each. Look at the two current lessons. If they
overlap, the clash is found: press Done. Lessons that only touch, one ending exactly when the other starts,
do not overlap. If they do not overlap, click the one of the two that ends first: it is dropped, and its
marker moves to the next bar of its list. Go on like this, and press Done as well if a list runs out.

```python
a = [[1, 3], [6, 8], [9, 10], [13, 16]]
b = [[3, 5], [10, 12], [15, 18]]
i = j = 0
clash = False
while i < len(a) and j < len(b) and not clash:
    if a[i][0] < b[j][1] and b[j][0] < a[i][1]:
        clash = True
    elif a[i][1] <= b[j][1]:
        i += 1  #! pick a[i]
    else:
        j += 1  #! pick b[j]
```

Five bars were dropped before `[13, 16]` met `[15, 18]`. Twice in a row the dropped bar was in `a`: `[10, 12]`
stayed current in `b` while two lessons of `a` went past it. Seven lessons make twelve pairs, and you looked
at six of them.
:::

Many questions about two tidy lists do not stop at the first overlap: they go on to count the overlapping
pairs, for example. Then the walk deals with the current pair and goes on, and the rule for going on is the
same: drop the one that ends first.

::: quiz
Two lists of intervals are each sorted by start, and inside a list no two intervals overlap. A program counts
the pairs, one interval from each list, that overlap. It has reached `a[i] = [1, 10]` and `b[j] = [3, 4]`,
found that they overlap, and counted the pair. Which pointer must move on now?

- [ ] `i`, because `a[i]` started first :: `[1, 10]` is still running at 4. If the next interval of `b` is `[6, 7]`, that pair overlaps as well, and the program would never look at it.
- [x] `j`, because `b[j]` ends first :: Right. Every later interval of `a` starts at 10 or later, when `[3, 4]` is long over, so `b[j]` has met every partner it can have. `a[i]` runs on until 10 and may overlap the next intervals of `b`.
- [ ] Both: the pair has been counted, so both intervals are done :: The pair is done, but an interval can belong to several pairs. `[1, 10]` can also overlap a `[6, 7]` further down in `b`.
- [ ] Either one: the count comes out the same :: Try it with `a = [[1, 10]]` and `b = [[3, 4], [6, 7]]`. Moving `j` finds two pairs. Moving `i` ends the walk after one.
:::

**What it costs.** Every round moves one pointer one step, and no pointer ever moves back, so there are at
most m + n rounds: O(m + n) time and O(1) extra space. Nothing is sorted, because the lists arrive in order.

The same walk matches up any two sorted lists. If each list holds `(index, value)` pairs sorted by index,
compare the two current indexes: equal indexes are a match, and otherwise the smaller index has no partner
left in the other list, so its pointer moves on.

::: note The name you will hear
Interviewers call the walk over sorted events a **sweep line**: picture a vertical line that moves from left
to right over the drawing of the intervals and stops wherever an interval starts or ends. The running count
is the number of intervals that the line is crossing at that moment.
:::

## Your turn

::: arrange
Two tidy lists of intervals. Build the program that counts the pairs, one interval from each list, that
overlap. It looks at the two current intervals, counts them if they overlap, and then drops the one that ends
first.

```python
a = [[1, 4], [6, 9], [10, 12]]
b = [[2, 7], [8, 11]]
i = j = clashes = 0
while i < len(a) and j < len(b):
    if a[i][0] < b[j][1] and b[j][0] < a[i][1]:
        clashes += 1
    if a[i][1] <= b[j][1]:
        i += 1
    else:
        j += 1
print(clashes)
```
:::

::: exercise lintv03 complete
Events again, with a question about lengths of time: for how long are at least two guards on duty? The two
loops are written for you. Fill in the two events of a shift, and what the walk does at each event.
:::

::: exercise lintv04 write
Now a walk over two tidy lists on your own. Decide first what you need to know about the two current slots,
and which of them can be dropped when they do not give you the answer.
:::

::: explain
Two lists of intervals are each sorted by start, and inside a list no two intervals overlap. A walk with two
pointers deals with the two current intervals and then drops the one that ends first. Why can no interval
that is still to come overlap the dropped one? And why would it be a mistake to drop both intervals after a
pair that overlaps?
---
Say `a[i]` ends first. Every later interval of `b` starts when `b[j]` is over, and `b[j]` ends no earlier
than `a[i]`, so all of them start when `a[i]` is over as well: it cannot overlap anything that is still to
come. The other interval ends later and may reach into the next interval of the first list. With
`a = [[1, 10]]` and `b = [[3, 4], [6, 7]]`, dropping both after the first pair would lose the overlap of
`[1, 10]` and `[6, 7]`.
:::

## How to recognize it

Think **events and a running count** when a problem about intervals asks how much is going on at the same
moment: "how many at once", "at the same time", "enough rooms", "capacity", "limit", "is it ever above".
Before you write the sort, find out what the statement says about an interval that ends exactly where another
starts, and say aloud which of the two events you handle first.

Think **two pointers over two lists** when the input is two lists of intervals that are each sorted and free
of overlaps, and the question is about both together: "clash", "common", "both free", "shared". The plan in
one sentence: "I compare the two current intervals and move past the one that ends first, so it is O(m + n)."

Neither is needed when the question is only whether anything is going on, or how long: that is the sweep of
the last lesson, which carries one number and no count. And the walk over two lists relies on each list being
tidy. If a list may overlap itself, an interval that the walk has dropped could still be reached by a later
interval, so run the sweep of the last lesson over that list first.

Next, use them under the clock in the gym: alg52 (Meeting Rooms II) asks for the largest count that is ever
reached, alg53 (Interval List Intersections) for everything that two tidy lists have in common, and alg82 (Dot
Product of Sparse Vectors) stores a long vector by the positions of its few non-zero entries and has to match
two such vectors up.
