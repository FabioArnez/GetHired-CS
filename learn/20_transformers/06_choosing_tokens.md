+++
id = "att6"
title = "Choosing the next token"
minutes = 50
tier = "core"
requires = ["vec3", "vec5", "att3"]
leads_to = ["ar10", "ar19", "ar20"]
summary = "Turn scores into text: greedy, temperature, cutting the tail, several sequences at once, and a small model that proposes."
+++

**After this lesson you can** say what temperature and the usual cut-offs do to a row of probabilities, keep several
sequences alive by hand, and explain why a small model may write proposals for a large one without changing the result.

## Start with a guess

A model gives a probability to every first word, and to every second word after it. Guess first; a wrong answer is fine.

::: predict
Two lines of two words: the choice that takes the best word at each step, and the most probable pair of all.

```python
first = {"a": 0.6, "the": 0.4}
second = {"a": {"cat": 0.4, "dog": 0.3, "fox": 0.3},
          "the": {"cat": 0.9, "dog": 0.1}}

w = max(first, key=first.get)                  # the word with the largest number
print(w, max(second[w], key=second[w].get))
pairs = {(w, v): first[w] * second[w][v] for w in first for v in second[w]}
print(*max(pairs, key=pairs.get))
```

Step by step it is "a", then "cat": 0.6 * 0.4 = 0.24. But "the cat" has 0.4 * 0.9 = 0.36. The better first word led to a
place where nothing is likely. The best choice at every step does not give the best sequence.
:::

## The model scores, the program chooses

A language model returns one raw score per token of its vocabulary, for the next place. It does not write. A loop around it
does:

```text
repeat until an end token comes or the text is long enough:
    scores = model(tokens so far)          (vocab,)   for the next place
    token  = choose(scores)                this lesson
    append token to the tokens so far
```

Taking the token with the highest score every time is called **greedy**. It is repeatable, and fine when there is one right
answer. In long free texts it tends to be dull and to run into loops. The alternative is to **sample**: turn the scores into
probabilities with softmax and draw.

## Temperature: divide the scores

```text
p_i = exp(z_i / T) / sum_j exp(z_j / T)          z: the scores,  T: the temperature
```

Take four tokens with the probabilities 0.5, 0.25, 0.125 and 0.125 at T = 1:

| T | token 0 | token 1 | token 2 | token 3 | |
|---|---|---|---|---|---|
| 0.1 | 0.999 | 0.001 | 0.000 | 0.000 | nearly greedy |
| 0.5 | 0.727 | 0.182 | 0.045 | 0.045 | sharper |
| 1 | 0.500 | 0.250 | 0.125 | 0.125 | what the model says |
| 2 | 0.369 | 0.261 | 0.185 | 0.185 | flatter |
| 1000 | 0.250 | 0.250 | 0.250 | 0.250 | the scores hardly matter |

The rule behind the table: a token that is r times as probable as another becomes **r to the power 1 / T** times as
probable. At T = 0.5 a factor of 2 turns into 4, at T = 2 into 1.41. The order of the tokens never changes. T = 0 would
divide by zero, so programs treat it as a special case and take the best token.

::: predict
Two lines, each a list of two numbers with at most two decimals.

```python
import torch

scores = torch.tensor([3.0, 1.0]).log()
for T in (1.0, 0.5):
    p = (scores / T).softmax(dim=0)
    print([round(v, 2) for v in p.tolist()])
```

The scores are logs, so at T = 1 the softmax gives the ratio 3 to 1 back: 0.75 and 0.25. At T = 0.5 the ratio is squared, 9
to 1: 0.9 and 0.1.
:::

## Cut off the tail

A vocabulary has tens of thousands of tokens, and most of them are wrong in any given place. Each has a tiny probability,
but there are many:

```python run
import torch

scores = torch.cat([torch.full((10,), 12.0), torch.zeros(50_000)])   # 10 good tokens, the rest bad
for T in (0.5, 0.7, 1.0, 1.5, 2.0):
    p = (scores / T).softmax(dim=0)
    bad = p[10:].sum().item()
    print(f"T = {T}: a bad token {bad:.3f}, at least one in 100 tokens {1 - (1 - bad) ** 100:.3f}")
```

At T = 1 only 3 per cent of the draws go wrong, yet a text of 100 tokens very probably contains one. So the tail is removed
before drawing. Two rules are common:

- **By number** (top-k): keep the k most probable tokens.
- **By share** (top-p): go from the most probable token downwards and keep the smallest set whose probabilities **reach** the
  share p. The token that crosses the line is still in, so at least one token is always kept.

Then **share out again**: divide what is kept by its sum, so that it adds up to 1. (In scores: set the removed ones to `-inf`
before the softmax.) Usually the temperature comes first, which changes how many tokens the second rule keeps.

::: hand show=sure,unsure,from_sure,from_unsure labels=sure[word] labels=unsure[word]
Two rows of probabilities in per cent: in one place the model is `sure`, in the other `unsure`. From each row, keep the
smallest set of tokens whose shares add up to 80 per cent or more. Click the tokens to keep, the most probable first. Start
with `sure`. As soon as its set is complete, go on with `unsure`. You are finished when the second set is complete.

```python
import torch

word = ["mat", "sofa", "roof", "moon", "sea"]
sure = torch.tensor([4, 88, 5, 2, 1])
unsure = torch.tensor([15, 10, 40, 5, 30])
from_sure, from_unsure = [], []
total = 0
for i in sure.argsort(descending=True).tolist():
    from_sure.append(word[i])  #! pick sure[i]
    total += int(sure[i])
    if total >= 80:
        break
total = 0
for i in unsure.argsort(descending=True).tolist():
    from_unsure.append(word[i])  #! pick unsure[i]
    total += int(unsure[i])
    if total >= 80:
        break
```

One token was enough in the first row. In the second row 40 + 30 = 70 was not enough, so 15 came in as well, for 85. The
same rule keeps few tokens where the model is sure and many where it is not.
:::

::: trace
Keep two of four tokens, share out again, and draw with the uniform number `u`: lay the shares end to end on a ruler from 0
to 1 and see on which one `u` falls.

```python
import torch

words = ["mat", "sofa", "roof", "moon"]
p = torch.tensor([0.6, 0.2, 0.15, 0.05])
u = 0.9
kept = p[:2]
share = kept / kept.sum()  #? share[0].item()
right_end = 0.0
for i in range(2):
    right_end = right_end + share[i].item()
    if u < right_end:
        break
word = words[i]  #? word
```

Without the cut, 0.9 would have fallen on "roof", which owns the ruler from 0.8 to 0.95. Sharing out again kept the ratio of
the two survivors: "mat" is still three times as probable as "sofa".
:::

::: quiz
In one place the model gives its best token 0.97, and thousands of others share the rest. In another place the best token has
0.04, followed by many that are nearly as good. How do "keep the best 40" and "keep a share of 0.9" compare?

- [x] The first keeps 40 in both places, the second one and then many :: 0.97 reaches 0.9 at once. In the flat place it takes dozens. A fixed number lets 39 poor tokens in at the first place and may cut good ones at the second.
- [ ] The second keeps nothing in the flat place, because no token has 0.9 :: The 0.9 is compared with the running total, not with single tokens.
- [ ] The first adapts to how sure the model is, the second does not :: Look at what each rule holds fixed: a number of tokens, or a share of probability. Then count for each place.
:::

## Keep several sequences: beam search

If you want the **most probable sequence**, greedy is not enough, and nobody can try them all. Beam search stands in between.
It keeps the best k sequences so far. In every round it extends each of them by every token and keeps the best k of all
these candidates. With k = 1 it is greedy.

Probabilities of long sequences are products of many numbers below 1 and would underflow, so one adds logs (see the lesson
"Numbers too large, too small, too close").

::: hand show=total,chosen labels=total[rows,token]
The two best sequences are kept. Each row of `total` is one of them, with its name at the left, and each column is a token
that can follow. A cell holds the total of the longer sequence: the sum of the logs, to base 2, of its probabilities. So
one less means half as probable. In each round click the best cell of the **whole** grid, then the second best, wherever they
stand. Your two choices are the rows of the next round. You are finished after two rounds.

```python
import torch

token = ["a", "b", "c", "d"]
follow = {"a": [-5, -4, -6, -3], "b": [-4, -6, -1, -3],
          "c": [-3, -5, -1, -2], "d": [-5, -4, -6, -3]}
names, sums = ["a", "b"], [-1, -2]
for step in range(2):
    rows = list(names)
    total = torch.tensor([[sums[r] + f for f in follow[rows[r][-1]]] for r in range(2)])
    chosen = []
    cells = sorted(((int(total[r, c]), r, c) for r in range(2) for c in range(4)), reverse=True)
    for value, r, c in cells[:2]:
        chosen.append(rows[r] + token[c])  #! pick total[r, c]
    names, sums = chosen, [cell[0] for cell in cells[:2]]
```

`a` was the best first token (-1 against -2), and in the end both sequences begin with `b`. Greedy would have gone from `a`
to `ad` to `add`, with a total of -7. The winner `bcc` has -4, so it is 2 to the power 3 = 8 times as probable.
:::

It is still no guarantee: a sequence whose beginning is not among the best k is lost for good.

**Length matters.** Every further token adds a log below 0, so a plain sum favours short sequences. When sequences of different
length compete, one divides the sum by the length, or by a power of it.

::: predict
Two finished answers with the log-probability of each token. Which one wins by the sum, and which one by the mean? Two lines.

```python
answers = {
    "no": [-1.0, -2.0],
    "not yet": [-1.0, -1.0, -0.5, -1.5],
}
print(max(answers, key=lambda a: sum(answers[a])))
print(max(answers, key=lambda a: sum(answers[a]) / len(answers[a])))
```

The sums are -3 and -4, so the short answer wins. The means are -1.5 and -1, and the longer one wins, because its tokens are
more probable on average.
:::

Beam search suits tasks with one right answer, such as translation or transcription. In free text the most probable
continuation tends to be a bland one. And k sequences cost k rows of model work per step.

## A small model proposes, the large one checks

Generating is slow because every token has to wait for the one before. Checking is not: one pass scores all positions of a
text that already exists. With a large model, a pass over a few tokens usually takes hardly longer than over one, because
most of the time goes into reading the weights from memory. So a small, fast model writes, say, 4 tokens, and the large one
checks them in one pass. This is **speculative decoding**.

Take one place. The large model gives token x the probability p(x), the small one q(x), and x was drawn from q.

1. **Accept** x with probability min(1, p(x) / q(x)).
2. **Otherwise** draw from **what is left**: p(x) - q(x) for every token where that is positive, shared out again.

Follow 1000 such places:

| | A | B | C | sum |
|---|---|---|---|---|
| large model, p | 0.3 | 0.5 | 0.2 | 1 |
| small model, q | 0.6 | 0.3 | 0.1 | 1 |
| proposed | 600 | 300 | 100 | 1000 |
| accepted with probability | 1/2 | 1 | 1 | |
| accepted | 300 | 300 | 100 | 700 |
| what is left, p - q | none | 0.2 | 0.1 | 0.3 |
| the 300 refused, drawn again | 0 | 200 | 100 | 300 |
| **in all** | **300** | **500** | **200** | 1000 |

The last row is p, **exactly**. Where the small model is too keen (A), refusals cut it down to p. Where it is too shy (B, C),
every proposal passes and p - q is missing. Both models' probabilities add up to 1, so what was cut off equals what is missing,
and the second draw fills the gaps.

With several proposals, go from left to right. At the first refusal, draw again and throw the later proposals away: they
continue a text that no longer exists. If all are accepted, the pass has scored one more place, and one more token is free.

::: quiz
Two tokens. The large model gives A and B 0.5 each, the small one 0.9 and 0.1. A proposal x is accepted with probability
min(1, p(x) / q(x)). After a refusal, a colleague's program draws from the large model's p. What comes out?

- [ ] A and B half of the time each, since p is what we want :: Add up the two ways in which A can come out. How often is A accepted before any second draw?
- [ ] B too often, because every proposal of B is accepted :: B is proposed in only 10 of 100 places. Accepting all of them does not make B frequent.
- [x] A too often, in 70 of 100 places :: A is accepted in 50 places and B in 10. The 40 refusals are split 20 to 20, which gives 70 to 30. They should all go to B, the only token still missing.
- [ ] The right shares, but with more refusals than necessary :: The second draw happens after the refusal, so it cannot change how many there are. It does change what comes out.
:::

The gain depends on how often the two agree. If every proposal passes with probability 0.8, a pass over 4 proposals yields
1 + 0.8 + 0.64 + 0.51 + 0.41 tokens on average, about 3.4. When both models always take their best token, the rule becomes a
comparison: keep the proposals as long as they are what the large model would have written.

## Your turn

::: arrange
At temperature 2, how many times as probable is the last token as the first? Print the ratio, rounded.

```python
import torch
weights = torch.tensor([1.0, 4.0, 16.0])
scores = weights.log()
flatter = scores / 2
p = flatter.softmax(dim=0)
print(round((p[2] / p[0]).item()))
```
:::

::: exercise latt11 complete
A third way to cut the tail: keep every token that comes near enough to the best one of its row.
:::

::: exercise latt12 write
A batch of drafts and the scores of the large model. How many proposals survive in each row, and which token comes next?
:::

::: explain
In speculative decoding, someone replaces the small model by a much worse one and fears that the texts will get worse. What
changes, what does not, and why?
---
The texts keep exactly the distribution of the large model. A token that the small model likes too much is refused often
enough to bring it down to the large model's probability, and the second draw supplies what is missing. What suffers is the
speed: fewer proposals are accepted, so each pass of the large model yields fewer tokens.
:::

## How to recognise it

Interviewers ask three things. **What does temperature do, and how do the two cuts differ?** It raises ratios to the power
1 / T; one cut fixes the number of tokens, the other the share of probability. **Why not beam search for a chat?** It looks for
the most probable text, and that is not what people write. **Why does speculative decoding lose nothing?** Accepted plus drawn
again gives p, token by token.

In the gym, "Decoding: Greedy, Temperature, Top-k, Top-p" (ar10) builds the loop and the cuts for a batch, "Beam Search
Decoding" (ar19) adds sequences that end at different times, and "Speculative Decoding" (ar20) puts the accept-or-draw-again
rule into code.
