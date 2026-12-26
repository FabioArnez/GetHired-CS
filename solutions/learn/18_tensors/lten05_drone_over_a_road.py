"""lten05 · A Drone Above a Road  (easy · 8 min)

Lesson: What autograd records (learn/18_tensors)
Kind: complete the missing lines.

Problem
-------
A drone hovers at a known `height` above a straight road, over the unknown position x. Post i stands beside the road at
posts[i] and has measured the straight distance to the drone, distances[i]. For a guess x, the distance would be

    reach[i] = sqrt((x - posts[i]) ** 2 + height ** 2)

and the loss is the mean of (reach[i] - distances[i]) ** 2.

Start at x = `start` and take `steps` steps of gradient descent, x <- x - lr * (gradient of the loss at x). Return
the last x as a Python float. The loss is given; you write what happens after it.

Examples
--------
    posts = [0, 4],  distances = [5, 3],  height = 3,  lr = 0.5
    start = 0,  steps = 1    ->  0.8      (the gradient at 0 is -1.6)
    start = 0,  steps = 200  ->  4.0      (3-4-5 triangle: the drone is above the second post)

Shapes
------
posts, distances (n,)  ->  a float

Aim for
-------
`backward()`, no gradient by hand and no optimizer. x is one and the same leaf from the first step to the last.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Which three things follow the loss in every round? Walk back, move x, empty x.grad.",
    "`loss.backward()` puts the gradient into `x.grad`.",
    "The update must not be recorded, and x must stay the same tensor: an in-place change inside "
    "`with torch.no_grad():`.",
    "`backward()` adds to `x.grad`. Without `x.grad = None` the second step uses the first gradient again.",
]
# <<< HIDE


def locate(
    posts: torch.Tensor, distances: torch.Tensor, height: float, start: float, lr: float, steps: int
) -> float:
    x = torch.tensor(start, dtype=posts.dtype, requires_grad=True)  # (), the only leaf that asks for a gradient
    for _ in range(steps):
        reach = torch.sqrt((x - posts) ** 2 + height**2)  # (n,)
        loss = ((reach - distances) ** 2).mean()  # ()
        # 1. walk the record back, so that x.grad holds the gradient
        # >>> SOLUTION
        loss.backward()
        # <<< SOLUTION
        # 2. move x against its gradient: outside the record, and in place
        # >>> SOLUTION
        with torch.no_grad():
            x -= lr * x.grad
        # <<< SOLUTION
        # 3. make x.grad ready for the next round
        # >>> SOLUTION
        x.grad = None
        # <<< SOLUTION
    return x.item()


# >>> HIDE
# Notes
# -----
# Complexity: O(n) time per step, forward and backward alike; O(n) memory for the kept values, freed by backward().
# By hand the gradient is the mean of 2 * (reach - distances) * (x - posts) / reach. PyTorch found it from the record.
# Three mistakes, three symptoms:
#   no step 3                 the first step is right and all later ones are wrong (old gradients are in the total);
#   x = x - lr * x.grad       x is a result and no leaf any more, so x.grad is None in the next round;
#   x -= ... without no_grad  an error at once: a leaf that requires a gradient is changed in place.
# Descent finds a point where the slope is 0, not always the best one. With a single post at 0 the positions 4 and -4
#   explain the distance equally well, and the start decides. Exactly above the post the slope is 0 and x never moves.
# <<< HIDE
