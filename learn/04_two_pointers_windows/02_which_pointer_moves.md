+++
id = "two2"
title = "Two pointers: which one moves, and why it is safe"
minutes = 45
tier = "core"
requires = ["two1"]
leads_to = ["alg11", "alg12", "alg13"]
summary = "Justify every pointer move, handle three values by fixing one and walking the rest, and report each answer once."
+++

**After this lesson you can** justify each pointer move with one sentence of the form "the position I leave
behind cannot be part of a better answer", handle three values at once by fixing one with a loop and running
two pointers on the rest (O(n²) after sorting), and skip equal neighbours so that each answer is reported once.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: quiz
Two lists are sorted from small to large: `a = [4, 10, 15]` and `b = [9, 12, 20]`. You are looking for the
smallest difference between a value of `a` and a value of `b`. You have compared the two first values: 4 and 9
are 5 apart. Which value can you now put aside for good, without losing the closest pair?

- [ ] The 9 :: Look at the next value of `a`: 10 is only 1 away from 9. If the 9 were put aside now, that pair would never be compared.
- [ ] Both. The pair has been compared, so both can go :: That is right when every value has one partner only, as in a mirror check. Here a value can be compared with any value of the other list, and one of these two still has a closer partner to come.
- [x] The 4 :: Yes. Every other value of `b` is larger than 9, so it is even further from 4. The 4 has already met its closest partner.
- [ ] Neither. Any value could still be part of the closest pair :: That leads back to comparing all nine pairs. Use the order: in both lists, every value still to come is larger than the one you have compared. For one of the two values, that makes every partner still to come a worse one.
:::

## A rule that looks right can be wrong

In the last lesson the rule for moving a pointer was given, and you checked why it was safe. In a new problem
you have to find the rule yourself. This is where two-pointer solutions go wrong. The loop is fast because a
pointer never moves back, so one unsafe move loses an answer for good, and nothing raises an error.

The problem from the opening question: *`a` and `b` are sorted and not empty. Return the smallest difference
between a value of `a` and a value of `b`.* Comparing every pair costs len(a) × len(b) steps. The fast plan
puts one pointer into each list, both at the left end. Each round compares the two current values, and then
one pointer moves one step to the right. The open question is which one.

Run this. Its rule is "the pointer on the smaller value moves", and the last line checks the answer against
every pair. Then change `a[i] < b[j]` to `a[i] > b[j]`, so that the pointer on the larger value moves, and run
it again.

```python run
def closest_across(a, b):
    i, j = 0, 0
    best = abs(a[0] - b[0])
    while i < len(a) and j < len(b):
        best = min(best, abs(a[i] - b[j]))
        if a[i] < b[j]:
            i += 1
        else:
            j += 1
    return best

a = [4, 10, 15]
b = [9, 12, 20]
print("two pointers:", closest_across(a, b))
print("every pair:  ", min(abs(x - y) for x in a for y in b))
```

With the second rule the loop still runs without an error, and it answers 5. The closest pair, 10 and 9, is
1 apart, and the loop never compared those two.

## The safety check: who leaves, who is left, why none of them does better

Before you write a line that moves a pointer, answer three questions.

1. **Who leaves?** The position the pointer stands on now. The loop will never look at it again.
2. **Who is left?** Every partner that this position could still get: the positions that the other pointer
   has not passed yet.
3. **Why does none of them do better?** One sentence, and the sorted order must be what makes it true.

If you cannot finish the third sentence, the move is not safe.

Take the closest pair across two lists, at a moment when `a[i]` is smaller than `b[j]`. Who leaves? `a[i]`.
Who is left? `b[j + 1]`, `b[j + 2]` and so on. Why does none of them do better? Each of them is at least as
large as `b[j]`, and `b[j]` already lies above `a[i]`, so each of them is at least as far from `a[i]`.

Now try to send `b[j]` away in the same situation. Who is left for it? `a[i + 1]`, `a[i + 2]` and so on. Why
does none of them do better? There is no reason: `a[i + 1]` could lie right next to `b[j]`. The third sentence
cannot be finished, and that is the rule that failed in the run block.

The loop keeps the two steps of the last lesson: look, then move the one that is finished. Write the reason
for each move next to it.

```python
def closest_across(a, b):
    i, j = 0, 0                                 # one pointer in each list
    best = abs(a[0] - b[0])
    while i < len(a) and j < len(b):
        best = min(best, abs(a[i] - b[j]))      # 1. look at the current pair
        if a[i] < b[j]:
            i += 1      # 2. a[i] leaves: no b still to come is closer to it than b[j]
        else:
            j += 1      # 2. b[j] leaves: no a still to come is closer to it than a[i]
    return best
```

The loop ends when one pointer runs off its list. Then every value of that list has been put aside, so no
pair is left to look at.

These two pointers do not close in from two ends: each walks its own list from left to right. What makes
this a two-pointer solution is not where the pointers start. It is that every look finishes one position, so
no pointer ever moves back.

Here is the loop on `a = [4, 10, 15]` and `b = [9, 12, 20]`, one row per round:

| `i` | `j` | `a[i]` | `b[j]` | difference | who leaves | `best` afterwards |
|---|---|---|---|---|---|---|
| 0 | 0 | 4 | 9 | 5 | 4, the smaller one | 5 |
| 1 | 0 | 10 | 9 | 1 | 9 | 1 |
| 1 | 1 | 10 | 12 | 2 | 10 | 1 |
| 2 | 1 | 15 | 12 | 3 | 12 | 1 |
| 2 | 2 | 15 | 20 | 5 | 15 | 1 |
| 3 | 2 | | | | `a` is used up: stop | 1 |

Five looks for nine pairs. Every look moves one pointer, so two lists need at most len(a) + len(b) − 1 looks:
O(len(a) + len(b)) time and O(1) extra space.

Now step through it on two other lists. Three times the view stops in front of the comparison and asks how it
will turn out. `True` means that the pointer `i` moves.

::: trace
Watch the two markers. Each look sends one of them one step to the right, and neither ever comes back.

```python
a = [2, 9, 14]
b = [5, 6, 13, 21]
i, j = 0, 0
best = abs(a[0] - b[0])
while i < len(a) and j < len(b):
    best = min(best, abs(a[i] - b[j]))
    if a[i] < b[j]:  #? a[i] < b[j]
        i += 1
    else:
        j += 1
print(best)
```

Six looks for twelve pairs. The closest pair, 14 and 13, was reached because neither of the two was sent away
too early: each waited until the other list had caught up with it.
:::

::: quiz
A list is sorted from small to large, `lo` stands on its first position and `hi` on its last. You want the
smallest sum of two values that is at least `need`. The two ends add up to `need` or more, and you have noted
their sum. Which pointer can move now?

- [ ] `lo`, because the pointer on the smaller value is the one that moves :: That was the rule for the closest pair across two lists. A rule belongs to its problem. Ask who would be left for `nums[lo]`: partners smaller than `nums[hi]`. Could one of them give a smaller sum that still reaches `need`?
- [x] `hi`: no partner that is left for it gives a smaller sum :: Right. Who leaves? `nums[hi]`. Who is left for it? Partners that are at least as large as `nums[lo]`. None of them does better: the sum can only stay the same or grow, and the smallest sum is wanted.
- [ ] Both: the sum has been noted, so both ends are finished :: `nums[lo]` is not finished. With a smaller partner than `nums[hi]` its sum goes down, and it may still reach `need`.
- [ ] Neither: a larger sum may still be needed later :: The goal is the smallest sum that reaches `need`. One of the two ends can only produce larger sums from here on. Which one?
:::

::: predict
Each boat carries one or two people, and at most `limit` kilograms. This function returns the number of boats
it needs for everybody. Trace it. What does the program print?

```python
def boats_needed(weights, limit):
    weights = sorted(weights)
    lo, hi = 0, len(weights) - 1
    boats = 0
    while lo <= hi:
        if weights[lo] + weights[hi] <= limit:
            lo += 1          # the lightest person shares this boat
        hi -= 1              # the heaviest person leaves in every round
        boats += 1
    return boats

print(boats_needed([50, 90, 40, 70, 80], 120))
```

Sorted, the weights are 40, 50, 70, 80, 90. Round 1: 40 + 90 is too much, so 90 goes alone. Round 2: 40 + 80
fit. Round 3: 50 + 70 fit. Three boats. The safety check explains the rule. Who leaves? The heaviest person,
in every round. Who is left? Everybody between the pointers. If the heaviest cannot share with the lightest,
no partner does better, so going alone loses nothing. If the two do fit, the lightest person goes along, and
that loses nothing either: anyone who fits next to the heaviest person fits next to everybody else as well,
so no other plan gains from keeping the two apart. Note the `<=`: one person left over at the end is not an
error here, that person still needs a boat.
:::

## Fix one, then two pointers on the rest

Some questions are about three values. *`nums` is in any order. Return the largest sum of three of its values
(at three different positions) that is at most `limit`, or `None` if no three values fit.* Trying every
triple takes n × (n − 1) × (n − 2) / 6 looks, which is O(n³):

| n | triples |
|---|---|
| 100 | 161 700 |
| 1 000 | about 166 000 000 |
| 3 000 | about 4 500 000 000 |

Two pointers handle two values. The third one gets an ordinary loop:

1. **Sort.** O(n log n). Every stretch of a sorted list is sorted too.
2. **Fix one.** A loop takes each position `i` in turn as the leftmost of the three.
3. **Two pointers on the rest.** The other two values come from the stretch to the right of `i`. That
   stretch is sorted, and the question about it is a question about pairs: `lo` starts at `i + 1`, `hi` at
   the last position, and they close in as in the last lesson.

```python
def best_triple_sum(nums, limit):
    nums = sorted(nums)                         # 1. sort (a new list: the caller's stays as it is)
    best = None
    for i in range(len(nums) - 2):              # 2. fix one: the leftmost of the three
        lo, hi = i + 1, len(nums) - 1           # 3. two pointers on the rest
        while lo < hi:
            s = nums[i] + nums[lo] + nums[hi]
            if s > limit:
                hi -= 1                         # nums[hi] leaves: too much with every partner left
            else:
                if best is None or s > best:
                    best = s
                lo += 1                         # nums[lo] leaves: nums[hi] was its largest partner
    return best
```

Two details. `lo` starts at `i + 1` and not at 0: every triple has exactly one leftmost position, and it
belongs to the round in which `i` stands there. The positions to the left of `i` had their own rounds
earlier. And the loop over `i` stops two positions before the end, because the last two positions cannot be
the leftmost of three.

Inside one round, `nums[i]` is a fixed number that is added to every sum, so the safety check is the one for
pairs. Here are the rounds on `[9, 1, 6, 3, 4]` with `limit = 15`. Sorted, the list is `[1, 3, 4, 6, 9]`.

| `i` | `lo` | `hi` | sum of the three | decision | `best` afterwards |
|---|---|---|---|---|---|
| 0 | 1 | 4 | 1 + 3 + 9 = 13 | fits: `lo` moves | 13 |
| 0 | 2 | 4 | 1 + 4 + 9 = 14 | fits: `lo` moves | 14 |
| 0 | 3 | 4 | 1 + 6 + 9 = 16 | too much: `hi` moves | 14 |
| 1 | 2 | 4 | 3 + 4 + 9 = 16 | too much: `hi` moves | 14 |
| 1 | 2 | 3 | 3 + 4 + 6 = 13 | fits: `lo` moves | 14 |
| 2 | 3 | 4 | 4 + 6 + 9 = 19 | too much: `hi` moves | 14 |

Six looks for ten triples. Step through it on another list. The view stops each time a new position is fixed
and asks where the two pointers start.

::: trace span=nums[lo..hi]
The marker `i` moves one step per round of the outer loop. The shaded stretch is always to its right.

```python
nums = [2, 3, 5, 7, 10]
limit = 16
best = None
for i in range(len(nums) - 2):
    lo, hi = i + 1, len(nums) - 1  #? (lo, hi)
    while lo < hi:
        s = nums[i] + nums[lo] + nums[hi]
        if s > limit:
            hi -= 1
        else:
            if best is None or s > best:
                best = s
            lo += 1
print(best)
```

Every round started with the whole stretch to the right of `i` shaded, and that stretch was one position
shorter each time. The values to the left of `i` were never touched again.
:::

**What it costs.** The loop over `i` runs about n times, and each round is one walk of at most n steps:
O(n²). The sort costs O(n log n), which is less, so the total is **O(n²)**. This time the walks cost more
than the sort. Extra memory is O(n) for the sorted copy, or O(1) if you are allowed to sort the caller's list
in place. For n = 3 000 that is about 4.5 million looks, where trying every triple needs 4.5 billion.

::: quiz
A function sorts a list of n numbers. Then a loop takes every position `i` in turn, and inside that loop two
pointers close in on each other over the positions to the right of `i`. What is the time complexity of the
whole function?

- [ ] O(n log n): the sort costs the most, as always when you sort first :: The sort costs the most when one pass follows it. Here n walks follow it. Add up their steps and compare the total with n log n.
- [ ] O(n³): three values need three nested loops :: The two pointers together make one walk of at most n steps for each `i`. They are one loop, not two nested ones.
- [x] O(n²): n walks of at most n steps each :: Right. The sort adds O(n log n), which is smaller than n² and disappears next to it.
- [ ] O(n² log n): the cost of the sort times the cost of the loops :: Costs multiply when one piece of work is repeated inside another. The sort runs once, before the loops, so its cost is added.
:::

## Each answer once: skip equal neighbours

Sorted data may hold equal values, and then the same answer turns up more than once. *Return the values that
occur in both of two sorted lists, each value once.* On `a = [2, 2, 5]` and `b = [2, 2, 7]`, a loop that
moves both pointers after a match reports the 2 twice.

Sorting has already done most of the work: in sorted data, all copies of a value are neighbours. So after
you have used a value, step past its copies.

```python
def common_values(a, b):
    out = []
    i, j = 0, 0
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            i += 1                              # a[i] leaves: every b still to come is larger
        elif a[i] > b[j]:
            j += 1                              # b[j] leaves, for the same reason
        else:
            out.append(a[i])                    # a match: report it
            i += 1
            j += 1
            while i < len(a) and a[i] == a[i - 1]:
                i += 1                          # skip the copies of the value that was used
    return out
```

Three things about the inner `while`:

- It compares with the **left** neighbour, `a[i - 1]`. That is the position that was used a moment ago.
- It tests `i < len(a)` first, so the skip cannot run off the end of the list.
- It only moves `i` forwards, so the whole function is still O(len(a) + len(b)), although one `while`
  stands inside another.

Skipping in `a` is enough here. Once every copy of the value has left `a`, the copies that remain in `b` are
smaller than `a[i]`, and they leave one by one without a match.

A loop that fixes one position needs the same care, one level up. If the value at `i` is the same as the
value at `i - 1`, the round would find the answers of the round before a second time, so it is skipped:

```python
for i in range(len(nums) - 2):
    if i > 0 and nums[i] == nums[i - 1]:
        continue                    # the same fixed value as in the round before: the same answers
    ...                             # two pointers on the rest
```

Keep the first copy and skip the later ones, never the other way round. The first copy still has every other
copy to its right, so an answer that needs the value twice is still found.

You could also collect the answers in a set and let the set drop the repeats. That works. It costs extra
memory, and in an interview it leaves the question "where do the repeats come from?" unanswered. Skipping
neighbours shows that you know.

::: predict
Both lists are sorted and hold equal values. What does the program print?

```python
def common_values(a, b):
    out = []
    i, j = 0, 0
    while i < len(a) and j < len(b):
        if a[i] < b[j]:
            i += 1
        elif a[i] > b[j]:
            j += 1
        else:
            out.append(a[i])
            i += 1
            j += 1
            while i < len(a) and a[i] == a[i - 1]:
                i += 1
    return out

print(common_values([1, 3, 3, 3, 6, 8], [3, 3, 4, 6, 6, 9]))
```

The first 3 of `a` meets the first 3 of `b`: a match. Then `i` steps past the other two 3s and lands on 6.
The second 3 of `b` is smaller than 6 and leaves without a match, and so does the 4. Then 6 meets 6. If you
wrote `[3, 3, 6]`, you matched the second pair of 3s as well: the inner `while` is there to prevent that.
:::

::: quiz
`nums` is sorted and may hold equal values. A loop fixes each position `i` in turn and searches the positions
to the right of `i` for partners. Every distinct answer must be reported once, so the loop should run one
round for each distinct value of `nums[i]`. Which first line of the loop body does that without losing an
answer?

- [ ] `if nums[i] == nums[i - 1]: continue` :: Look at the first round. At `i = 0` this reads `nums[-1]`, which is the last item of the list. On `[2, 2, 2]` the first round is skipped, and so is every round after it.
- [ ] `if i + 1 < len(nums) and nums[i] == nums[i + 1]: continue` :: This keeps the last copy of each value and skips the earlier ones. The last copy has no other copy to its right, so an answer that uses the value twice, such as 1, 1, 5 from `[1, 1, 5]`, is never found.
- [ ] `if nums[i] in nums[:i]: continue` :: The result is right, but look at the cost: the slice copies up to n items and `in` scans them, in every round. In sorted data an equal value, if there is one, is the left neighbour, so one comparison is enough.
- [x] `if i > 0 and nums[i] == nums[i - 1]: continue` :: Right. The first copy of each value gets its round, and all the other copies lie to its right, where the search for partners can use them.
:::

::: note Coming from Java or C++
`sorted(nums)` returns a new list and leaves the caller's list as it was. `nums.sort()` sorts in place, as
`Arrays.sort` and `std::sort` do, and returns `None`. Python has no `do ... while`, so "move, then skip the
copies" is a move followed by a plain `while`. And a group of values is returned as a list such as
`[a, b, c]` or as a tuple `(a, b, c)`. Only the tuple can be put into a set, because a list can change.
:::

## Your turn

::: arrange
Two sorted lists, with no value twice in the same list. The program prints how many values occur in both.
Decide which pointer moves in which case.

```python
a, b = [1, 4, 6, 9], [2, 4, 9, 12]
i, j, both = 0, 0, 0
while i < len(a) and j < len(b):
    if a[i] == b[j]:
        both += 1
    if a[i] <= b[j]:
        i += 1
    else:
        j += 1
print(both)
```
:::

::: exercise ltwo03 complete
Two pointers that walk one list in the same direction, with a skip for equal values. The loop is written for
you. Fill in the two moves, each after its safety check, and the skip.
:::

::: exercise ltwo04 write
Now three values on your own: sort, fix one, two pointers on the rest. Decide first which of the three to
fix, so that the question about the other two is one that a look at two ends can settle.
:::

::: explain
Two sorted lists are searched for the pair of values, one from each list, that are closest together. The loop
compares `a[i]` with `b[j]`. Why is it safe to move the pointer that stands on the smaller value? And why is
it not safe to move the other one?
---
Say `a[i]` is the smaller one. Every value of `b` that is still to come is at least as large as `b[j]`, so
it is at least as far from `a[i]`: `a[i]` has met its closest partner, and leaving it loses nothing. `b[j]`
may still have a closer partner, because the next values of `a` can lie anywhere, even right next to `b[j]`.
Moving past `b[j]` would skip that pair, and the loop never comes back.
:::

## How to recognise it

Think "fix one, then two pointers" when a question is about three values together (a sum of three, three
lengths) and n is a few thousand at most: O(n²) is fine for that size, O(n³) is not. Think "one pointer in
each list" when two inputs are sorted and the question compares a value of one with a value of the other.
The words "distinct", "each once" and "no duplicates" next to sorted data mean: skip equal neighbours.

When the data is not sorted and the question is about the best pair of positions, try the safety check
anyway. Sometimes the thing that is measured makes one of the two ends finished, with no sorted order at all.
If you cannot finish the third sentence for either pointer, two pointers are the wrong tool.

It does not apply to groups of unknown size, such as "some of the values add up to `target`": there is no
fixed number of positions to put pointers on.

Next, use it under the clock in the gym. alg11 combines everything in this lesson: sort, fix one, two
pointers, skip equal neighbours. In alg12 the data is not sorted, and the work is to find the sentence for
"why does none of them do better?" yourself. alg13 is hard: do it after alg12.
