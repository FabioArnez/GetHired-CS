+++
id = "stk2"
title = "A stack kept in order: the next greater value"
minutes = 45
tier = "core"
requires = ["stk1", "cost1"]
leads_to = ["alg22"]
summary = "Find, for every item, the nearest larger or smaller item on one side in O(n), with a stack of items that wait."
+++

**After this lesson you can** answer "for every item, which is the next (or the previous) item that is larger
(or smaller)?" in O(n), with a stack of the items that still wait for their answer, and explain why the loop
inside the loop costs O(n) in total.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
Read this program and work out the list it prints.

```python
nums = [6, 2, 5, 3, 7, 1]
answer = []
for i in range(len(nums)):
    found = None
    for j in range(i + 1, len(nums)):
        if nums[j] > nums[i]:
            found = nums[j]
            break
    answer.append(found)
print(answer)
```

For each position, the inner loop walks to the right and stops at the first value that is larger. For 6 that
is 7. For 2 it is 5: the first larger value, not the largest one, so 7 does not come into it. For 5 and for 3
it is 7. Nothing larger comes after 7, and nothing at all comes after 1, so both keep `None`. This value is
called the **next greater** value of an item.
:::

## The slow way: every item searches for itself

That program is correct. Its cost is the problem. Each item scans to the right until it meets a larger value.
When the values only fall, as in 9, 8, 7, ..., no scan ever meets one, so every scan runs to the end of the
list: (n - 1) + (n - 2) + ... + 1 comparisons, which is about n²/2.

| n | comparisons when the values only fall |
|---|---|
| 1 000 | about 500 000 |
| 100 000 | about 5 000 000 000 |

Run both versions on a falling list. The second function is the subject of this lesson. Then change `3000` to
`6000` and run again: the slow one takes about four times as long, the fast one about twice.

```python run
import time

def next_greater_slow(nums):
    answer = []
    for i in range(len(nums)):
        found = None
        for j in range(i + 1, len(nums)):
            if nums[j] > nums[i]:
                found = nums[j]
                break
        answer.append(found)
    return answer

def next_greater(nums):
    answer = [None] * len(nums)
    stack = []
    for j, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            answer[stack.pop()] = x
        stack.append(j)
    return answer

nums = list(range(3000, 0, -1))   # 3000, 2999, ..., 1: the worst case for the slow version
for f in (next_greater_slow, next_greater):
    start = time.perf_counter()
    f(nums)
    print(f"{f.__name__}: {(time.perf_counter() - start) * 1000:.2f} ms")
```

## The idea: let the items wait

Turn the question round. In the slow version every item goes looking for its answer. Let every item **wait**
where it is, and let each new value announce itself to the ones that wait: "I am the next greater value of
every one of you that is smaller than me."

Here is `[6, 2, 5, 3, 7, 1]` again, one row per arrival:

```text
arrives    waiting before    it answers            waiting afterwards
   6       nobody            nobody                6
   2       6                 nobody                6 2
   5       6 2               2                     6 5
   3       6 5               nobody                6 5 3
   7       6 5 3             3, then 5, then 6     7
   1       7                 nobody                7 1

At the end 7 and 1 still wait. Nothing larger came after them.
```

Two things to notice.

**One arrival can answer several items.** The 7 answered three at once.

**The waiting values never rise.** Read any "waiting" column from left to right: 6 5 3, never 5 6. Here is
why. When a value x arrives, every waiting value smaller than x gets its answer and leaves. So whatever stays
is at least as large as x, and x joins behind it. The most recent arrival is therefore never larger than any
other value that waits.

That second fact is what makes this fast. If x is not larger than the most recent waiting value, it is not
larger than any of the others, and there is nothing more to check. Only the most recent one ever needs a
look, and if it leaves, the one before it is next. Most recent first: the waiting room is a stack.

Interviewers call this a **monotonic stack**. "Monotonic" means that its values only ever go one way: here
they never rise from the bottom to the top.

The steps:

1. **Walk the input once.** One loop, left to right.
2. **Answer the waiting items.** While the top of the stack is smaller than the current item: pop it. The
   current item is its answer.
3. **Then wait yourself.** Push the current item.
4. **What is left has no answer.** Whatever is on the stack at the end never met a larger value.

```python
def next_greater(nums):
    answer = [None] * len(nums)                 # 4. whoever is never answered keeps None
    stack = []                                  # positions that still wait for a larger value
    for j, x in enumerate(nums):                # 1. walk the input once
        while stack and nums[stack[-1]] < x:    # 2. answer the waiting items
            i = stack.pop()
            answer[i] = x
        stack.append(j)                         # 3. then wait yourself
    return answer
```

**The stack holds positions, not values.** A position is worth more than a value. `nums[i]` gives the value
back. The position says where in `answer` to write. And when the answer arrives at position `j`, the
difference `j - i` says how far away it was, which some problems ask for in place of the value.

The same list once more, as the code sees it:

| `j` | `x` | positions popped (each gets the answer `x`) | `stack` afterwards | the values that wait |
|---|---|---|---|---|
| 0 | 6 | | [0] | 6 |
| 1 | 2 | | [0, 1] | 6 2 |
| 2 | 5 | 1 | [0, 2] | 6 5 |
| 3 | 3 | | [0, 2, 3] | 6 5 3 |
| 4 | 7 | 3, 2, 0 | [4] | 7 |
| 5 | 1 | | [4, 5] | 7 1 |

The result is `[7, 5, 7, 7, None, None]`. Positions 4 and 5 are still on the stack at the end.

Now step through it on another list. The view stops before each of the first pops and asks which position is
about to get its answer, and before each of the first pushes it asks what the stack will hold.

::: trace stack=stack
The stack holds positions. Read the values at those positions from the bottom to the top: they never rise.

```python
nums = [3, 8, 4, 1, 5, 9]
answer = [None] * len(nums)
stack = []
for j, x in enumerate(nums):
    while stack and nums[stack[-1]] < x:
        i = stack.pop()  #? i
        answer[i] = x
    stack.append(j)  #? stack
print(answer)
```

The 5 answered two waiting items and then stopped at the 8. The 9 cleared the stack. Every position went onto
the stack once, and no position came off it more than once.
:::

::: quiz
A stack holds the values that still wait for a larger value. From the bottom to the top it holds 9, 6, 4. The
value 7 arrives. What does the stack hold after this code has run with `x = 7`?

```python
while stack and stack[-1] < x:
    stack.pop()
stack.append(x)
```

- [ ] 9, 6, 4, 7 :: The loop runs before the push. Is the top, 4, smaller than 7?
- [ ] 9, 6, 7 :: That is what an `if` would do. A `while` tests the new top again after each pop, and 6 is smaller than 7 as well.
- [x] 9, 7 :: Right. 4 and 6 are popped, because 7 is their next greater value. The loop stops at 9, which is not smaller than 7 and goes on waiting.
- [ ] 7 :: The loop stops as soon as the top is not smaller than `x`. The 9 stays.
:::

::: quiz
This function has finished its loop, and some positions are still on the stack. What is true of them?

```python
def next_greater(nums):
    answer = [None] * len(nums)
    stack = []
    for j, x in enumerate(nums):
        while stack and nums[stack[-1]] < x:
            answer[stack.pop()] = x
        stack.append(j)
    return answer
```

- [ ] Nothing should be left: a stack that is not empty at the end means the input was wrong :: That is the rule for matching brackets, where every opener needs a closer. Here an item may wait for ever, and that is an answer too.
- [ ] They are the positions of the largest values in the list :: Try `[7, 1]`: both positions are left, and 1 is not large. Ask what the two have in common.
- [x] No larger value comes after them, so `None` is the right answer for them :: Right. A position leaves the stack only when a larger value arrives. If none ever does, it is still there at the end. The last position is always among them.
- [ ] They need a second loop after the first one to get their answers :: Nothing is left to do. `answer` was filled with `None` at the start, and that is the right answer for a value with nothing larger after it.
:::

## Why the loop inside the loop is O(n)

A `while` inside a `for` looks like n × n. Count before you believe it.

::: predict
This program counts the pops. `pops` is the total over the whole run, and `most` is the largest number of
pops in a single round of the `for` loop. What does it print?

```python
nums = [5, 4, 3, 2, 1, 6]
stack = []
pops = 0
most = 0
for x in nums:
    in_this_round = 0
    while stack and stack[-1] < x:
        stack.pop()
        in_this_round += 1
    pops += in_this_round
    most = max(most, in_this_round)
    stack.append(x)
print(pops, most)
```

The first five rounds pop nothing, because the values fall. The last round pops all five. So one round did
cost about n steps, and still the total is 5 and not 6 × 5: the 6 could only pop what the earlier rounds had
pushed and left. An expensive round has to be paid for by cheap rounds before it.
:::

The argument holds for every input. Do not count per round. Count per item, over the whole run:

- every position is pushed **exactly once**, in step 3 of its own round;
- every position is popped **at most once**, because a popped position is gone for good.

So a list of n values causes at most n pushes and n pops, 2n stack operations in total, however they are
spread over the rounds. The test of the `while` loop succeeds once per pop and fails once per round, which is
at most 2n tests. All together that is O(n).

This is the **amortised** argument from the lesson on space and trade-offs: one step can be expensive, but the
total over n steps is bounded, so the cost per step, spread over the run, is O(1).

## What it costs

- **Time:** O(n), by the count above.
- **Space:** the stack can hold every position at once, when the values only fall. **O(n)** extra.

In an interview: "each index is pushed once and popped at most once, so the two loops together are O(n) time,
with O(n) space for the stack".

## The other three questions

"Next greater" has three relatives: next smaller, previous greater and previous smaller. The stack and the
four steps stay. Two switches change.

**Greater or smaller** flips the comparison in the `while` test.

**Next or previous** changes the moment at which an answer is known. With "next", an item waits and learns its
answer later, when it is popped. With "previous", the answer lies behind the item, so it is already on the
stack when the item arrives: pop what cannot be the answer, and the top that is left is the answer.

A worked example of the second kind. *For every value, find the nearest earlier value that is strictly
smaller, or `None`.*

```python
def previous_smaller(nums):
    answer = []
    stack = []                                         # values that can still be somebody's answer
    for x in nums:                                     # 1. walk the input once
        while stack and stack[-1] >= x:                # 2. pop what cannot answer x
            stack.pop()
        answer.append(stack[-1] if stack else None)    #    the top that is left is the answer for x
        stack.append(x)                                # 3. then wait yourself
    return answer
```

On `[5, 3, 8, 6, 2, 7]`:

| `x` | popped | the answer for `x` | stack afterwards |
|---|---|---|---|
| 5 | | `None` | 5 |
| 3 | 5 | `None` | 3 |
| 8 | | 3 | 3 8 |
| 6 | 8 | 3 | 3 6 |
| 2 | 6, 3 | `None` | 2 |
| 7 | | 2 | 2 7 |

Why may the 8 be thrown away when the 6 arrives? The 8 is not smaller than 6, so it is not the answer for 6.
And it will never be the answer for a later value either: any later value that is larger than 8 is also larger
than 6, and the 6 is nearer. A popped value is never missed. Here the stack holds plain values, because each
answer is appended in order and nothing asks for a distance. Use positions as soon as you need to know where,
or how far.

Step through it on a list with two equal values. The view asks for the answer of each of the first three
values before it is written.

::: trace stack=stack
The stack now rises from the bottom to the top. After the pops, its top is the answer for `x`.

```python
nums = [3, 5, 5, 4, 6, 2]
answer = []
stack = []
for x in nums:
    while stack and stack[-1] >= x:
        stack.pop()
    answer.append(stack[-1] if stack else None)  #? answer[-1]
    stack.append(x)
print(answer)
```

The second 5 popped the first 5, because an equal value is not a smaller one, and found the 3 under it. The 2
at the end cleared the whole stack and got `None`.
:::

All four, side by side. Each walks from left to right:

| question | pop while the top is | an answer is known | values on the stack, bottom to top |
|---|---|---|---|
| next greater | smaller than `x` | when an item is popped: `x` is its answer | never rise |
| next smaller | larger than `x` | when an item is popped: `x` is its answer | never fall |
| previous greater | smaller than `x`, or equal | when `x` arrives: the top that is left | fall |
| previous smaller | larger than `x`, or equal | when `x` arrives: the top that is left | rise |

You do not have to learn the table by heart. Two rules produce it, and they also settle what to do with equal
values:

- for a "next" question, **pop exactly the items that `x` answers**;
- for a "previous" question, **pop exactly the items that cannot answer `x`**.

An equal value is not a strictly greater one. So in "next greater" an equal top is not answered and stays,
which gives `<`. In "previous greater" an equal top cannot be the answer and goes, which gives `<=`.

::: predict
Trace this on paper, writing the stack after each round. What does it print?

```python
nums = [5, 3, 3, 6, 4]
stack = []
answer = []
for x in nums:
    while stack and stack[-1] <= x:
        stack.pop()
    answer.append(stack[-1] if stack else None)
    stack.append(x)
print(answer)
```

This is "previous greater": for each value, the nearest earlier value that is strictly larger. The first 3
finds 5 on top. The second 3 pops the first 3, because of the `<=`, and then also finds 5: an equal value is
not a larger one. The 6 pops everything and gets `None`. The 4 finds the 6. With `<` in place of `<=`, the
second 3 would have got 3 as its answer.
:::

::: quiz
You have working code for the next greater value. Its loop is
`while stack and nums[stack[-1]] < x:` and it pops the positions that `x` answers. Which change makes it find
the next **smaller** value of every item?

- [ ] Walk the list from right to left :: The direction of the walk decides between next and previous. Walking backwards with the same comparison finds the nearest larger value on the left.
- [x] Turn the comparison round: pop while `nums[stack[-1]] > x` :: Right. Now `x` answers every waiting item that is larger than it, and the values that wait never fall from the bottom to the top.
- [ ] Push `j` before the `while` loop, not after it :: Then the top is `j` itself when the loop tests it, and a value is never smaller or larger than itself. Nothing would ever be popped.
- [ ] Take items from the bottom of the stack, not from the top :: The bottom holds the item that has waited longest. With the comparison unchanged it is the largest of those that wait, the last one that `x` could answer.
:::

::: note Coming from Java or C++
The code carries over line for line, with an `ArrayDeque<Integer>` of indices in Java or a `std::vector<int>`
with `back()` and `pop_back()` in C++. `stack and nums[stack[-1]] < x` is
`!st.isEmpty() && nums[st.peek()] < x`: Python's `and` stops at the first false part as `&&` does, so the top
is never read on an empty stack. Two habits to change. There is no `peek()`: write `stack[-1]`. And "no
answer" is usually `None` in Python where you may be used to -1, which keeps working when -1 can be a value in
the list.
:::

## Your turn

::: arrange
Build a function that returns every pair `(value, its next greater value)`, in the order in which the answers
are found.

```python
def answered_pairs(nums):
    stack = []
    pairs = []
    for x in nums:
        while stack and stack[-1] < x:
            pairs.append((stack.pop(), x))
        stack.append(x)
    return pairs

print(answered_pairs([3, 1, 2, 5]))
```
:::

::: exercise lstk03 complete
A "next" question with both switches set differently from the worked example. The loop is written for you.
Fill in the two missing parts: answering the waiting items, and waiting.
:::

::: exercise lstk04 write
Now on your own. Decide first which of the four questions this is, what the stack must hold, and what happens
when the stack is empty.
:::

::: explain
The code for the next greater value has a `while` loop inside a `for` loop. Why is its running time O(n) for a
list of n values, and not O(n²)? A single round of the `for` loop can pop many items: say why that does not
spoil the argument.
---
Count the stack operations over the whole run, not per round. Every position is pushed exactly once, and it
can be popped at most once, because after a pop it is gone. So there are at most n pushes and n pops however
they are spread over the rounds, and the `while` test fails only once per round. A round that pops many items
can only pop items that earlier rounds pushed and left, so an expensive round is always paid for by cheap
rounds before it.
:::

## How to recognise it

Reach for a stack kept in order when a problem asks, for every item, about the **nearest** item on one side
that is larger or smaller: "the first later bid that is higher", "the nearest taller building to the left",
"how far back until the price was higher". The slow solution has an inner loop that walks away from each item
and stops at the first value that beats it.

It does not apply when the question is about the largest or smallest of everything on one side, not the
nearest. "The highest price so far" needs one variable that you update as you walk, and no stack. And when
only the last k items count, an item must also leave because it has become too old. A stack cannot do that. It
is the subject of the next lesson.

Next, use it under the clock in the gym: alg22 is a "next greater" question whose answer is a distance, so it
needs positions on the stack.
