+++
id = "gen2"
title = "Gates: remembering and routing"
minutes = 50
tier = "deep"
requires = ["mod1", "ten2"]
leads_to = ["ar11", "ar17"]
summary = "Follow a cell that keeps or forgets, say why gradients survive in it, and send each token to one of several experts."
+++

**After this lesson you can** say why a plain recurrent step forgets, follow a gated cell by hand and explain why gradients
survive in it, and send every token to one of several experts so that only the chosen one has to work.

## Start with a guess

Some models read a sequence one element at a time and carry a few numbers along, their memory. Guess first; a wrong answer is
fine.

::: quiz
A memory is multiplied by 0.9 at every step, so 90% of it is left after one step. How much of the first input is left after
50 steps?

- [ ] About 90%, since each step keeps 90% :: Each step keeps 90% of what the step before it had left. How much is that after two steps?
- [ ] About a tenth :: That point is reached after 22 steps already, and there are 28 more to come.
- [x] About half a percent :: 0.9 multiplied by itself 50 times is 0.005. A small loss at every step is a large loss in the end.
- [ ] Exactly nothing :: A product of numbers above 0 stays above 0. It gets very small.
:::

## Why a plain step forgets

A **recurrent** model has a state `h`: all it remembers of what it has read. In the plainest version, with a single number as
state, every step does the same:

```text
h = w * h + u * x          w and u are trained, and the same at every step
```

T steps later, an input has been multiplied by `w` T times. On the way back the gradient is multiplied by the same numbers:

| w | after 10 steps | after 50 steps |
|---|---|---|
| 0.5 | 0.001 | 0.000 000 000 000 001 |
| 0.9 | 0.35 | 0.005 |
| 1 | 1 | 1 |
| 1.1 | 2.6 | 117 |

A gradient of nearly 0 means that an error at the end cannot tell the first steps what they should have done differently:
the gradient **vanishes**. With w above 1 it **explodes**. In real models `h` is a vector and `w` a matrix, and the result
goes through tanh to keep it bounded. The slope of tanh is at most 1, so it makes the gradient smaller still:

```python run
import torch

def carry(steps, w):
    start = torch.tensor(1.0, requires_grad=True)
    h = start
    for _ in range(steps):
        h = torch.tanh(w * h)
    h.backward()
    return h.item(), start.grad.item()

for w in (0.5, 0.9, 1.0, 1.5):
    for steps in (10, 50):
        h, grad = carry(steps, w)
        print(f"w {w}, {steps} steps: value {h:.0e}, gradient {grad:.0e}")
```

With w = 1.5 the value stays near 0.9, but that is no memory: every start above 0 ends at the same number, and the gradient
says so.

## A gate

A **gate** is a number between 0 and 1, computed from the data, that multiplies something. 0 lets nothing through, 1 lets
everything through. It is usually the sigmoid of a trained weighted sum:

| score | -4 | -2 | 0 | 2 | 4 |
|---|---|---|---|---|---|
| sigmoid(score) | 0.02 | 0.12 | 0.5 | 0.88 | 0.98 |

Now give a memory two gates, one for what it holds and one for what arrives:

```text
content = keep * content + write * new
```

With keep 1 and write 0 the content stays as it is, whatever arrives. With 0 and 1 it is replaced. With 1 and 1 the new number
is added. The factor in front of the old content is no longer fixed: it is decided at every step, from the input of that
moment.

::: predict
Trace the content on paper.

```python
content = 8
steps = [(1, 0, 5), (0.5, 1, 2), (0, 1, 3), (1, 1, 4)]
for keep, write, new in steps:
    content = keep * content + write * new
print(int(content))
```

The first step ignores the 5 and leaves 8. The second keeps half and adds 2, which gives 6. The third forgets everything and
takes 3. The last one keeps the 3 and adds 4: 7. Nothing that happened before the third step matters any more.
:::

A smaller cell does with a single gate: what is written replaces the same share of what was there, so `keep = 1 - write`. In
the trace the gate values are given, so that you can watch the gradient.

::: trace
Four values arrive. Work out each new content before you step, and at the end how much each value matters for the result.

```python
import torch

value = torch.tensor([6.0, 9.0, 4.0, 2.0], requires_grad=True)
write = [1.0, 0.0, 0.5, 0.0]
content = torch.tensor(0.0)
for t in range(4):
    kept = (1 - write[t]) * content
    content = kept + write[t] * value[t]  #? content.item()
content.backward()  #? value.grad
```

The 9 met a shut gate: it left no trace, and it gets no gradient. The 6 was written fully and then halved once, so its gradient
is 0.5. How many steps ago it was written plays no part.
:::

## Why the gradient survives

Follow the first content to the last one. At each step it is multiplied by `keep` and by nothing else, so on this path the
gradient is the product of the keep gates. In the plain step that factor was `w`, the same everywhere. Here the model can hold
it at 1 for a hundred steps and set it to 0 where the past has become useless. Forgetting is now a decision.

Since no gate is above 1, this path cannot explode either. Other paths can: in most cells the gates are computed from the
state too, and the gradient also runs through them. So limiting the length of the gradient is still usual.

One detail matters at the start of training. All scores are near 0, so all gates are near 0.5, and 0.5 multiplied by itself 20
times is a millionth.

::: quiz
A gated cell has to remember something for 100 steps. Its keep gate is `sigmoid(score + bias)`. When training starts, the scores
are close to 0 and the bias is 0. The cell learns nothing about early inputs. What is the most direct repair?

- [ ] Use a much larger step size :: The gradient from 100 steps back is about 0.5 multiplied by itself 100 times. A step size that makes up for that would wreck everything else.
- [ ] Limit the length of the gradient :: A limit is for gradients that are too large. What size does this one have when it arrives?
- [ ] Round the gate to exactly 0 or 1 :: Rounding has the slope 0 nearly everywhere, so the gate itself could not be trained by gradients any more.
- [x] Start with a bias of 5 or so :: sigmoid(5) is 0.993, and after 100 steps about half is left. The cell begins by remembering, and training can teach it to forget.
:::

The best-known gated cell is the **LSTM** (long short-term memory). It has a keep gate, which is called the forget gate, a write
gate, and a third gate that decides how much of the content is shown to the rest of the model. What gates do not change: step
t has to wait for step t - 1, and everything has to fit into a state of fixed size. These are two reasons why attention has
mostly taken over for text.

## The second use: who does the work?

The feed-forward part of a large model, a network applied to each token by itself, holds many of its parameters. A larger one
can store more, but every token has to pay for it. The way out: a token uses only a part of it.

1. **Experts**: build E such networks side by side.
2. **Router**: one linear layer gives each token E scores, one per expert. The softmax turns them into probabilities: gates that
   add up to 1.
3. **Choose** the k experts with the highest scores, usually one or two. The gates of all others are set to 0.
4. **Mix** the outputs of the chosen experts, weighted by their gates.

If two are chosen, the weights are worked out over these two only: the probabilities 0.5, 0.1, 0.3 and 0.1 become 0.625 for
the first expert and 0.375 for the third, which add up to 1 again.

What is multiplied by 0 need not be computed. To gain from that, turn the loop around. Do not ask for every token which expert
it needs, but for every expert which tokens need it. Collect them, call the expert **once** on that batch, and put the results
back in their rows.

::: trace
Two experts, each token goes to one of them. To keep it small, an expert only multiplies by its factor.

```python
import torch

x = torch.tensor([[1, 2], [3, 1], [0, 4], [2, 2], [5, 1]])
scores = torch.tensor([[0, 5], [4, 1], [3, 7], [2, 6], [8, 3]])
factor = [10, 100]
choice = scores.argmax(dim=1)  #? choice
out = torch.zeros(5, 2, dtype=torch.int64)
for e in range(2):
    rows = torch.where(choice == e)[0]  #? rows
    batch = x[rows]
    done = batch * factor[e]
    out[rows] = done
```

Expert 0 has seen 2 tokens and expert 1 has seen 3: each of the 5 tokens once. Every result stands in the row of its token.
:::

::: hand show=scores,now,batch labels=scores[token,expert]
Each token (a row of `scores`) goes to the **one** expert (a column) for which it has the highest score. The experts work one after
the other: first A, then B, then C. `now` says whose turn it is. Collect the batch of each expert: click the cells of `scores`
that send a token to it, **from top to bottom**, then go on with the next expert. You are finished when no token is left for the
last expert.

```python
import torch

token = ["t0", "t1", "t2", "t3", "t4", "t5"]
expert = ["A", "B", "C"]
scores = torch.tensor([[2, 5, 1], [7, 3, 4], [1, 6, 2], [0, 4, 3], [8, 1, 2], [3, 9, 5]])
for e in range(3):
    now = expert[e]
    batch = []
    for t in range(6):
        if scores[t].argmax() == e:
            batch.append(token[t])  #! pick scores[t, e]
```

A gets a batch of two, B a batch of four, and C is never called. That saves work, and it is also a problem: C learns nothing.
:::

::: predict
`x` holds four tokens of width 6. What are the shapes of the three batches, one per line?

```python
import torch

x = torch.zeros(4, 6)
scores = torch.tensor([[1, 5, 2], [4, 0, 3], [2, 6, 1], [0, 3, 1]])
choice = scores.argmax(dim=1)
for e in range(3):
    print(tuple(x[choice == e].shape))
```

The choices are 1, 0, 1 and 1. So expert 0 gets one token, expert 1 gets three, and expert 2 none: (1, 6), (3, 6) and (0, 6).
The first numbers add up to 4.
:::

::: quiz
A feed-forward network with 4 million parameters is replaced by 8 experts of the same size, and each token is sent to 2 of them.
Leave the small router aside. What changes?

- [ ] 8 times the parameters, and 8 times the work for each token :: That would be so if every expert worked on every token. How many of them see a given token?
- [x] 8 times the parameters, and twice the work for each token :: 32 million numbers have to be kept in memory, and a token meets 8 million of them.
- [ ] Twice the parameters, and twice the work for each token :: Two experts work for one token. Do other tokens always use the same two?
- [ ] The same number of parameters, and a quarter of the work for each token :: That describes one network that is cut into 8 parts. Here each expert is as large as the network was.
:::

## What the router learns from

The choice is a position, and a position has no gradient. The router learns only through the **weights** that multiply the
outputs: if the first expert did better than the third, training shifts weight from the third to the first. With a single
expert per token this can break down.

::: quiz
Each token goes to the one expert with the highest score. The output of that expert is multiplied by a softmax over the scores of
the chosen experts. Trained on the task alone, the router never changes. Why?

- [ ] Its step size is too small compared with that of the experts :: A step size scales a gradient. What is the gradient of the router here?
- [ ] `argmax` has no gradient, so nothing in this layer is trained :: The chosen expert is trained, through its output. What connects the output with the score?
- [x] A softmax over a single score is always 1 :: Whatever the score is, the weight is 1. Changing the score changes nothing, so the gradient is 0.
- [ ] The router needs labels that say which expert is right :: No labels are needed when two experts are mixed. What can the weights do there that a single weight cannot?
:::

The repair is to multiply by the probability of the chosen expert among **all** experts, for example 0.7. That number depends on
every score of the token.

## When everybody wants the same expert

At the start, one expert is preferred a little, by chance. It gets more tokens, so it is trained more, gets better, and is
preferred more. In the end one expert may do nearly all the work, and the memory for the others is wasted. There is a practical
side as well: experts often lie on different devices, and the fullest one sets the pace. So an expert may have a **capacity**, a
largest number of tokens per batch. Tokens beyond it are turned away: this layer adds nothing to them.

The cure is a **penalty** in the loss that is smallest when all experts are equally wanted. Take `P_i`, the probability of
expert i averaged over all tokens:

```text
penalty = E * sum_i P_i * P_i

E = 3, shares 1/3, 1/3, 1/3     3 * (1/9 + 1/9 + 1/9)       = 1        even: the smallest value
       shares 0.8, 0.1, 0.1     3 * (0.64 + 0.01 + 0.01)    = 1.98
       shares 1, 0, 0           3 * (1 + 0 + 0)             = 3        everything on one expert: E
```

It is added with a small factor, because the task still comes first. Why probabilities, when what matters is the number of
tokens? A count comes from `argmax` and has no gradient, while the average probability has one. The gym exercise uses a close
relative that looks at both.

## Your turn

::: arrange
Four tokens and two experts: print the penalty for an uneven load.

```python
import torch
chance = torch.tensor([[0.9, 0.1], [0.7, 0.3], [1.0, 0.0], [0.6, 0.4]])
share = chance.mean(dim=0)
experts = chance.shape[1]
penalty = experts * (share * share).sum()
print(round(penalty.item(), 2))
```
:::

::: exercise lgen03 complete
A memory with one gate per unit. Compute the gate from the input, then let it decide how much is kept and how much is written.
:::

::: exercise lgen04 write
Send every token to one expert and put the results back in their rows. An expert serves only so many tokens, and the router
has to get a gradient.
:::

::: explain
In a layer with 8 experts, 95% of the tokens end up with the same one. Why does this not correct itself in training, and why does a
penalty have to be computed from the probabilities and not from the number of tokens per expert?
---
The popular expert gets nearly all the training, so it stays the best choice, while the others get few tokens and little
gradient. A penalty can break the circle, but only if it reaches the router. The number of tokens comes from an argmax: it does
not change when a score changes a little, so its gradient is 0. The average probability of an expert changes with every
score, so training can lower the scores of the crowded expert.
:::

## How to recognise it

Whenever a model has to decide, from the data, **how much** of something passes, a gate is the tool: keep or forget, this expert
or that one. If the amount does not depend on the data, a trained weight is enough. Interviewers tend to ask:

- Why does a plain recurrent network forget, and what exactly does the gated path change?
- With E experts and k chosen, what grows with E and what grows with k?
- Why does the load become uneven, and how do you spread it?

In the gym, "LSTM Cell from Scratch" (ar17) asks for the cell with three gates, in PyTorch's own layout, and "Sparse
Mixture-of-Experts with Top-2 Routing" (ar11) for a layer that sends each token to several experts, with its penalty.
