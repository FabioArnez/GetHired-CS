"""np12 · Two-Layer MLP with Manual Backprop  (hard · 40 min)

Skills: chain rule on matrices, caching activations, softmax cross-entropy gradient   Similar: CS231n assignment 1
Why it matters: "write the backward pass of a small network without autograd" is a classic
research-engineer screen. It checks that you can push shapes through the chain rule, that you
know the (softmax - onehot) / N shortcut, and that you can then train the thing you derived.

Problem
-------
The parameters live in a dict of float64 arrays:

    W1 (D, H)   b1 (H,)   W2 (H, C)   b2 (C,)

For a batch X (N, D) with integer labels y (N,) in [0, C) the model is

    h      = X @ W1 + b1                              (N, H)
    a      = relu(h)                                  (N, H)
    logits = a @ W2 + b2                              (N, C)
    loss   = mean over n of  -log softmax(logits[n])[y[n]]   (a float)

Implement:

  * forward(params, X, y) -> (loss, cache)
        loss as a Python float; cache holds whatever backward needs (the tests never look
        inside it). The log-softmax must be numerically stable: logits of size 1e4 must not
        overflow.
  * backward(params, cache) -> grads
        dict with keys "W1", "b1", "W2", "b2": the gradient of the loss with respect to each
        parameter, same shape as the parameter. Use relu'(0) = 0 (PyTorch's convention).
  * predict(params, X) -> (N,) int array: the argmax of the logits.
  * train(X, y, hidden, lr, n_steps, rng) -> (params, losses)
        params = init_params(D, hidden, C, rng) with C = y.max() + 1, then n_steps of
        full-batch gradient descent (p -= lr * grad for every parameter). `losses` is the list
        of the n_steps losses, each computed before its update.

`init_params` is given (He initialisation for W1, zero biases).

Examples
--------
    params = init_params(2, 16, 3, np.random.default_rng(0))
    loss, cache = forward(params, X, y)      # X (N, 2), y (N,) in {0, 1, 2}
    grads = backward(params, cache)          # grads["W1"].shape == (2, 16)
    # with all-zero W2 and b2 the logits are 0, so loss == log(3)

Shapes
------
    dlogits (N, C) -> dW2 = a.T @ dlogits (H, C), db2 (C,), da = dlogits @ W2.T (N, H)
    dh = da * (h > 0) (N, H) -> dW1 = X.T @ dh (D, H), db1 (H,)

Aim for
-------
No loops over samples. Derive dlogits on paper first and say it out loud:
dL/dlogits = (softmax(logits) - onehot(y)) / N.
"""

from __future__ import annotations

import numpy as np


def init_params(d_in: int, hidden: int, n_classes: int, rng: np.random.Generator) -> dict[str, np.ndarray]:
    """He-initialised weights, zero biases (given)."""
    return {
        "W1": rng.normal(0.0, np.sqrt(2.0 / d_in), size=(d_in, hidden)),
        "b1": np.zeros(hidden),
        "W2": rng.normal(0.0, np.sqrt(1.0 / hidden), size=(hidden, n_classes)),
        "b2": np.zeros(n_classes),
    }


def forward(params: dict[str, np.ndarray], X: np.ndarray, y: np.ndarray) -> tuple[float, dict]:
    # TODO: your code here
    raise NotImplementedError


def backward(params: dict[str, np.ndarray], cache: dict) -> dict[str, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def predict(params: dict[str, np.ndarray], X: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def train(
    X: np.ndarray, y: np.ndarray, hidden: int, lr: float, n_steps: int, rng: np.random.Generator
) -> tuple[dict[str, np.ndarray], list[float]]:
    # TODO: your code here
    raise NotImplementedError
