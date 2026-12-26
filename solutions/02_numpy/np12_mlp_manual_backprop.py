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

# >>> HIDE
HINTS = [
    "Work backwards from the loss. For mean softmax cross-entropy the gradient w.r.t. the logits "
    "is (p - onehot(y)) / N, where p = softmax(logits). Don't forget the 1/N from the mean.",
    "A linear layer out = inp @ W + b sends dout back as: dW = inp.T @ dout, db = dout.sum(0), "
    "dinp = dout @ W.T. Check each shape against the parameter's shape.",
    "ReLU passes the gradient only where its input was positive: dh = da * (h > 0). "
    "So the cache needs X, h (or the mask), a, and the softmax probabilities (or log-probs) plus y.",
    "Stable log-softmax: z = logits - logits.max(1, keepdims=True); logp = z - log(sum(exp(z))). "
    "The loss is -logp[np.arange(N), y].mean().",
]
# <<< HIDE


def init_params(d_in: int, hidden: int, n_classes: int, rng: np.random.Generator) -> dict[str, np.ndarray]:
    """He-initialised weights, zero biases (given)."""
    return {
        "W1": rng.normal(0.0, np.sqrt(2.0 / d_in), size=(d_in, hidden)),
        "b1": np.zeros(hidden),
        "W2": rng.normal(0.0, np.sqrt(1.0 / hidden), size=(hidden, n_classes)),
        "b2": np.zeros(n_classes),
    }


def forward(params: dict[str, np.ndarray], X: np.ndarray, y: np.ndarray) -> tuple[float, dict]:
    # >>> SOLUTION
    N = X.shape[0]
    h = X @ params["W1"] + params["b1"]  # (N, H)
    a = np.maximum(h, 0.0)  # (N, H)
    logits = a @ params["W2"] + params["b2"]  # (N, C)

    # Stable log-softmax: shift by the row max so every exponent is <= 0.
    z = logits - logits.max(axis=1, keepdims=True)
    log_probs = z - np.log(np.exp(z).sum(axis=1, keepdims=True))  # (N, C)
    loss = -log_probs[np.arange(N), y].mean()

    cache = {"X": X, "y": y, "h": h, "a": a, "probs": np.exp(log_probs)}
    return float(loss), cache
    # <<< SOLUTION


def backward(params: dict[str, np.ndarray], cache: dict) -> dict[str, np.ndarray]:
    # >>> SOLUTION
    X, y, h, a, probs = cache["X"], cache["y"], cache["h"], cache["a"], cache["probs"]
    N = X.shape[0]

    # d loss / d logits = (softmax - onehot) / N   -- the 1/N comes from the mean over the batch.
    dlogits = probs.copy()  # copy: do not corrupt the cache if backward is called twice
    dlogits[np.arange(N), y] -= 1.0
    dlogits /= N  # (N, C)

    dW2 = a.T @ dlogits  # (H, C)
    db2 = dlogits.sum(axis=0)  # (C,)  bias is broadcast over the batch -> sum over the batch
    da = dlogits @ params["W2"].T  # (N, H)
    dh = da * (h > 0)  # ReLU gate; relu'(0) = 0
    dW1 = X.T @ dh  # (D, H)
    db1 = dh.sum(axis=0)  # (H,)
    return {"W1": dW1, "b1": db1, "W2": dW2, "b2": db2}
    # <<< SOLUTION


def predict(params: dict[str, np.ndarray], X: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    a = np.maximum(X @ params["W1"] + params["b1"], 0.0)
    return np.argmax(a @ params["W2"] + params["b2"], axis=1)  # softmax is monotone: argmax of logits
    # <<< SOLUTION


def train(
    X: np.ndarray, y: np.ndarray, hidden: int, lr: float, n_steps: int, rng: np.random.Generator
) -> tuple[dict[str, np.ndarray], list[float]]:
    # >>> SOLUTION
    params = init_params(X.shape[1], hidden, int(y.max()) + 1, rng)
    losses: list[float] = []
    for _ in range(n_steps):
        loss, cache = forward(params, X, y)
        grads = backward(params, cache)
        for name in params:
            params[name] -= lr * grads[name]  # in place: the dict keeps pointing at the same arrays
        losses.append(loss)
    return params, losses
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: forward and backward are each O(N (D H + H C)) time; the cache is O(N (D + H + C))
#   memory. Backward costs about twice the forward (two matmuls per linear layer instead of one):
#   this is the usual "backward ~ 2x forward" rule of thumb for FLOP estimates.
# * Where the famous formula comes from: loss_n = -z_{n,y} + logsumexp(z_n), and
#   d logsumexp / dz = softmax(z). So dloss_n/dz_n = softmax(z_n) - onehot(y_n). The mean over the
#   batch adds the 1/N. Forgetting it makes the gradient N times too large (and the learning rate
#   silently batch-size dependent) -- the test that duplicates the batch catches exactly that.
# * Linear-layer rule, derived by shapes: out = inp @ W + b. dW must be (D_in, D_out), and the only
#   product of inp (N, D_in) and dout (N, D_out) with that shape is inp.T @ dout. Likewise
#   dinp = dout @ W.T. The bias is broadcast across the batch, so its gradient sums over the batch.
# * Common bugs: forgetting the ReLU mask; using the mask of `a` computed after in-place changes;
#   modifying the cached probabilities in place (a second backward call then gives wrong grads);
#   computing log(softmax) naively (log(0) = -inf for confident wrong predictions).
# * Gradient checking (np13): central differences in float64 with eps ~ 1e-6 give relative errors
#   ~1e-8 or better here. In float32 you would see ~1e-3 and could not tell a bug from roundoff.
#   Kinks (h exactly 0) can make the numerical gradient disagree; with random data it never happens.
# Follow-ups
#   - "Add L2 weight decay": loss += 0.5 * lam * (|W1|^2 + |W2|^2); grads W += lam * W (not biases).
#   - "Why He init?": keeps Var(h) ~ Var(x) through ReLU layers (ReLU zeroes half the mass, so the
#     variance is doubled with 2/fan_in). Zero init of W1 would make every hidden unit identical
#     forever (symmetry is never broken).
#   - "Mini-batch SGD?": sample an index batch each step; the gradient is an unbiased estimate of
#     the full-batch gradient because of the 1/N mean.
#   - "Softmax + CE vs sigmoid + BCE for 2 classes?": equivalent model family; with 2 logits only
#     their difference matters.
# Related: np13 (gradient checking), np14 (batch norm backward), np02 (stable softmax).
# <<< HIDE
