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
        # TODO: your code here
        raise NotImplementedError

    def __radd__(self, other: float) -> Num:
        """Python calls this for `2 + a`: `other` is the 2."""
        # TODO: your code here
        raise NotImplementedError

    def __mul__(self, other: Num | float) -> Num:
        # TODO: your code here
        raise NotImplementedError

    def __rmul__(self, other: float) -> Num:
        # TODO: your code here
        raise NotImplementedError

    # --- step 2
    def pass_back(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    # --- step 3 (and step 4: numbers that are used several times)
    def backward(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    # --- step 5
    def __neg__(self) -> Num:
        # TODO: your code here
        raise NotImplementedError

    def __sub__(self, other: Num | float) -> Num:
        # TODO: your code here
        raise NotImplementedError

    def __rsub__(self, other: float) -> Num:
        """Python calls this for `5 - a`: `other` is the 5."""
        # TODO: your code here
        raise NotImplementedError

    def __truediv__(self, other: Num | float) -> Num:
        # TODO: your code here
        raise NotImplementedError

    def __rtruediv__(self, other: float) -> Num:
        """Python calls this for `5 / a`: `other` is the 5."""
        # TODO: your code here
        raise NotImplementedError

    def __pow__(self, n: float) -> Num:
        # TODO: your code here
        raise NotImplementedError

    def exp(self) -> Num:
        # TODO: your code here
        raise NotImplementedError

    def tanh(self) -> Num:
        # TODO: your code here
        raise NotImplementedError


# --- step 6
def fit_line(xs: list[float], ys: list[float], steps: int, lr: float) -> tuple[float, float, list[float]]:
    # TODO: your code here
    raise NotImplementedError
