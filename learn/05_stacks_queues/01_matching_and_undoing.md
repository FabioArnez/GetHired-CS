+++
id = "stk1"
title = "A stack for what is still open"
minutes = 40
tier = "core"
requires = ["pyds4"]
leads_to = ["alg19", "alg21", "alg23", "alg20", "alg24"]
summary = "Match nested starts and ends, undo, and evaluate nested input in one pass, with a stack of what is still open."
+++

**After this lesson you can** recognise a problem in which the most recent unfinished thing must be finished
first (nesting, undo, evaluating as you go), and solve it in one pass with a stack that holds what is still
open.

## Start with a guess

Before any explanation, try the question below. A wrong guess costs nothing, and having tried first makes the
explanation stick.

::: predict
A program logs its tasks. A letter means that the task with that name starts. A dot means that the task
which started most recently, and is still running, ends. Work out what this prints.

```python
log = ["a", "b", ".", "c", "d", ".", ".", "e"]
running = []
ended = []
for entry in log:
    if entry == ".":
        ended.append(running.pop())
    else:
        running.append(entry)
print("".join(ended), "".join(running))
```

`running` is used as a stack: `append` puts a task on top and `pop()` takes the top one off. The first dot ends
`b`, the task on top at that moment. The next two dots end `d` and then `c`. Task `a` started first and is
still running at the end, underneath everything else, and `e` never met a dot. A dot does not say which task it
ends. The stack knows.
:::

## The slow way: look back for the start

How would you do this on paper? For each dot you would look back through the log for the nearest letter that
is not crossed out yet, and cross it out. In code:

```python
def ended_order_slow(log):
    crossed = [False] * len(log)
    ended = []
    for j, entry in enumerate(log):
        if entry == ".":
            i = j - 1
            while log[i] == "." or crossed[i]:    # walk back to a start that is still open
                i -= 1
            crossed[i] = True
            ended.append(log[i])
    return ended
```

That is correct for a log in which every dot has a task to end. Its cost is the problem. The walk back passes
every dot and every crossed-out letter on its way. Take a log of n entries in which n/2 tasks start, one
inside the other, and then all end: the first dot finds its letter at once, and each later dot walks over two
more entries than the one before it.

| entries in the log | entries walked over, for n/2 starts and then n/2 ends |
|---|---|
| 1 000 | about 250 000 |
| 100 000 | about 2 500 000 000 |

Look at what the walk back is for. It asks one question, again and again: **which task started most recently
and is still open?** Everything it passes on the way is finished business. A stack holds only the open tasks,
with the most recent one on top, so the answer to that question is always the top: one step.

Run both versions. Then change `4000` to `8000` and run again: the slow one takes about four times as long,
the stack version about twice.

```python run
import time

def ended_order_slow(log):
    crossed = [False] * len(log)
    ended = []
    for j, entry in enumerate(log):
        if entry == ".":
            i = j - 1
            while log[i] == "." or crossed[i]:
                i -= 1
            crossed[i] = True
            ended.append(log[i])
    return ended

def ended_order_stack(log):
    running = []
    ended = []
    for entry in log:
        if entry == ".":
            ended.append(running.pop())
        else:
            running.append(entry)
    return ended

n = 4000
log = ["t"] * (n // 2) + ["."] * (n // 2)   # n/2 tasks start inside each other, then they all end
for f in (ended_order_slow, ended_order_stack):
    start = time.perf_counter()
    f(log)
    print(f"{f.__name__}: {(time.perf_counter() - start) * 1000:.2f} ms")
```

## The pattern: push what opens, pop when it closes

In this lesson an **opener** is an item that starts something which a later item will finish: a task that
starts, a left bracket, a change that may be taken back. A **closer** is the item that finishes it. Every
solution of this kind has the same four parts. Learn the parts, not one particular program.

1. **Walk the input once.** One loop, left to right.
2. **Push what opens.** Whatever has to wait for a later item goes on the stack.
3. **A closer pops what it needs,** and checks it or combines it with what it brings.
4. **At the end, read the stack.** Whatever is still on it was never closed.

A reminder from the lesson on stacks: the stack is a plain list, `append` pushes, `pop()` removes and returns
the top, and `stack[-1]` reads the top without removing it. All three are O(1).

A worked example with more in it than letters and dots. *A log holds events in time order.
`("start", name, t)` means that the task `name` starts at time `t`, and `("end", name, t)` means that it ends.
Tasks nest: a task that starts while another is running ends before that one does. Return each task with its
duration, in the order in which the tasks end.*

An "end" needs the start time of its task. So push the name together with the start time, as a tuple.

```python
def durations(log):
    stack = []                                  # tasks still open: (name, start time)
    done = []
    for kind, name, t in log:                   # 1. walk the input once
        if kind == "start":
            stack.append((name, t))             # 2. push what opens
        else:
            opened, since = stack.pop()         # 3. a closer pops what it needs ...
            done.append((opened, t - since))    #    ... and combines it with what it brings
    return done                                 # 4. a correct log leaves the stack empty
```

Here it is on a log of four tasks, one row per event:

| event | action | stack afterwards (top on the right) | added to `done` |
|---|---|---|---|
| start `load`, 0 | push | (load, 0) | |
| start `parse`, 2 | push | (load, 0) (parse, 2) | |
| end `parse`, 5 | pop (parse, 2) | (load, 0) | (parse, 3) |
| start `check`, 6 | push | (load, 0) (check, 6) | |
| start `sort`, 7 | push | (load, 0) (check, 6) (sort, 7) | |
| end `sort`, 8 | pop (sort, 7) | (load, 0) (check, 6) | (sort, 1) |
| end `check`, 11 | pop (check, 6) | (load, 0) | (check, 5) |
| end `load`, 12 | pop (load, 0) | empty | (load, 12) |

At every moment the stack, read from the bottom to the top, lists the open tasks from the outermost to the
innermost. An "end" always meets the innermost one.

Now step through the same loop on another log. The view stops before each pop and asks which task comes off
the stack, and then how long that task lasted.

::: trace stack=stack
Watch `stack`: a start puts a pair on top, and each end takes the top pair off.

```python
log = [("start", "a", 0), ("start", "b", 1), ("end", "b", 4),
       ("start", "c", 5), ("end", "c", 7), ("end", "a", 9)]
stack = []
done = []
for kind, name, t in log:
    if kind == "start":
        stack.append((name, t))
    else:
        opened, since = stack.pop()  #? opened
        done.append((opened, t - since))  #? t - since
print(done)
```

The log was read once and nothing was searched for. Each end found its start on top of the stack, and task
`a`, which started first, waited at the bottom until the last event.
:::

::: quiz
This function trusts its log. It is given a log in which two tasks overlap and do not nest: `a` starts at 0,
`b` starts at 2, `a` ends at 5, `b` ends at 6. What does it do?

```python
def durations(log):
    stack = []
    done = []
    for kind, name, t in log:
        if kind == "start":
            stack.append((name, t))
        else:
            opened, since = stack.pop()
            done.append((opened, t - since))
    return done
```

- [ ] It raises `IndexError`, because the pop finds the wrong task :: `pop()` raises only when the list is empty. Here two tasks are on the stack when the first end arrives.
- [ ] It returns `[("a", 5), ("b", 4)]`, the true durations :: Look at which pair is on top when `a` ends at 5. The pop takes the top pair, whatever name the end event carries.
- [x] It returns `[("b", 3), ("a", 6)]` and raises nothing :: Right. The end of `a` pops the top pair, which is `b`'s, and the code never compares the two names. A wrong answer with no error is the worst kind of failure.
- [ ] It returns `None` :: No line of this function returns `None`. Every end pops a pair and appends a result.
:::

## Three ways the input can be wrong

A log can be cut off or damaged, and brackets typed by a person are wrong all the time. The matching can fail
in exactly three ways, and each one shows at a different moment.

| what is wrong | smallest example | where it shows | what the trusting version does |
|---|---|---|---|
| a closer arrives and nothing is open | end `a` | at the closer: the stack is empty | `pop()` raises `IndexError` |
| a closer does not match the top | start `a`, start `b`, end `a` | at the closer: another task is on top | no error, a wrong duration |
| an opener is never closed | start `a`, start `b`, end `b` | only at the end: the stack is not empty | no error, `a` is missing |

A careful version has one check for each row. It returns `None` for a log that is wrong.

```python
def durations(log):
    stack = []
    done = []
    for kind, name, t in log:
        if kind == "start":
            stack.append((name, t))
        else:
            if not stack:                    # nothing is open
                return None
            opened, since = stack.pop()
            if opened != name:               # the wrong task is on top
                return None
            done.append((name, t - since))
    if stack:                                # something was never closed
        return None
    return done
```

The order of the first two checks is fixed: look whether the stack is empty before you pop. And the third
check can only come after the loop, because an opener may be closed by the very last item.

## What to put on the stack

The stack holds whatever the closer will need. Decide that before you write the loop.

| the closer needs to know | push | example |
|---|---|---|
| only that an opener of the right kind is waiting | the opener itself | the task names at the start of this lesson |
| where or when its opener was | the position or the time, with the opener if its kind matters | `(name, start time)` in `durations` |
| what was being built when the opener interrupted | the unfinished result | `expand`, in the last part of this lesson |

::: predict
Here the stack holds positions. Trace it on paper and work out the three lines it prints. A reminder:
`s[j + 1:i]` is the piece of `s` after position `j` and before position `i`.

```python
s = "a(b(c)d)e(f"
stack = []
for i, ch in enumerate(s):
    if ch == "(":
        stack.append(i)
    elif ch == ")":
        j = stack.pop()
        print(s[j + 1:i])
print(stack)
```

Each `)` pops the position of the `(` it belongs to, and the slice between the two positions is the text
inside that pair: first the inner pair, then the outer one. The last `(`, at position 9, never meets a `)`, so
its position is still on the stack at the end. Because the stack holds positions and not characters, the
program can say where the bracket that was never closed is.
:::

**Undo fits the same four parts.** A change is an opener: push what you will need to take it back. An "undo"
is a closer: it pops the most recent change and reverses it. What is left on the stack at the end is what
could still be undone.

## What it costs

- **Time:** one pass. Each item is pushed at most once and popped at most once, and both are O(1) at the right
  end of a list. Total **O(n)**.
- **Space:** the stack holds the items that are still open. **O(n)** at worst.

In an interview: "one pass with a stack of what is still open, O(n) time, and O(n) space in the worst case,
when everything nests".

::: quiz
A log has n events, and every task that starts also ends. A function walks the log once and keeps the tasks
that are still open on a stack. How much extra memory can the stack need, at worst?

- [ ] O(1): every push is followed by a pop, so the stack stays small :: Every push is followed by a pop in the end, not straight away. Think of a log in which all the starts come first.
- [x] O(n): half of the events can be starts that are all open at once :: Right. If the first n/2 events are starts, n/2 tasks are on the stack before the first end arrives.
- [ ] O(log n): each level of nesting halves what is left :: Nothing is halved here. A task can start inside a task inside a task, as deep as the log is long.
:::

## A stack of unfinished results

So far a closer only looked at its opener. Often a closer has to **finish a piece of work** that the opener
interrupted. Then the thing that waits on the stack is the unfinished work.

A worked example. *A short notation for repeated text: a digit in front of a group in round brackets means
"repeat the group that many times". So `2(ab)c` stands for `ababc`. Groups nest: `2(a3(b))` stands for
`abbbabbb`. Every `(` has exactly one digit in front of it. Expand such a code.*

Read the code from left to right and build the text as you go. At a `(`, the text built so far is interrupted:
it has to wait until the group is complete. That makes `(` an opener. Push what waits, which is the text so
far and the number of repeats, and start a fresh piece of text for the group. A `)` is the closer. It pops
what waited and combines: the text from before, then the group as many times as the count says.

```python run
def expand(code):
    stack = []                 # what waits: (text before the group, number of repeats)
    text = ""                  # the piece that is being built now
    count = 1
    for ch in code:                         # 1. walk the input once
        if ch.isdigit():
            count = int(ch)
        elif ch == "(":
            stack.append((text, count))     # 2. push what opens: the unfinished text waits
            text = ""
        elif ch == ")":
            before, times = stack.pop()     # 3. the closer pops what it needs ...
            text = before + times * text    #    ... and combines it with what it brings
        else:
            text += ch
    return text                             # 4. a correct code leaves the stack empty

print(expand("2(ab)c"))
print(expand("2(a3(b))"))
```

On `2(a3(b))`, one row per character:

| character | action | stack afterwards (top on the right) | `text` afterwards |
|---|---|---|---|
| `2` | remember the count 2 | empty | `""` |
| `(` | push `("", 2)`, start a new text | `("", 2)` | `""` |
| `a` | add the letter | `("", 2)` | `"a"` |
| `3` | remember the count 3 | `("", 2)` | `"a"` |
| `(` | push `("a", 3)`, start a new text | `("", 2)` `("a", 3)` | `""` |
| `b` | add the letter | `("", 2)` `("a", 3)` | `"b"` |
| `)` | pop `("a", 3)`: `"a"` + 3 × `"b"` | `("", 2)` | `"abbb"` |
| `)` | pop `("", 2)`: `""` + 2 × `"abbb"` | empty | `"abbbabbb"` |

In the block above, add a third `print` with a code of your own, such as `expand("3(x2(yz))")`, and check the
result against what you expect.

Step through it on a code in which a letter follows the inner group. Before each `)` is handled, the view asks
what `text` will be.

::: trace stack=stack
At `(` the text so far goes onto the stack and `text` starts again from nothing. At `)` the two are joined.

```python
stack = []
text = ""
count = 1
for ch in "2(a3(b)c)":
    if ch.isdigit():
        count = int(ch)
    elif ch == "(":
        stack.append((text, count))
        text = ""
    elif ch == ")":
        before, times = stack.pop()
        text = before + times * text  #? text
    else:
        text += ch
print(text)
```

After the inner group closed, `text` was `"abbb"` and the letter `c` was added to it as if nothing had
happened. The outer piece had waited on the stack, and the pop put it back in charge.
:::

The stack work is O(n) for a code of n characters, as before: each `(` is pushed once and popped once.
Building the text costs extra, at least one step for every letter of the answer, and the answer can be far
longer than the code: `9(9(9(a)))` has 10 characters and stands for 729 letters.

::: predict
The same idea with numbers. A `[` opens a box, a `]` closes the box that was opened most recently, and a
number is the weight of an item. Trace it on paper and work out the three lines it prints.

```python
tokens = ["[", 2, "[", 3, 4, "]", 5, "[", 1, "]", "]"]
stack = []
weight = 0
for tok in tokens:
    if tok == "[":
        stack.append(weight)
        weight = 0
    elif tok == "]":
        print(weight)
        weight += stack.pop()
    else:
        weight += tok
```

At a `[` the weight counted so far is an unfinished result: it goes onto the stack, and the count starts again
at 0 for the new box. At a `]` the box is complete, so its weight is printed. Then the weight that waited is
added back, because a box inside a box is part of the weight of the outer one. The inner boxes weigh 7 and 1,
and the outer box weighs 2 + 7 + 5 + 1 = 15. The likely mistake is to lose the 2: it was waiting on the stack
while the first inner box was counted.
:::

::: note Coming from Java or C++
In Java you would use an `ArrayDeque` or the older `Stack`, in C++ a `std::stack`. In Python a list does the
job: `append` is push, `pop()` is pop, and `stack[-1]` is `peek()` or `top()`. Two differences matter. `pop()`
returns the item that it removes, where C++ needs `top()` followed by `pop()`. And popping an empty list
raises `IndexError` at once; it is never undefined behaviour. If you would rather write these functions with
recursion: Python stops at about 1 000 nested calls with `RecursionError`, so for input that can nest deeply a
loop with a stack of your own is the safer choice.
:::

## Your turn

::: arrange
Each step is either the name of a folder, which means "go into that folder", or `..`, which means "go back up
one level". Going up from the top level does nothing. Build the function that returns where you end up.

```python
def where_am_i(steps):
    path = []
    for step in steps:
        if step != "..":
            path.append(step)
        elif path:
            path.pop()
    return "/" + "/".join(path)

print(where_am_i(["home", "ann", "..", "bob", "docs", "..", ".."]))
```
:::

::: exercise lstk01 complete
An undo history. The loop is written for you. Fill in the two missing parts: what to push when a change is
made, and what an undo does with the entry it pops.
:::

::: exercise lstk02 write
Now the whole pattern on your own, on a log of nested tasks. Decide first what an "end" needs from the entry
it pops, and what the task one level out needs to be told.
:::

::: explain
A log holds "start" and "end" events for tasks with different names. Someone proposes to check the nesting
with one counter: add 1 at a start, subtract 1 at an end, and the log is fine if the counter never drops below
zero and finishes at zero. Why is that not enough? Give a log that the counter accepts although the tasks are
not properly nested. When would a counter be enough?
---
The counter knows how many tasks are open, but not which one was opened last. In the log start `a`, start `b`,
end `a`, end `b`, the counter goes 1, 2, 1, 0 and never drops below zero, yet `a` ends while `b`, which
started inside it, is still running. A stack keeps the open tasks in the order in which they were opened, so
its top is the only task that may end next. A counter is enough when there is only one kind of opener and all
you need is how many are open, for example to find how deeply one kind of bracket is nested.
:::

## How to recognise it

Reach for a stack when the input has things that open and things that close, and a closer always belongs to
the most recent opener that is still open. The signal words are "nested", "matching", "balanced", "inside",
"undo", "go back" and "evaluate". A second signal is in your own slow solution: a loop that walks backwards to
find the nearest thing that is not finished yet.

It does not apply when a closer may belong to any open item and not only to the most recent one. If people
badge in and out of a building in any order, their visits overlap freely. Then each "out" names its "in", and
a dict from name to entry time is the right memory. And when there is one kind of opener and only the count
matters, a counter is enough.

Next, use it under the clock in the gym. alg19 asks whether brackets of three kinds are closed correctly: the
three failures. alg23 needs the positions of what was never closed. alg21 and alg24 keep unfinished results on
the stack while they work out the value of an expression. alg20 is a design question: a stack in which every
entry carries a summary of everything below it.
