"""latt10 · A Cache with a Short Memory  (medium · 15 min)

Lesson: Generating quickly: caches and shared heads (learn/20_transformers)
Kind: write it yourself.

Problem
-------
One query head writes a very long text and looks back only at the last `window` tokens. Write its cache: an object that holds
the keys and values of these tokens and never grows, however many tokens arrive.

`WindowCache(window, key_size, value_size)` has two methods:

  * `append(key, value)`: a new token arrives. `key` has shape (key_size,), `value` has shape (value_size,). If the cache is
    full, the oldest token is forgotten. Returns nothing. The caller may overwrite `key` and `value` afterwards, and the
    cache must not notice.
  * `lookup(query)`: `query` has shape (key_size,). Every token in the cache gets the score `key . query`, softmax over the
    tokens in the cache turns the scores into shares, and the mixture of the values in these shares is returned, shape
    (value_size,). With an empty cache the result is a vector of zeros. A lookup does not change the cache.

Examples
--------
    cache = WindowCache(window=2, key_size=1, value_size=1)
    cache.lookup([1])                 ->  [0]          # nothing stored yet
    cache.append([0], [10])
    cache.lookup([1])                 ->  [10]         # a single token gets the share 1
    cache.append([0], [20])
    cache.lookup([1])                 ->  [15]         # equal scores, equal shares
    cache.append([0], [40])
    cache.lookup([1])                 ->  [30]         # the 10 is forgotten: the mean of 20 and 40

Constraints
-----------
`window` is at least 1. All numbers are float32. After any number of tokens the object holds at most `window` keys and values.

Aim for
-------
`append` in O(key_size + value_size) time, without moving the tokens that stay.
"""

from __future__ import annotations

import torch

# >>> HIDE
HINTS = [
    "Reserve the memory once: `torch.zeros(window, key_size)` and the same for the values. Writing into a row copies the "
    "numbers, so the caller may do with theirs what they like.",
    "Count the tokens that have arrived. Which row does token number t take, when the rows are used in turn? After the last "
    "row comes the first one again.",
    "Row `t % window` is free, or it holds the oldest token. So `append` overwrites that row and adds 1 to the count.",
    "Before the buffer is full, only the first `min(count, window)` rows hold tokens. A row of zeros would get a share as "
    "well, so leave the others out before the softmax. The order of the rows does not matter for a mixture.",
]
# <<< HIDE


class WindowCache:
    def __init__(self, window: int, key_size: int, value_size: int):
        # >>> SOLUTION
        self.keys = torch.zeros(window, key_size)
        self.values = torch.zeros(window, value_size)
        self.count = 0  # tokens that have arrived so far, forgotten ones included
        # <<< SOLUTION

    def append(self, key: torch.Tensor, value: torch.Tensor) -> None:
        # >>> SOLUTION
        row = self.count % len(self.keys)  # a free row, or the row of the oldest token
        self.keys[row] = key  # writes the numbers into the buffer: a copy
        self.values[row] = value
        self.count += 1
        # <<< SOLUTION

    def lookup(self, query: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        used = min(self.count, len(self.keys))  # rows that hold a token
        if used == 0:
            return torch.zeros(self.values.shape[1])
        scores = self.keys[:used] @ query  # (used, key_size) @ (key_size,) -> (used,)
        return scores.softmax(dim=0) @ self.values[:used]  # (used,) @ (used, value_size) -> (value_size,)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# Complexity: O(key_size + value_size) per append, O(window * (key_size + value_size)) per lookup, and the same memory for
#   ever. Concatenating and cutting off the oldest row gives the same results and copies the whole cache for every token.
# The twist: two things. Rows are reused in turn (a ring buffer), and a buffer that is not full yet has rows that hold no token.
#   A row of zeros is not harmless: its score is 0, and exp(0) = 1 gives it a share.
# The rows are out of order once the buffer has gone round. For a mixture this does not matter. So whatever the model knows
#   about positions has to be put into a key before it is stored (a rotation by its place in the text), or the place of each row
#   has to be remembered as well (for a bias by distance).
# What is lost: a token that has left the window can still have an influence, but only through the results of the tokens that
#   saw it, in deeper layers.
# In a real layer the buffer has axes for the batch and the heads in front. Beam search and other methods that continue one text
#   in several ways need a copy of the buffer for each branch, because append changes it in place.
# <<< HIDE
