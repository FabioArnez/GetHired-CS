+++
id = "lab7"
title = "Lab: build a tiny autograd"
minutes = 65
kind = "lab"
tier = "core"
requires = ["vec4", "ten3"]
leads_to = ["pt04", "np12"]
summary = "Build numbers that remember how they were made, and a `backward` that finds every gradient in one pass."
+++

**After this lab you can** write a small autograd from nothing: numbers that remember how they were made, and a
`backward` that gives each of them its gradient in one pass, whatever the graph looks like.

## What you will build, and why

In the lesson "A gradient by hand, and how to check it" you went backwards through a loss on paper: multiply along a
path, add where paths meet. In "What autograd records" PyTorch did it for you, from the record it had written, which is
also called the **graph**. In this lab you write that machine yourself, for single numbers. It is about eighty lines long.

There are two reasons to do this once. Interviewers like the task ("write a minimal autograd"), because it shows in half
an hour whether someone understands the chain rule, graphs and classes. And afterwards `backward()` holds no secrets: why
gradients add up, why training needs so much memory, why a gradient has to be set to zero.

This is how the finished class is used:

```text
a = Num(2)
b = Num(3)
d = a * b + 2
d.value              ->  8.0
d.backward()
a.grad               ->  3.0       move a by 0.01, and d moves by 0.03
b.grad               ->  2.0

fit_line([0.0, 1.0, 2.0], [1.0, 3.0, 5.0], steps=500, lr=0.1)      ->  w close to 2, b close to 1
```

This lesson is a **lab**: the code is the exercise, so the page does not show it. You get the design, the rules that must
hold, the hard part to do by hand, and tests for each of the six steps.

## Operators are methods

`a * b` works on your own objects if their class says what `*` means. A **class** is a recipe for objects with fields, and
the functions inside it are its **methods**: their first parameter, `self`, is the object they were called on. Python
translates an operator into a method call with a fixed name. Here is a class that has nothing to do with gradients. Run it:

```python run
class Clock:
    def __init__(self, hour, minute):         # runs on every new object and sets its fields
        self.hour, self.minute = hour, minute

    def __repr__(self):                       # what print shows
        return f"{self.hour}:{self.minute:02d}"

    def __add__(self, minutes):               # Python calls this for   clock + 25
        total = self.hour * 60 + self.minute + minutes
        return Clock(total // 60 % 24, total % 60)       # a new object; the old one stays as it is

    def __radd__(self, minutes):              # ... and this for        25 + clock
        return self + minutes


start = Clock(10, 50)
print(start + 25, 25 + start, start)
```

For `25 + start` Python first asks the number 25, which knows nothing about clocks. Then it turns to the object on the
right and calls its `__radd__`, with an "r" for "right". Each operator has such a pair: `__mul__` and `__rmul__`, `__sub__`
and `__rsub__`, `__truediv__` and `__rtruediv__`. For `+` and `*` the order does not matter and one can call the other. For
`-` and `/` it does: `5 - a` arrives as `a.__rsub__(5)`, and the answer is not `a - 5`.

## The design: every result keeps its parents

A `Num` has four fields:

- **`value`**: the number, a float.
- **`parents`**: the numbers it was made from. A number that you typed in has none and is a **leaf**.
- **`slopes`**: one number for each parent. The slope says how fast this value moves when that parent moves and the other
  one stays where it is. This is the local rule of one step, known the moment the step is made.
- **`grad`**: how fast the final result moves when this number moves. It is 0 until `backward` fills it in.

```text
a = Num(2),  b = Num(3),  c = a * b,  d = c + 2          each arrow carries its slope

   a 2.0  ---- 3 ---->  +---------+
                        | c   6.0 |  ---- 1 ---->  +---------+
   b 3.0  ---- 2 ---->  +---------+                | d   8.0 |
                          2.0        ---- 1 ---->  +---------+

d.parents = [c, the leaf 2.0]     d.slopes = [1.0, 1.0]
c.parents = [a, b]                c.slopes = [3.0, 2.0]     moving a by 1 moves a * b by b = 3
```

The arrows are drawn in the direction of the calculation. In memory they point the other way: a result knows its
parents, and a parent knows nothing of what was made from it. That is all `backward` needs, because it starts at the
result.

These are the slopes for the whole lab. Subtraction and division need no rule of their own: `a - b` is a plus (-1) times b,
and `a / b` is a times b to the power of -1.

| result | slope for a | slope for b |
|---|---|---|
| `a + b` | 1 | 1 |
| `a * b` | the value of b | the value of a |
| `a ** n`, n a plain number | n * a ** (n - 1) | |
| e to the power of a | the result itself | |
| tanh(a), a curve from -1 to 1 | 1 - result * result | |

## One step back: multiply and add

`pass_back()` does the backward step of a single operation. For each parent it takes the number's own `grad`, multiplies it
by the slope, and **adds** the product to the parent's `grad`.

Adding matters even inside one operation. For `a * a` with a = 3 both parents are the same object, with a slope of 3 each.
The gradient has to become 3 + 3 = 6, which is the 2 * a you know. Code that overwrites instead of adding gives 3.

## The whole way back: when is a number ready?

`backward()` gives the result the gradient 1 (when the result moves by 1, it moves by 1). Then it calls `pass_back()` on one
number after the other. As long as every number is used only once, any walk from a result to its parents will do. That is
step 3.

Real calculations use a number several times. The weights of a model take part in the loss of every example. Now the order
decides whether the answer is right, because `pass_back()` sends on the gradient that a number has **at that moment**. If a
part arrives later, the parents never hear of it. So these rules must hold:

1. **In time.** A number passes back only when every number that was made from it, and that the result depends on, has
   passed back to it.
2. **Once.** No number passes back twice. The first part would be sent on a second time.
3. **Fresh start.** Results of operations start from 0 in every call of `backward`. Leaves are never reset: over several
   calls their gradients add up, as in PyTorch.

A way to keep rules 1 and 2 without any luck is to count first. Walk from the result to everything behind it, look at each
number once, and count how many times each one is used as a parent. Then go back: whenever a number has passed back, one use
of each of its parents is settled. A parent with no open uses left is ready.

Do it by hand once. The graph below has a number that is used directly and also through another one, and that is where most
first attempts go wrong.

::: hand show=graph,order graph=graph values=graph[grad] shade=graph[order]
The numbers a = 2 and b = 3 are leaves. The others were made like this: c = a * b, d = b + c, e = c * d, f = d + a, and the
result R = e + f. Each arrow leads from a number to a result that was made from it, and carries the slope. The small number
at a node is the gradient it has received so far; R starts with 1. Click the numbers in an order in which the backward pass
may visit them: first R, and after that only a number whose arrows all lead to numbers you have clicked already. If several
numbers are ready, take the one whose letter comes first in the alphabet. After each click the number passes its gradient
back, against its incoming arrows. Click the leaves as well, when their gradient is complete. You are finished when all
seven have been clicked.

```python
graph = {
    "a": [("c", 3), ("f", 1)],
    "b": [("c", 2), ("d", 1)],
    "c": [("d", 1), ("e", 9)],
    "d": [("e", 6), ("f", 1)],
    "f": [("R", 1)],
    "e": [("R", 1)],
    "R": [],
}
grad = {name: 0 for name in graph}
grad["R"] = 1
parents = {name: [(p, s) for p in graph for r, s in graph[p] if r == name] for name in graph}
uses = {name: len(graph[name]) for name in graph}
order = []
while len(order) < len(graph):
    name = min(n for n in graph if uses[n] == 0 and n not in order)
    order.append(name)  #! pick graph[name]
    for parent, slope in parents[name]:
        grad[parent] += grad[name] * slope
        uses[parent] -= 1
```

The order was R, e, f, d, c, a, b. The trap is c. It receives 9 from e right at the start and looks ready, but d was made
from c too and still owes it 7. Had c gone early, a and b would have been told about 9 and not about 16. At the end, a has
3 * 16 from c and 1 from f, which makes 49, and b has 2 * 16 from c and 7 from d, which makes 39.
:::

One more thing to plan for. A mean over 5000 examples is a chain of 5000 additions, and the graph is as deep as the chain is
long. A `backward` that calls itself for each parent goes one call deeper with every operation, and Python stops at about
1000 calls inside each other. Write it with a loop and a list of numbers to visit. A test of the last step goes back over
20 000 operations.

## Build it

::: exercise llab07 build
Open the file and read its docstring: it states every operation, what `backward` must leave behind, and which fields the
tests read. Work through the six steps in order and run the tests after each one. `__init__` and a helper that turns a plain
number into a `Num` are given. Your `backward` from step 3 will be replaced in step 4, which is intended.
:::

## What it costs, and why it is built this way

::: predict
With a = 4, somebody computes b = a + 1, then c = 2 * b, then L = b * c. The backward pass below is written out line by line,
but b passes its gradient on before c has passed back. What does it print?

```python
a_grad, b_grad, c_grad = 0, 0, 0
L_grad = 1
b_grad += L_grad * 10    # L = b * c passes back to b: the slope is c = 10
c_grad += L_grad * 5     # ... and to c: the slope is b = 5
a_grad += b_grad * 1     # b = a + 1 passes back
b_grad += c_grad * 2     # c = 2 * b passes back
print(a_grad, b_grad)
```

The gradient of b ends up right: 10 directly and 5 * 2 through c, which is 20. But b had sent on only the first 10, so a is
left with half of its gradient. Nothing crashes and most numbers look fine, which makes this bug hard to notice. With the
last two gradient lines swapped, the program prints 20 20.
:::

::: quiz
Starting with y = x, the line `y = y + y` runs 30 times. A backward pass follows every path from the last y to x separately,
multiplies the slopes along each path and adds up the products. The gradient it finds is right. How many paths does it
follow?

- [ ] 30, one for each operation :: Look at a small case. After two operations, y is (x + x) + (x + x). How many paths lead to x there?
- [ ] 60, two for each operation :: Every operation does offer two arrows. But the choice at one operation is combined with the choice at the next, so the numbers are not added.
- [x] About a billion :: Each operation doubles the number of paths, so there are 2 ** 30. A pass that waits until a number has received everything, and then sends it on once, needs 30 steps.
- [ ] 1, because there is only one leaf :: There is one place to arrive at, but many ways to get there: at every operation the path may take the left or the right operand.
:::

::: quiz
In a small autograd, every result stores one slope per operand: how fast the result moves when that operand moves a little and
the other one stays. You add an operation `larger(a, b)`, whose value is the larger of the two numbers. Which slopes does the
result store for a = 5 and b = 2?

- [ ] 1 and 1, as for a sum :: Move b from 2 to 2.01. Does the larger of the two numbers change?
- [x] 1 and 0 :: The result is a itself, so it moves exactly as a does. b can move a little without any effect, so no gradient goes to it. ReLU, the larger of a and 0, passes gradients back in the same way.
- [ ] 5 and 2, the values of the operands :: A slope says how much the result moves, not how large anything is. Move a from 5 to 5.01 and see where the result goes.
- [ ] 1 and -1, because only the difference between them matters :: The difference decides which one wins. But the result is one of the two numbers, and moving b a little does not pull it down.
:::

::: explain
A model has a million weights and one loss. A backward pass finds all million gradients in about the time of a few forward
passes. How is that possible, and what does it cost in memory?
---
The pass starts at the one result and visits every operation once. When a number is visited, everything that leads from it to
the loss is already summed up in its own gradient, so one multiplication and one addition per arrow are enough, and all
weights share this work. The price is memory: the slopes, or the values they are computed from, are known in the forward
pass and needed on the way back, so everything in between has to be kept until `backward` has run.
:::

::: note What PyTorch does differently
A node of PyTorch's graph is an operation on whole tensors, not on single numbers. It does not store slopes, because for a
matrix product they would fill an enormous table. It keeps the inputs or outputs it needs and computes "gradient times
slope" from them directly. Its engine also counts the uses first and visits a node when all of them are settled. After the
pass it drops what it saved, so a second `backward` through the same graph normally raises an error, where yours adds to the
leaves again. And it keeps `.grad` for leaves only, unless you ask for more.
:::

## What you have now

Your class handles any formula made of its operations, and a new operation needs two things: a value and its slopes.
`backward` never changes. When an interviewer asks what `loss.backward()` does, you can say: it goes from the loss through
the recorded graph, visits every operation once when all of its users are done, multiplies by the local slope, and adds.

In the gym, "Autograd Mechanics" (pt04) asks what PyTorch's graph records, how to cut it and how to go through it twice. In
"Two-Layer MLP with Manual Backprop" (np12) there is no graph: you write the way back yourself, for whole matrices.
