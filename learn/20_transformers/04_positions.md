+++
id = "att4"
title = "Telling positions apart"
minutes = 50
tier = "core"
requires = ["att1"]
leads_to = ["ar06"]
summary = "Say why attention is blind to order, compare four ways to tell it, and show on one pair of numbers why a rotation leaves only the distance."
+++

**After this lesson you can** say why attention has to be told the order of its input, compare four ways of telling it,
and show on a single pair of numbers why a rotation makes a score depend on the distance alone.

## Start with a guess

In attention one item asks a question. Every item gets a score, the scores become shares that add up to 1, and the answer
is the mixture of the items' values in these shares. Below, each word has a fixed score and a fixed value. In place of
softmax the shares are "score divided by the total", so that you can do it in your head. Guess first; a wrong answer is
fine.

::: predict
What does this print?

```python
import torch

score = {"dog": 2, "bites": 1, "man": 1}
value = {"dog": 8, "bites": 4, "man": 12}

def mixture(text):
    words = text.split()
    s = torch.tensor([score[w] for w in words])    # (3,)
    v = torch.tensor([value[w] for w in words])    # (3,)
    share = s / s.sum()                            # (3,)
    return (share * v).sum().item()

print(mixture("dog bites man"), mixture("man bites dog"))
```

The shares are 1/2 for "dog" and 1/4 for each of the others, so both sentences give 4 + 1 + 3 = 8.0. A score belongs to a
word and not to a place. The second sentence adds up the same three products in another order. Softmax changes the shares,
not this argument.
:::

## Attention sees a bag, not a row

The mixture is a sum with one product per item, `share * value`. A share comes from a query and a key, and neither of them
knows where its item stands. Shuffle the items and you shuffle the products; the sum stays the same.

In self-attention every item also asks. If you shuffle the input, every item gets exactly the answer it got before, at
its new place:

```python run
import torch
import torch.nn.functional as F

torch.manual_seed(0)
x = torch.randn(5, 4)                          # (time, dim): five tokens
order = torch.tensor([3, 0, 4, 1, 2])          # a shuffle
mixed = x[order]                               # (5, 4)

def attend(x):
    return F.scaled_dot_product_attention(x, x, x)     # (time, dim): every token asks all tokens

print(torch.allclose(attend(mixed), attend(x)[order]))                    # the same answers

place = torch.randn(5, 4)                      # (time, dim): one vector for each place
print(torch.allclose(attend(mixed + place), attend(x + place)[order]))    # now the order counts
```

The other layers of a transformer treat each token on its own, so a stack of them is as blind as one. A mask that hides
the future changes which items are in the bag, not the order inside it. (Across several layers some order leaks through such
a mask, because early tokens have seen fewer others. That is a faint hint, and models are usually told more.)

## Absolute or relative

There are two things one can say about a place:

- The **absolute position** counts from the start: "this is token 17".
- The **relative position** is the distance between two tokens: "this key stands 2 places before my query".

Often the distance is what matters. In "the red car", "red" belongs to the word after it, at place 3 as at place 3000. A
model that works with distances does not have to learn this again for every place.

Of the four ways below, the first two add an absolute position to the **input**. The other two put the distance into the
**score**.

## Way 1: a table with one row per position

Make a trainable table of shape (longest, dim). Before the first layer, add row p to the vector of the token at place p:

```text
tokens                       (time, dim)
table, its first rows        (time, dim)       one row for each place
sum                          (time, dim)       the input of the first layer
```

The same word at two places is now two different vectors, so its queries and keys can differ. But nothing in the table says
that rows 17 and 18 are neighbours: the model has to learn every row from examples. And the table has an end.

::: quiz
A model adds a trained vector for each position. The vectors are kept in `nn.Embedding(512, 64)`, one row per position. It
is given a text of 600 tokens, with the positions 0 to 599. What happens?

- [ ] The rows for 512 to 599 are continued from the pattern of the rows before :: There is no formula behind the rows. They are 512 separate vectors, each learned for itself.
- [x] The lookup fails with an index error :: Row 512 does not exist. The text has to be cut, or the table has to be made longer and trained again.
- [ ] The last 88 tokens get a vector of zeros :: That would let the model run on without a word. How does a lookup treat a row number that is too large?
- [ ] The positions start again at 0 after 511 :: Only if somebody writes that down as a rule. Two tokens would then share a position.
:::

There is a softer limit before the end: rows that few training texts were long enough to reach have hardly been trained.

## Way 2: waves, like the hands of a clock

Why not add the number p itself? At place 5000 it would drown everything else in the vector. The numbers should stay
small and still differ from place to place.

A clock hand does this. It turns at a constant speed, and two numbers between -1 and 1 say where it points: how far to the
right (the cosine of its angle) and how far up (the sine). One of the two is not enough, because a hand passes every
height twice, once on the way up and once on the way down. Two hands, starting at the right:

| place | fast hand, 1/4 turn per place | slow hand, 1/16 turn per place |
|---|---|---|
| 0 | (1, 0) | (1.00, 0.00) |
| 1 | (0, 1) | (0.92, 0.38) |
| 2 | (-1, 0) | (0.71, 0.71) |
| 3 | (0, -1) | (0.38, 0.92) |
| 4 | (1, 0) | (0.00, 1.00) |

The fast hand separates neighbours clearly, but it shows the same at places 0 and 4. The slow hand separates 0 and 4, but
moves little between neighbours. So one takes **several speeds**, each slower than the one before: a vector of dim numbers
has room for dim / 2 hands. The speeds are a choice, usually made so that the slowest hand needs many thousands of places
for one turn.

::: predict
One clock hand is back at its start after 4 places, another after 6. `p % 4` and `p % 6` say where the two hands stand at
place p. How many places can be told apart by looking at both?

```python
fast, slow = 4, 6
views = {(p % fast, p % slow) for p in range(100)}
print(len(views))
```

Alone, the hands tell 4 and 6 places apart. Together they are both back at the start at place 12 for the first time, and
from there everything repeats. If you said 24, you counted combinations that never occur: both numbers are even, so both
hands stand at an even place or both at an odd one.
:::

Nothing here is trained, and every place has its row, however far out. But beyond the longest training text the model
meets combinations of hands it has never seen, and nothing promises that it copes.

## Way 3: a number for every distance

Leave the input alone and change the score. For the query at place i and the key at place j, add a number that depends
only on the distance `j - i`:

```text
score[i, j] = query i . key j + bias[j - i]
```

A distance of -1 means "the key stands directly before the query". The bias is trained, one number per distance, often
separately for every head. To keep the table small, all distances beyond some limit share one number: "far before", "far
after". Then a longer text needs no new numbers.

::: hand show=added labels=added[query,key]
`added` holds what is added to the score of each query (row) with each key (column), for a text of 4 tokens. It depends
only on the distance, which is the place of the key minus the place of the query. A key **directly before** its query
(distance -1) gets a 5. All keys that stand **2 or more places before** their query share one number, 2. Everything else
stays 0. First click all cells that get the 5, from the top row downwards. Then click all cells that get the 2 in reading
order: upper rows first, and from left to right within a row. Each number is written into the table as you go. You are
finished when no such cell is left.

```python
import torch

query = ["q0", "q1", "q2", "q3"]
key = ["k0", "k1", "k2", "k3"]
added = torch.zeros(4, 4, dtype=torch.int64)
for i in range(1, 4):
    added[i, i - 1] = 5  #! pick added[i, i - 1]
for i in range(4):
    for j in range(4):
        if j - i <= -2:
            added[i, j] = 2  #! pick added[i, j]
```

The fives lie on a diagonal: one step down and one step to the right leaves the distance as it is. Every diagonal of a table
of scores belongs to one distance. The twos fill the corner where the distances are at the limit or beyond it.
:::

## Way 4: turn the queries and the keys

The last way gets the distance into the score without any table. Read two numbers of a query as an arrow in the plane,
and turn this arrow like a clock hand, by an angle that grows with the place of the query. Do the same with the keys.

Take a quarter turn to the left per place, so that you can follow without a calculator. A quarter turn makes `(a, b)` into
`(-b, a)`: (3, 1) becomes (-1, 3). Two facts are needed:

1. **Turning both arrows by the same angle does not change their dot product.** For a quarter turn, `(a, b)` and `(c, d)`
   have the dot product `a*c + b*d` before, and `(-b)*(-d) + a*c` after. It holds for every angle, because a dot product
   depends only on the two lengths and on the angle between the arrows. Turning the whole picture changes neither.
2. **Turning only one arrow changes it**, in general, because the angle between them changes.

Now let the query stand at place 5 and the key at place 3. The query has had 5 turns and the key 3. Turn both back by 3:
by the first fact the score stays the same. The key is now untouched, and the query has 2 turns left. So the score is the
one for "2 places apart", and it would be the same at places 105 and 103:

```text
turned(q, m) . turned(k, n)  =  turned(q, m - n) . k
```

::: trace
`q1` is the query `q` at place 1, `k1` the key `k` at place 1, and so on: one quarter turn per place. Which scores agree?

```python
import torch

q = torch.tensor([3, 1])
k = torch.tensor([2, 1])
both_at_0 = int(q @ k)
q1 = torch.stack([-q[1], q[0]])  #? q1.tolist()
k1 = torch.stack([-k[1], k[0]])
both_at_1 = int(q1 @ k1)  #? both_at_1
q1_k0 = int(q1 @ k)
q2 = torch.stack([-q1[1], q1[0]])
q2_k1 = int(q2 @ k1)  #? q2_k1
q2_k0 = int(q2 @ k)
```

Distance 0 gave 7 at both places, and distance 1 gave 1 for the places 1 and 0 as well as for 2 and 1. With two quarter turns
between them the score is -7: the query points the opposite way.
:::

::: predict
Two scores. Each arrow gets one quarter turn per place, and the places are 3 and 1, then 103 and 101. Think before you turn
anything 103 times.

```python
def turned(pair, places):
    a, b = pair
    for _ in range(places):
        a, b = -b, a
    return a, b

def score(q, k):
    return q[0] * k[0] + q[1] * k[1]

print(score(turned((1, 2), 3), turned((2, 1), 1)))
print(score(turned((1, 2), 103), turned((2, 1), 101)))
```

In both lines the places are 2 apart, so the score is that of the key (2, 1) with a query that had two quarter turns: (1, 2)
becomes (-1, -2). The dot product is -2 - 2 = -4, twice.
:::

This is called a **rotary position embedding**, or RoPE. In a model:

- **Many pairs, many speeds.** The vector is cut into pairs of numbers, and each pair has a speed of its own. The reason is
  that of the clock: with quarter turns alone, the distances 1 and 5 look the same.
- **Queries and keys are turned, in every layer; values are not.** The place should decide who is heard, not change what
  is said.
- **Nothing is trained and nothing grows.** A turn leaves the length of every arrow as it was.
- **Which two numbers form a pair is a convention**: two neighbours, or one from the first half and one from the second. Both
  work. A model trained with one and run with the other gives nonsense, without an error.

The same with a slower hand, for all places at once. Read the table along its diagonals:

```python run
import math

def turned(pair, angle):
    a, b = pair
    c, s = math.cos(angle), math.sin(angle)
    return a * c - b * s, a * s + b * c

speed = 0.3                                   # angle per place, in radians (a full turn is 6.28)
q, k = (3.0, 1.0), (2.0, 1.0)
for m in range(4):                            # place of the query
    row = []
    for n in range(6):                        # place of the key
        (a, b), (c, d) = turned(q, m * speed), turned(k, n * speed)
        row.append(f"{a * c + b * d:6.2f}")
    print(f"query at {m}:", *row)
```

Add 100 to both places, or change the speed, and run it again.

::: quiz
Queries and keys are rotated by angles proportional to their positions. A query at position 12 and a key at position 9 have
a score of 1.5. Then the same two vectors, as they were before the rotation, are placed at positions 40 and 37. What is
their score?

- [ ] Larger, because both have been turned further :: A turn does not change the length of a vector. Which quantity does the score depend on, apart from the lengths?
- [ ] It cannot be said without knowing the speed of each pair :: The speeds decide how the score changes with the distance. How has the distance changed here?
- [x] 1.5 :: The distance is 3 in both cases. Both vectors got the same extra turn, and that leaves their dot product as it was.
- [ ] 1.5, but only if position 40 occurred in training :: The argument is geometry and holds at every position. Training matters for distances the model has never met.
:::

## Side by side

| way | acts on | position | trained | in a text longer than any in training |
|---|---|---|---|---|
| table | input | absolute | one row per place | no row, an error |
| waves | input | absolute | nothing | defined, but new to the model |
| bias | scores | relative | one number per distance | far distances share a number |
| rotation | queries, keys | relative, in the score | nothing | defined, but new distances |

None of them costs much next to the scores themselves: at most a few multiplications for every number in the queries and
keys, or one addition per score, in each layer.

## Your turn

::: arrange
The same word three times. Add a vector for each place, so that the three can be told apart.

```python
import torch
word = torch.tensor([2, 1])
text = word.repeat(3, 1)
table = torch.tensor([[0, 0], [5, 0], [0, 5], [5, 5]])
places = torch.arange(len(text))
print((text + table[places]).tolist())
```
:::

::: exercise latt07 complete
A batch of texts, filled up with padding to the same length. The padding must not count when the positions are handed out.
:::

::: exercise latt08 write
Way 3 for all heads and all pairs at once, with one number for each distance up to a limit. Decide first which axis holds
the queries.
:::

::: explain
A thousand tokens are put in front of a text. What happens to the scores between the tokens of that text if the model uses
a learned table of positions, and what if it rotates queries and keys by their positions?
---
With the table every token of the text gets another row, so its query, its key and all scores change, and the model must have
learned that the same pattern can occur there. If the table is too short, there is no row at all. With the rotation, all
queries and keys of the text are turned further by the same angle. Their dot products depend only on the distances, so the
scores between them stay as they were.
:::

## How to recognise it

A model that cannot tell "a before b" from "b before a" lacks positions: shuffle the input and see whether the output
changes. If the input is a set, such as the articles in a basket, leave positions out. They would add an order that means
nothing.

Three questions that interviewers ask here:

- Why does a transformer need positions at all?
- Why does a score depend only on the distance once queries and keys are rotated? Show it on one pair.
- What happens with a text that is longer than any in training?

In the gym, "Rotary Position Embeddings (RoPE)" (ar06) asks for the rotation of all pairs at once, each with its own speed,
for a whole batch of heads.
