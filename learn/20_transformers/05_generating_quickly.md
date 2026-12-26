+++
id = "att5"
title = "Generating quickly: caches and shared heads"
minutes = 50
tier = "core"
requires = ["att2"]
leads_to = ["ar08", "ar09"]
summary = "Say what a language model computes again at every step, store what never changes, and work out the memory this takes."
+++

**After this lesson you can** say which results a language model computes again and again while it writes, store those that
never change, give new tokens the right positions and the right mask, and work out how much memory the store takes.

## Start with a guess

A language model reads a text and returns scores for the next token. The chosen token is put behind the text, and the
model reads again. Guess first; a wrong answer is fine.

::: predict
How many tokens does the model read in all?

```python
text = [7, 2, 9]               # the prompt: three tokens
read = 0
for step in range(4):
    read += len(text)          # the model reads the whole text ...
    text.append(0)             # ... and one new token is put behind it
print(read)
```

3 + 4 + 5 + 6 = 18 tokens, to write four. The prompt alone was read four times.
:::

## What is computed again

Writing n tokens in this way, starting from a single one, sends 1 + 2 + ... + n = n * (n + 1) / 2 tokens through the
model. For n = 1000 that is 500 500 tokens for 1000 results, and twice the length means four times the work.

Most of it is repetition. In attention every token has a **query** (what it looks for), a **key** (what it is found by) and
a **value** (what it hands over). In a model that writes, nobody looks ahead: the query at place i is compared only with
the keys at places 0 to i. Here is the table of scores when a fifth token has arrived:

```text
              key 0   key 1   key 2   key 3  |  key 4
query 0         x       .       .       .    |    .
query 1         x       x       .       .    |    .        x  compared
query 2         x       x       x       .    |    .        .  hidden: the key comes later
query 3         x       x       x       x    |    .
---------------------------------------------+---------
query 4         x       x       x       x    |    x        the only new row
```

The new column is hidden from all old rows. So no earlier token notices that a token was added. Its result in this layer
stays as it was, so its input to the next layer stays as it was, and so do its key and its value there, through all
layers. **Appending never changes a key or a value of an earlier place.**

New is the last row. It needs the query of the new token, all keys and all values. So one keeps the keys and values of all
places so far, for every layer. This store is the **KV cache**. For a new token, every layer then does three things:

1. **Project**: compute the query, the key and the value of the new token only.
2. **Store**: put the key and the value into the cache.
3. **Look up**: compare the query with all stored keys, and mix all stored values.

The other parts of the model treat each token on its own, so they run for the new token alone.

::: trace table=keys
One query head and three tokens, one after the other. To keep the numbers whole, softmax is left out, and easy rules
replace the trained matrices: the query is the token itself, the key is the token with its two numbers swapped, the value
is their sum. `keys` and `values` are the cache.

```python
import torch

tokens = torch.tensor([[1, 2], [3, 0], [1, 1]])
keys = torch.zeros(3, 2, dtype=torch.int64)
values = torch.zeros(3, dtype=torch.int64)
for t in range(3):
    query = tokens[t]
    keys[t] = query.flip(0)
    values[t] = query.sum()
    scores = keys[:t + 1] @ query  #? scores
    result = int(scores @ values[:t + 1])
```

Each round wrote one row of `keys` and one cell of `values`, and read all rows so far. No round touched a row that was
already there, and no old query was needed again.
:::

::: quiz
A language model writes one token at a time, and no token can see later ones. Which results of the earlier tokens must be
kept in each attention layer, so that a new token can be handled without reading the text again?

- [ ] Queries, keys and values :: One of the three is never used again. Who would ask with the query of an earlier token?
- [ ] The shares (attention weights) of the earlier tokens :: They say how the earlier tokens mixed. The new token needs shares of its own. What are they computed from?
- [x] Keys and values :: The new query is compared with all keys, and its shares mix all values. An old query has had its answer.
- [ ] The results of the earlier tokens in this layer :: They were passed on to the next layer long ago. The new token mixes values, not results.
:::

## What a cache saves, and what it does not

For 1000 tokens, written one by one:

| | tokens sent through the model | comparisons of a query with a key, per head and layer |
|---|---|---|
| the whole text each time | 500 500 | 167 167 000 |
| with a cache | 1000 | 500 500 |

A step is cheap now, but its cost still grows with the text: the 900th token compares its query with 900 keys, and all of
them have to be read from memory.

```python run
import time
import torch

torch.manual_seed(0)
n, dim = 1000, 256
x = torch.randn(n, dim)                                 # (time, dim): tokens that arrive one by one
to_query, to_key, to_value = torch.randn(3, dim, dim) / dim

start = time.perf_counter()
again = []
for t in range(n):
    k, v = x[:t + 1] @ to_key, x[:t + 1] @ to_value     # (t + 1, dim): every token again
    shares = torch.softmax(k @ (x[t] @ to_query), dim=0)
    again.append(shares @ v)                            # (dim,)
print(f"whole text each time: {(time.perf_counter() - start) * 1000:.0f} ms")

start = time.perf_counter()
keys, values, cached = torch.zeros(n, dim), torch.zeros(n, dim), []
for t in range(n):
    keys[t], values[t] = x[t] @ to_key, x[t] @ to_value     # the new token only
    shares = torch.softmax(keys[:t + 1] @ (x[t] @ to_query), dim=0)
    cached.append(shares @ values[:t + 1])                  # (dim,)
print(f"with a cache:         {(time.perf_counter() - start) * 1000:.0f} ms")
print("largest difference:  ", (torch.stack(again) - torch.stack(cached)).abs().max().item())
```

The results agree up to rounding. That is the test for every cache: **it may change the time and never the result.**

## Several new tokens at once: count from the start of the text

The tokens of a prompt are all known, so they are sent through together (the **prefill**), before the writing begins, one
token at a time (the **decoding**). Later, too, several new tokens may come at once, for example the next message in a
conversation. Then two things must be counted from the start of the text and not from the start of the new piece:

- **Positions.** With 100 tokens in the cache, the first new token stands at place 100, not at 0. This number goes to
  whatever tells the model about order (see the lesson "Telling positions apart").
- **The mask.** The table of scores is no longer square. It has a row for every new token, and a column for every stored
  **and** every new one. Within the new piece, still nobody looks ahead.

::: hand show=allowed labels=allowed[query,key]
The cache holds the tokens at places 0 and 1. Three new tokens arrive together, at places 2, 3 and 4. `allowed` has one row
for each new query and one column for each key, first the stored ones, then the new ones. No token may look at a later one;
a token may look at itself. At the start every cell is allowed (T). Click every cell that has to be **blocked**, in reading
order: upper rows first, and from left to right within a row. You are finished when no such cell is left.

```python
import torch

query = ["q2", "q3", "q4"]
key = ["k0", "k1", "k2", "k3", "k4"]
allowed = torch.ones(3, 5, dtype=torch.bool)
for r in range(3):
    for place in range(5):
        if place > 2 + r:
            allowed[r, place] = False  #! pick allowed[r, place]
```

Both stored columns stay open for every new token, and the triangle of blocked cells sits at the right end. A triangle that
starts at the upper left corner of the table would have hidden most of the cache.
:::

A single new token needs no mask: everything stored comes before it. So a wrong mask can go unnoticed as long as tokens come
one at a time.

::: quiz
A language model writes good text as long as it reads the whole text again at every step. With a new KV cache the first
written token is right, and everything after it is nonsense. The prompt is sent through in one piece, then token by token.
Which mistake fits?

- [ ] The queries of the prompt were not stored :: They are not needed. A query that has been answered is never used again.
- [x] The tokens of every call are numbered from 0 :: That is right for the prompt, so the first prediction is right. After that, every new token claims to stand at place 0.
- [ ] No mask is used when a single token is sent :: A single new token may see everything stored and itself. What would there be to hide?
- [ ] The cache is stored with fewer digits than before :: Rounding shifts scores a little and now and then changes a close choice. It does not ruin everything from the second token on.
:::

## What a cache weighs

A cache trades time for memory, and it is a lot of memory. Build the number up, for a model with 24 layers of 16 heads, and
64 numbers per key:

| what is stored | size |
|---|---|
| one token, one head: a key and a value | 2 * 64 = 128 numbers |
| all 16 heads | 2048 numbers |
| all 24 layers | 49 152 numbers |
| at 2 bytes per number | about 98 KB for every token |
| a text of 8000 tokens | 0.79 GB |
| 32 such texts at the same time | 25 GB |

Every factor enters once, so doubling any of them doubles the cache. The memory also limits the speed: each new token has
to read the whole cache of its text.

::: predict
A small model with 3 layers. How many numbers does its cache hold?

```python
import torch

layers = []
for _ in range(3):
    keys = torch.zeros(2, 4, 10, 5)        # (batch, heads, tokens, head size)
    values = torch.zeros(2, 4, 10, 5)
    layers.append((keys, values))
print(sum(t.numel() for pair in layers for t in pair))
```

One tensor holds 2 * 4 * 10 * 5 = 400 numbers. Every layer has two of them, which gives 800, and three layers give 2400.
If you wrote 1200, you left out either the keys or the values.
:::

## Fewer heads for keys and values

One factor can be made smaller without a shorter text: the number of heads that have keys and values of their own. Several
query heads then share one:

```text
query heads               0  1  2  3  4  5
head for keys, values     0  0  0  1  1  1         2 groups of 3
```

Every query head still asks its own question and gets its own shares. It only looks into a store that it shares with its
neighbours. The two extremes have names:

- As many key-value heads as query heads: ordinary **multi-head attention**.
- One for all query heads: **multi-query attention**, the smallest cache.
- Anything between is **grouped-query attention**.

With 4 key-value heads in place of 16, the 25 GB above become 6.3 GB. The price is freedom: heads of one group can no longer
look for different features of a token. How far one can go without losing quality is a matter of trial, and a few groups are a
common compromise.

::: quiz
An attention layer has 32 query heads, and groups of 4 query heads share one head of keys and values. Compared with 32
separate heads for everything, what is 4 times smaller?

- [ ] The number of scores that are computed :: Each of the 32 query heads still compares its own queries with the keys of its group.
- [ ] The number of parameters of the layer :: The matrices for keys and values shrink. What about those for the queries and for the output?
- [ ] The width of the output :: Every query head still returns a result of its own, and all 32 are laid side by side.
- [x] The KV cache :: 8 heads of keys and values are stored in place of 32. Each has the same size as before.
:::

## Where the cache lives

The first idea is to concatenate: old keys and new key become a new tensor. That is easy to get right, and an older cache
stays valid, which helps when one text is continued in two ways. But every step copies the whole cache, and that is
1 + 2 + ... + n once more, this time in copies.

So one often reserves a buffer for the longest text and writes each new key into the next free row, as the trace did. Nothing
is copied. In return, the length must be known beforehand, and writing changes the cache in place: two continuations need two
buffers.

Some models look back only at the last few thousand tokens. Such a **sliding window** needs only as many rows as the window
is long. When the buffer is full, the newest token takes the row of the oldest:

::: predict
Seven tokens, a buffer with room for four. Which places does the buffer hold at the end?

```python
buffer = [None] * 4
for place in range(7):
    buffer[place % 4] = place
print(buffer)
```

Places 0 to 3 fill the buffer. Then 4, 5 and 6 take the rows of 0, 1 and 2, so it holds `[4, 5, 6, 3]`: the last four places,
but not in their order. The mixture does not mind, because it is a sum. But a position must always be counted in the text,
never in the buffer.
:::

The memory stops growing, and the model can no longer look directly at what has left the window.

## Your turn

::: arrange
The simplest cache: the average of all prices so far, without reading old prices again. Print it after the last price.

```python
import torch
prices = torch.tensor([4.0, 8.0, 3.0, 5.0])
kept = torch.zeros(2)
for price in prices:
    kept[0] += price
    kept[1] += 1
    average = kept[0] / kept[1]
print(average.item())
```
:::

::: exercise latt09 complete
A trained model has a set of keys for every query head. Turn its table of weights into one for shared heads, by averaging
within each group.
:::

::: exercise latt10 write
A cache for one query head that remembers only the last few tokens and never grows.
:::

::: explain
Why may a language model store the keys and values of earlier tokens, while a model in which every token looks at the whole
text, in both directions, may not?
---
In a language model no token sees later ones, so a new token changes nothing for the earlier ones: their results, and with
them their keys and values in the next layer, stay the same. If every token sees the whole text, the new token changes the
result of all others in the first layer, and so their keys and values in every layer after it. Everything would have to be
computed again.
:::

## How to recognise it

Think of a cache whenever a program reads a growing list again from the start: ask which results a new item can change, and
keep the rest. It does not help in training, where the whole text is known and all places are computed at once.

Three questions that interviewers ask here:

- Why are keys and values stored, and queries not?
- How large is the cache of a given model, and which factor would you reduce?
- What has to be right when several new tokens arrive while the cache is not empty?

In the gym, "KV Cache for Incremental Decoding" (ar09) puts a cache into a full attention layer that takes new tokens in
pieces of any size. "Grouped-Query Attention" (ar08) asks for a layer with shared keys and values.
