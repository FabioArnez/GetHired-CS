"""llab07 · Build a Tiny Autograd  (medium · 45 min)

Lesson: Lab: build a tiny autograd (learn/18_tensors)
Kind: build it, step by step. Do the steps in order and run the tests after each one.

Problem
-------
Write the class `Num`: a single number that remembers how it was made. Calculate with such numbers as usual, call
`backward()` on the result, and every number that went into it knows its gradient: how fast the result moves when
that number moves. No PyTorch and no NumPy here, only Python's `math`.

`__init__`, `__repr__` and the helper `as_num` are given. The tests read these four fields, so keep their names:

    value      the number itself, a float
    grad       the gradient, a float; 0.0 on a new number
    parents    a list: the numbers this one was made from. Empty for a leaf, a number you typed in yourself.
    slopes     a list as long as `parents`: slopes[i] says how fast `value` moves when parents[i] moves
               (with the other parents held still)

Interface. a and b are `Num`, and one of the two may be a plain int or float instead.

  step 1   a + b, a * b      a new `Num` with the right `value`, and with `parents` holding both operands. The
                             operands are not changed. A plain number becomes a `Num` of its own first
                             (`as_num`), so there are always two parents. In a * a both of them are a.
  step 2                     the same operations fill `slopes` as well.
           a.pass_back()     for every parent: ADD a.grad times the slope to the parent's `grad`. It changes the
                             parents' `grad` and nothing else. On a leaf it does nothing. Returns None.
  step 3   a.backward()      give a the gradient 1 and pass gradients back until every number that a was made from
                             has its own. Returns None. In step 3 every number is used only once.
  step 4   a.backward()      now for numbers that are used several times, anywhere:
                               * `pass_back` is called exactly once on every operation result behind a (and on a
                                 itself), and only when all numbers made from it (that a depends on) have passed
                                 back. On leaves you may call it or not.
                               * The `grad` of an operation result starts again from 0 in every call of
                                 `backward`. The `grad` of a leaf is never reset: a second call adds to it, as in
                                 PyTorch.
  step 5   -a, a - b, a / b  as for floats, with a plain number on either side
           a ** n            n is always a plain number: 2, 0.5, -1, ...
           a.exp(), a.tanh() e to the power of a, and the hyperbolic tangent of a
                             (`parents` is not checked in step 5: use as many small operations as you like)
  step 6   fit_line(xs, ys, steps, lr) -> (w, b, losses)
                             Fit y = w * x + b to two lists of floats, starting at w = 0 and b = 0. In each of the
                             `steps` rounds: compute the mean over all points of (w * x + b - y) ** 2, call its
                             `backward` once, then move w and b by -lr times their gradient. Return w and b as
                             floats and `losses`, the list of the `steps` losses (floats), each measured before
                             its update.

`backward` must not call itself, directly or through a helper: a test of step 6 goes back over a chain of 20 000
operations, and Python stops at about 1000 calls inside each other. Use a loop from the start.

Do not define `__eq__`. Without it two different `Num` are never equal, even with the same value, and a `Num` can be
a key of a dict or a member of a set.

Examples
--------
    a, b = Num(3), Num(4)
    d = a * b + 2
    d.value                         ->  14.0
    d.backward()
    a.grad, b.grad                  ->  (4.0, 3.0)

    p = Num(3) * Num(4)
    p.slopes                        ->  [4.0, 3.0]        moving the first factor by 1 moves the product by 4
    p.grad = 10.0
    p.pass_back()
    [q.grad for q in p.parents]     ->  [40.0, 30.0]

    x = Num(3)
    y = x * x + x                   (step 4: x is used three times)
    y.backward();  x.grad           ->  7.0
    y.backward();  x.grad           ->  14.0              (a leaf adds up over calls)

    fit_line([0.0, 1.0, 2.0], [1.0, 3.0, 5.0], steps=500, lr=0.1)   ->  w close to 2, b close to 1

Aim for
-------
Every operation is O(1). `backward` takes time proportional to the number of operations behind the result, not to
the number of paths through them.
"""

from __future__ import annotations

import math

STEPS = [
    "`+` and `*`: a new number that knows its value and its two parents, also with a plain number on one side",
    "`slopes` and `pass_back`: one operation adds the right gradient to each of its parents",
    "`backward` for numbers that are used once: a chain and a tree",
    "`backward` for numbers that are used often: gradients add up, and every number passes back once, in time",
    "`-`, `/`, `**`, `exp` and `tanh`: more operations, and `backward` needs no change",
    "`fit_line`: use it all to fit a line; and `backward` survives a chain of 20 000 operations",
]

# >>> HIDE
HINTS = [
    "Steps 1 and 2: `other = as_num(other)`, then `return Num(<value>, [self, other], [<slope>, <slope>])`. For a sum "
    "both slopes are 1. For a product the slope of each factor is the VALUE of the other factor. `2 + a` arrives in "
    "`a.__radd__(2)`: return `self + other`. `pass_back` walks through `zip(self.parents, self.slopes)` and uses `+=` "
    "on `parent.grad`.",
    "Step 3: `self.grad = 1.0` and a list `todo = [self]`. While it is not empty: take a number out, call its "
    "`pass_back()`, and put its parents into the list. This is right as long as nothing is used twice.",
    "Step 4, first a walk that only counts: a dict `uses` with `uses[self] = 0`, and a list of the numbers found so far. "
    "For each found number go through its parents: a new one gets `uses[parent] = 0` and joins the list, and then, new "
    "or not, `uses[parent] += 1`. Set `grad` to 0.0 for every found number that has parents. Then the real walk: start "
    "with `ready = [self]`. After a number has passed back, take 1 off `uses` of each of its parents; a parent that "
    "reaches 0 is ready.",
    "Steps 5 and 6: `a - b` is `a + (-b)`, and `5 - a` arrives in `a.__rsub__(5)`, so there it is `(-self) + other`. The "
    "slopes: n * a ** (n - 1) for a power, the result itself for `exp`, and 1 - t * t for `tanh` with the result t. "
    "`sum(...)` works on a list of `Num`, because it starts with 0 + the first one. In `fit_line`, either make new "
    "leaves in every round, or keep w and b, set their `grad` to 0.0 before `backward`, and change `w.value` after it.",
]
# <<< HIDE


def as_num(x: Num | float) -> Num:
    """x itself if it is a `Num`; a plain number becomes a new leaf (given)."""
    return x if isinstance(x, Num) else Num(x)


class Num:
    def __init__(self, value: float, parents: list[Num] | tuple = (), slopes: list[float] | tuple = ()) -> None:
        self.value = float(value)
        self.grad = 0.0  # how fast the final result moves when this number moves; filled in on the way back
        self.parents = list(parents)  # the numbers this one was made from; empty for a leaf
        self.slopes = list(slopes)  # slopes[i]: how fast self.value moves when parents[i] moves

    def __repr__(self) -> str:
        return f"Num({self.value:g}, grad={self.grad:g})"

    # --- step 1 (and step 2: the slopes)
    def __add__(self, other: Num | float) -> Num:
        # >>> SOLUTION
        other = as_num(other)
        return Num(self.value + other.value, [self, other], [1.0, 1.0])
        # <<< SOLUTION

    def __radd__(self, other: float) -> Num:
        """Python calls this for `2 + a`: `other` is the 2."""
        # >>> SOLUTION
        return self + other
        # <<< SOLUTION

    def __mul__(self, other: Num | float) -> Num:
        # >>> SOLUTION
        other = as_num(other)
        # move self by a little: the product moves other.value times as much
        return Num(self.value * other.value, [self, other], [other.value, self.value])
        # <<< SOLUTION

    def __rmul__(self, other: float) -> Num:
        # >>> SOLUTION
        return self * other
        # <<< SOLUTION

    # --- step 2
    def pass_back(self) -> None:
        # >>> SOLUTION
        for parent, slope in zip(self.parents, self.slopes):
            parent.grad += self.grad * slope  # += and not =: the parent may be used elsewhere, or twice right here
        # <<< SOLUTION

    # --- step 3 (and step 4: numbers that are used several times)
    def backward(self) -> None:
        # >>> SOLUTION
        # 1. find every number behind self, once, and count how often each is used as a parent
        uses = {self: 0}
        found = [self]
        todo = [self]
        while todo:
            num = todo.pop()
            for parent in num.parents:
                if parent not in uses:
                    uses[parent] = 0
                    found.append(parent)
                    todo.append(parent)
                uses[parent] += 1
        # 2. operation results start from 0 in every call; leaves keep what they have
        for num in found:
            if num.parents:
                num.grad = 0.0
        # 3. a number passes back when everything made from it has done so
        self.grad += 1.0
        ready = [self]
        while ready:
            num = ready.pop()
            num.pass_back()
            for parent in num.parents:
                uses[parent] -= 1
                if uses[parent] == 0:
                    ready.append(parent)
        # <<< SOLUTION

    # --- step 5
    def __neg__(self) -> Num:
        # >>> SOLUTION
        return self * -1.0
        # <<< SOLUTION

    def __sub__(self, other: Num | float) -> Num:
        # >>> SOLUTION
        return self + -as_num(other)
        # <<< SOLUTION

    def __rsub__(self, other: float) -> Num:
        """Python calls this for `5 - a`: `other` is the 5."""
        # >>> SOLUTION
        return -self + other
        # <<< SOLUTION

    def __truediv__(self, other: Num | float) -> Num:
        # >>> SOLUTION
        return self * as_num(other) ** -1
        # <<< SOLUTION

    def __rtruediv__(self, other: float) -> Num:
        """Python calls this for `5 / a`: `other` is the 5."""
        # >>> SOLUTION
        return self**-1 * other
        # <<< SOLUTION

    def __pow__(self, n: float) -> Num:
        # >>> SOLUTION
        return Num(self.value**n, [self], [n * self.value ** (n - 1)])
        # <<< SOLUTION

    def exp(self) -> Num:
        # >>> SOLUTION
        e = math.exp(self.value)
        return Num(e, [self], [e])  # exp is its own slope
        # <<< SOLUTION

    def tanh(self) -> Num:
        # >>> SOLUTION
        t = math.tanh(self.value)
        return Num(t, [self], [1.0 - t * t])
        # <<< SOLUTION


# --- step 6
def fit_line(xs: list[float], ys: list[float], steps: int, lr: float) -> tuple[float, float, list[float]]:
    # >>> SOLUTION
    w, b = Num(0.0), Num(0.0)
    losses = []
    for _ in range(steps):
        w.grad = b.grad = 0.0  # the leaves live on, and backward only ever adds to them
        loss = sum((w * x + b - y) ** 2 for x, y in zip(xs, ys)) / len(xs)
        loss.backward()
        w.value -= lr * w.grad  # the VALUE moves; w = w - lr * w.grad would make w a result with a history
        b.value -= lr * b.grad
        losses.append(loss.value)  # the float, not the Num: a kept Num keeps its whole graph
    return w.value, b.value, losses
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Costs: every operation O(1) time and memory. `backward` is O(number of operations behind the result): each number is
#   found once and passes back once. Memory: every intermediate number stays alive as long as the result does, because
#   the result holds its parents, they hold theirs, and so on. That is why training needs more memory than inference.
# Other right orders. Every number is made after its parents, so "newest first" is a valid order too: give each Num a
#   serial number, collect all numbers behind the result, and go through them from the highest serial to the lowest. A
#   third way is a depth-first walk that writes a number down after its parents, read backwards. It is the shortest to
#   write with recursion, and that is the version that dies on a chain of about 1000 operations.
# Why the order matters: `pass_back` sends on the gradient a number has NOW. If one of its users comes later, the
#   parents never hear of that part. Going back twice through the same number is just as wrong: the first part is then
#   sent twice. Following every path from the result to a leaf separately gives the right answer, but 20 times
#   `y = y + y` has 2 ** 20 paths and 20 operations.
# Common bugs: `=` for `+=` in `pass_back` (x * x gets half of its gradient); `parent in some_list` to test "found
#   already", which makes backward quadratic; `5 - a` computed as `a - 5`; tanh built from exp, which overflows for
#   large inputs; forgetting to reset w.grad between the rounds of `fit_line`.
# What PyTorch does differently:
#   - A node of its graph is an operation on whole tensors. It does not store slopes (for a matrix product that would be
#     an enormous table) but the inputs or outputs it needs to compute "gradient times slope" directly.
#   - Its engine counts the uses first and goes back when a count reaches 0, as here.
#   - It drops the saved tensors after one `backward` (so that a second call raises an error unless you asked it to
#     keep them), and it does not keep `.grad` on results in the middle unless you call `retain_grad()`.
# Follow-up questions: "second derivatives?" (the slopes would have to be `Num` themselves, so that the way back is
#   recorded too: this is what create_graph=True does). "Why backwards?" (one pass gives the gradient of one result for
#   all inputs; going forwards gives one input at a time). Next: np12 does this by hand for matrices, pt04 asks what
#   PyTorch's own graph records.
# <<< HIDE
