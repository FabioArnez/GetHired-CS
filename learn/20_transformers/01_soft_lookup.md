+++
id = "att1"
title = "Attention is a soft lookup"
minutes = 50
tier = "core"
requires = ["vec1", "vec3", "ten1"]
leads_to = ["ar01", "np17"]
summary = "Compute one attention lookup by hand, name the shape of every step, and say why the scores are scaled and what it costs."
+++

**After this lesson you can** compute an attention lookup by hand for a few small vectors, say the shape of every
step, explain why the scores are divided by a square root, and say what a longer sequence costs.

## Start with a guess

A table lists the rent of a room by its size. Somebody asks for a size that is not in the table. Guess first; a wrong
answer is fine.

::: predict
What are the two lines?

```python
rent = {10: 300, 20: 500, 30: 700}
print(rent.get(24, "nothing"))

shares = {10: 0.0, 20: 0.5, 30: 0.5}
print(sum(shares[size] * rent[size] for size in rent))
```

A dict answers only if the key is there exactly, so the first line is `nothing`. The second line mixes the stored
answers: half of 500 and half of 700, which is 600.0. A question that was never stored still gets an answer.
:::

## From an exact lookup to a soft one

A dict holds pairs of a **key** and a **value**. You come with a **query**, and if the query equals a key, you get its
value. Everything else is a miss. That is of no use to a network: its queries and keys are vectors of fractions, two of
which are practically never equal, and "equal or not" gives no gradient from which it could learn.

A **soft lookup** asks "how well does each key fit?" in place of "which key is equal?". It takes three steps:

1. **Compare** the query with every key. Each key gets a number, its **score**.
2. **Share**: turn the scores into shares, positive numbers that add up to 1. A higher score gets a larger share.
3. **Mix**: multiply every value by its share and add them up.

This is **attention**: the shares say how much attention the query pays to each key. They are also called attention
weights.

**The score** is a dot product: multiply the two vectors position by position and add up. So query and key must have the
same length. The dot product is large when both have large numbers of the same sign in the same places, and negative when
they point in opposite directions. Size counts as well: if all numbers of a key are doubled, so is its score.

**The shares** come from softmax, `share_j = exp(score_j) / sum over all keys of exp(score)`. (The lesson "Numbers too
large, too small, too close" shows how to compute it safely; the library does.) One property is enough for this lesson:
**only differences count.** A score that is higher by 1 gets 2.7 times the share, one that is higher by 10 gets 22 000
times the share, and equal scores get equal shares.

::: trace
One query, three keys of length 2, three values of length 4. The loops do **compare** and **mix** key by key.

```python
import torch

query = torch.tensor([2., 1.])
keys = torch.tensor([[2., 0.], [1., 2.], [-12., 4.]])
values = torch.tensor([[10., 0., 4., 2.], [30., 8., 0., 6.],
                       [70., 5., 5., 5.]])
scores = torch.zeros(3)
for j in range(3):
    scores[j] = query @ keys[j]  #? scores[j].item()
shares = scores.softmax(dim=0)
mix = torch.zeros(4)
for j in range(3):
    mix = mix + shares[j] * values[j]  #? mix
```

Two keys fit equally well, so the result lies halfway between their values. The third key is 24 points behind, and its
share is far too small to be seen. The result is as long as a **value**, not as long as the query.
:::

Now look up three queries, one after the other.

::: hand show=queries,keys,table labels=table[asks,has]
Each row of `queries` is a query, each row of `keys` a key. `table` has one row per query (`q0`, `q1`, `q2`) and one
column per key (`k0` to `k3`). For query 0, then query 1, then query 2, find the key with the largest dot product and
click its cell in `table`: the row of the query, the column of the key. After each click the row is filled with the four
scores. You are finished when every query has its key.

```python
import torch

queries = torch.tensor([[1, 1], [-1, 0], [0, -2]])
keys = torch.tensor([[1, 1], [4, 3], [1, -2], [-3, 1]])
asks = ["q0", "q1", "q2"]
has = ["k0", "k1", "k2", "k3"]
table = torch.zeros(3, 4, dtype=torch.int64)
for i in range(3):
    row = keys @ queries[i]
    best = int(row.argmax())
    table[i] = row  #! pick table[i, best]
```

Key 0 is identical to query 0, and still key 1 wins with 7 against 2: it points in nearly the same direction, and its
numbers are larger. A dot product does not ask for equality.
:::

## Three roles for one vector

Where do queries, keys and values come from? In a transformer, the kind of model behind today's language models, there is
one vector per position of a sequence: `x`, of shape (time, dim). Every position wants to collect something from the
others. So the same vector has to play three roles:

- as a **query** it says what this position is looking for;
- as a **key** it says what this position can be found by;
- as a **value** it says what this position hands over when it is found.

These are different things: the word "it" may look for a noun without being one. So each role gets a matrix of its own,
and the three matrices are what is trained:

```text
x         (time, dim)
queries   x @ to_query   (time, dim) @ (dim, d)    ->  (time, d)
keys      x @ to_key     (time, dim) @ (dim, d)    ->  (time, d)    same d as the queries
values    x @ to_value   (time, dim) @ (dim, d_v)  ->  (time, d_v)  any length
```

If all three come from the same sequence, this is called **self-attention**. If the queries come from one sequence and
the keys and values from another (a translation looks into the original), it is **cross-attention**. Keys and values
always come together, one value for each key.

::: trace
Position 1 of a sequence with three positions looks up. The last line asks for the opposite score: position 2 as the
query, position 1 as the key.

```python
import torch

x = torch.tensor([[1., 0.], [2., 1.], [0., 3.]])
to_query = torch.tensor([[1., 0.], [0., 2.]])
to_key = torch.tensor([[0., 1.], [1., 0.]])
to_value = torch.tensor([[1., 0., 2., 0.], [0., 10., 0., 1.]])
query = x[1] @ to_query  #? query
keys = x @ to_key
values = x @ to_value
scores = keys @ query  #? scores
shares = scores.softmax(dim=0)
mix = shares @ values
reverse = (x[2] @ to_query) @ keys[1]  #? reverse.item()
```

Position 1 gives position 2 a score of 6, and position 2 gives position 1 a score of 12. The two directions are
independent, because a position asks with one matrix and is found with another. `shares @ values` is the mixture without
a loop: a product of (3,) and (3, 4), one share per row.
:::

::: quiz
To save parameters, someone uses the same matrix for queries and for keys in self-attention. What can the scores no
longer express?

- [ ] Nothing is lost, because training can find one matrix that does both jobs :: Write down the score of position i for position j, and the score of j for i. How do they differ if the matrix is the same?
- [ ] That a position looks at itself :: The score of a position for itself is then a sum of squares, so it is never negative. That is the easiest thing to express.
- [x] That position i needs position j much more than j needs i :: With one matrix both scores are the dot product of the same two vectors, so they are always equal. (The shares can still differ, because each position has its own sum.)
- [ ] That a value has another length than a key :: The values have their own matrix, and its width is free in either case.
:::

## Long vectors make extreme scores

Because only differences count, multiplying all scores by one factor changes the shares.

::: predict
Three scores, multiplied once by 0 and once by 100. What are the shares, rounded to two places? Two lines, each a list
such as `[0.25, 0.5, 0.25]`.

```python
import torch

scores = torch.tensor([1.0, 2.0, 4.0])
for factor in (0, 100):
    shares = (factor * scores).softmax(dim=0)
    print([round(s, 2) for s in shares.tolist()])
```

Times 0, all scores are equal, and so are the shares: `[0.33, 0.33, 0.33]`. Times 100, the last score is ahead by 200,
and it takes everything: `[0.0, 0.0, 1.0]`. With factor 1 the shares are 0.04, 0.11 and 0.84.
:::

So the size of the scores decides whether the lookup mixes or picks. And the size depends on the length of the vectors,
because a dot product is a sum with one term per position. Measure it: random queries and keys, ten keys for each query.

```python run
import torch

torch.manual_seed(0)
for length in (4, 64, 1024):
    q = torch.randn(1000, length)                 # (lookups, length): mean 0, standard deviation 1
    k = torch.randn(1000, 10, length)             # (lookups, keys, length)
    scores = torch.einsum("nd,nkd->nk", q, k)     # (lookups, keys)
    top = scores.softmax(dim=1).amax(dim=1).mean().item()
    calm = (scores / length ** 0.5).softmax(dim=1).amax(dim=1).mean().item()
    spread = scores.std().item()
    print(f"length {length:4d}  spread {spread:5.1f}  largest share {top:.2f}  scaled {calm:.2f}")
```

The spread (the standard deviation) of the scores is about 2, 8 and 32: **the square root of the length**. That is how
random sums behave: d independent terms with standard deviation 1 give a sum with standard deviation sqrt(d), because
some of the terms cancel. At length 1024 one key takes 97 per cent on average, although all vectors are random and no key
deserves it.

This harms training. The derivative of a share with respect to its own score is `share * (1 - share)`, which is about 0
when the share is close to 0 or to 1. Then queries and keys receive almost no gradient. The remedy is to **divide the
scores by the square root of the length d** before the shares are computed. The spread is then about 1 for every length,
and the largest share stays near 0.3 in all three rows.

The square root rests on an assumption that holds roughly at the start of training: independent entries with standard
deviation 1. Later, training may make the scores as large as it likes. Then a sharp lookup is learned and not an accident.

::: quiz
The queries and keys of a model have length 64. A colleague divides the scores by 64 and not by 8, "to be on the safe
side". What do the shares look like at the start of training?

- [x] Nearly equal for all keys, whatever the query :: The spread is about 8 before the division, so afterwards it is 8 / 64. Differences of about 0.1 give almost equal shares.
- [ ] One key gets nearly everything :: That needs large differences between the scores. Which way does a division by a larger number move them?
- [ ] The same as with 8, because softmax ignores a common factor :: Softmax ignores a common summand. A factor changes the differences.
- [ ] They no longer add up to 1 :: Softmax divides by its own sum, so its result adds up to 1 for any scores.
:::

## Many queries: a table of scores

Every query does its own lookup, and none of them needs the others. So all the lookups fit into tables. With 2 queries, 5
keys, vectors of length 4 and values of length 3:

```text
queries  (2, 4)        scores   (2, 5)     cell [i, j]: query i against key j
keys     (5, 4)        shares   (2, 5)     each ROW is one lookup and adds up to 1
values   (5, 3)        result   (2, 3)     row i: the mixture for query i
```

The number of queries survives to the end, the number of keys disappears in the mixture. The softmax runs **along the
keys**, that is along a row. Along the other axis the queries would compete for a key, and no error would tell you: check
which sums are 1.

::: predict
All scores are equal here: 2 queries, 5 keys. What are the three lines?

```python
import torch

scores = torch.zeros(2, 5)
values = torch.ones(5, 3)
shares = scores.softmax(dim=1)
print(round(shares[0].sum().item(), 2))
print(round(shares[:, 0].sum().item(), 2))
print(tuple((shares @ values).shape))
```

A row is one lookup over 5 equal keys: five shares of 0.2, together 1.0. A column holds what one key gets from the two
queries, 0.2 + 0.2 = 0.4, and nothing forces that to be 1. In the last line the 5 keys are summed over.
:::

A **batch** puts more axes in front, and the last two axes stay (queries, keys).

## What it costs

With T queries, S keys and vectors of length d, the scores need T * S * d multiplications, and mixing the values takes
as many again if they have length d too. The table of shares holds T * S numbers. In self-attention S is T:

- **Time grows with the square of the sequence length**: twice as many positions, four times the work.
- **The memory for the table does too.** For 8 000 positions it has 64 million cells, 256 MB in `float32`. Good
  implementations compute it in tiles and never store all of it. That removes the quadratic memory, not the quadratic
  time.

In return, every position reaches every other one in a single step, and all lookups can run at the same time.

::: quiz
A self-attention layer is fed sequences of 1 000 positions, then of 4 000. The length of the vectors stays the same. What
happens?

- [ ] The layer has 4 times as many parameters, because there are more positions :: The parameters are the matrices that make queries, keys and values. Is the number of positions one of their lengths?
- [x] About 16 times the work, with the same parameters :: 4 times as many queries, each against 4 times as many keys. The matrices act on one position at a time and do not know how many there are.
- [ ] 4 times the work, because each position is treated in the same way :: True for a layer that treats every position alone. Here each position also has 4 times as many others to look at.
:::

## Your turn

::: arrange
A shop asks how much it will sell of a new article. Mix the sales of three known articles by how well their descriptions
fit the new one.

```python
import torch
new = torch.tensor([0.0, 2.0])
known = torch.tensor([[3.0, 1.0], [5.0, 1.0], [1.0, -9.0]])
sold = torch.tensor([40.0, 60.0, 500.0])
scores = known @ new
shares = scores.softmax(dim=0)
print(round((shares @ sold).item(), 2))
```
:::

::: exercise latt01 complete
Which class does a new example belong to? Let the known examples vote, each with its share. Think about what the value of
a known example has to be.
:::

::: exercise latt02 write
A record of measurements has gaps. Estimate what is missing with a soft lookup whose score is a distance in time. Decide
first which axis the shares add up to 1 along.
:::

::: explain
A soft lookup returns a mixture of all values. Why does a network not take the value of the best key and ignore the rest?
And what does the lookup return when no key fits the query?
---
Taking the best key is a jump: a small change of the query changes nothing until another key wins, so there is no
gradient that could improve queries and keys. In a mixture every share reacts smoothly to every score. The shares always
add up to 1 and depend only on differences between scores. So when all keys fit badly, the lookup does not notice: it
still returns a mixture, led by the least bad key.
:::

## How to recognise it

Think of a soft lookup whenever a result should be collected **from many places, with amounts that depend on the
content**: which words matter for this word, which past days resemble today. If the amounts are known beforehand, a plain
weighted mean will do.

One limit follows from the steps. Shuffle the keys together with their values, and the sum in **mix** has the same terms
in another order: a plain lookup cannot see order. The lesson "Telling positions apart" repairs that.

An interviewer will ask for the shape of every step for T queries and S keys, why the scores are divided by sqrt(d), and
what happens to time and memory when the sequence doubles.

In the gym, "Scaled Dot-Product Attention" (ar01) and "Attention in NumPy" (np17) ask for many lookups at once in code,
with rules about which keys a query may see. Those rules are the subject of the next lesson.
