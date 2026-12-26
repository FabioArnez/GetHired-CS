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


class WindowCache:
    def __init__(self, window: int, key_size: int, value_size: int):
        # TODO: your code here
        raise NotImplementedError

    def append(self, key: torch.Tensor, value: torch.Tensor) -> None:
        # TODO: your code here
        raise NotImplementedError

    def lookup(self, query: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
