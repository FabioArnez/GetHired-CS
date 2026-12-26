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
`backward()`, no gradient by hand and no optimiser. x is one and the same leaf from the first step to the last.
"""

from __future__ import annotations

import torch


def locate(
    posts: torch.Tensor, distances: torch.Tensor, height: float, start: float, lr: float, steps: int
) -> float:
    x = torch.tensor(start, dtype=posts.dtype, requires_grad=True)  # (), the only leaf that asks for a gradient
    for _ in range(steps):
        reach = torch.sqrt((x - posts) ** 2 + height**2)  # (n,)
        loss = ((reach - distances) ** 2).mean()  # ()
        # 1. walk the record back, so that x.grad holds the gradient
        # TODO: your code here
        raise NotImplementedError
        # 2. move x against its gradient: outside the record, and in place
        # TODO: your code here
        raise NotImplementedError
        # 3. make x.grad ready for the next round
        # TODO: your code here
        raise NotImplementedError
    return x.item()
