+++
id = "mod6"
title = "Training under limits"
minutes = 50
tier = "deep"
requires = ["ten3", "mod1", "mod2"]
leads_to = ["pt14", "pt15", "pt11"]
summary = "Train when the batch does not fit, freeze and inspect parts of a model, and resume a run as if it had never stopped."
+++

**After this lesson you can** make several small batches act as one large one, freeze a part of a model without side
effects, look at the output of any layer, and list what a run has to save so that it can go on as if it had never stopped.

## Start with a guess

A batch of three numbers is too large for the memory, so it is handled in two parts. Guess first; a wrong answer is fine.

::: predict
The loss is the mean of `w * x`, so its gradient for `w` is the mean of the `x` that went in. What does this print?

```python
import torch

x = torch.tensor([2.0, 4.0, 9.0])
w = torch.tensor(1.0, requires_grad=True)
for part in (x[:2], x[2:]):
    loss = (w * part).mean()
    loss.backward()
print(w.grad.item())
```

The first part gives the mean of 2 and 4, which is 3. The second gives 9, and `backward()` adds it to what is there: 12.0.
The whole batch at once would have given its mean, 5. So the parts can be added up, but each needs the right factor first.
:::

## The batch does not fit: add up the parts

During training the memory fills with the outputs of every layer, because the way back needs them. They grow with the
number of examples; the parameters do not. So half a batch needs about half of that memory. And `backward()` **adds** into
`.grad` and then frees what it kept. This gives a plan: handle the batch in parts, call `backward()` after each, and call
`opt.step()` once at the end. It is called **gradient accumulation**.

The result should be the update of the whole batch. A mean over 3 examples is a sum in which every example has the weight
1/3, so every example must have that weight in the parts as well:

```text
x = 2, 4, 9                       gradient of each part     factor     contribution
whole batch      mean of 2, 4, 9          5                    1            5

part 1           mean of 2, 4             3                   2/3           2
part 2           mean of 9                9                   1/3           3        together 5

both parts divided by 2, the number of parts:                 3/2 + 9/2 = 6           wrong
```

The factor of a part is **its share of the batch**. With parts of equal size that is one divided by the number of parts:
the form you see most often, and the one that goes wrong as soon as the last part is smaller. If the loss is a sum over the
examples and not a mean, divide each part by the size of the **whole** batch. Watch that version run:

::: trace
The same three numbers. Predict `w.grad` after each call of `backward()`.

```python
import torch

x = torch.tensor([2.0, 4.0, 9.0])
w = torch.tensor(1.0, requires_grad=True)
whole = (w * x).mean()
whole.backward()  #? w.grad.item()
w.grad = None
first = (w * x[:2]).sum() / 3
first.backward()  #? w.grad.item()
second = (w * x[2:]).sum() / 3
second.backward()  #? w.grad.item()
```

After the first part `.grad` is unfinished: a third of the batch is still missing. Only after the last part is it the
gradient of the whole batch, and only then may the optimiser use it.
:::

Share means share of whatever the loss averages over. In a language model that is tokens without padding, so two parts with
the same number of sentences can have different shares.

Three things to keep in mind:

- **Clear once, clip once, step once.** Clear the gradients before the first part. Clipping and the step need the complete
  gradient, so they come after the last one.
- **It saves no time.** Every example is still computed once.
- **Batch norm spoils it.** In training mode it uses the mean and the variance of the examples it sees together. In parts of
  8 those are other numbers than in a batch of 32, and no factor on the loss repairs that. Layer norm treats each example on
  its own and has no such problem.

::: quiz
A loss function returns the mean over the examples it is given. A batch of 7 examples is handled in parts of 3, 3 and 1, and
the loss of each part is divided by 3, the number of parts, before `backward()`. How does the summed gradient differ from the
one of the whole batch?

- [ ] Not at all: the mean of the three means is the mean :: Try it with the numbers 1, 1, 1 and 1, 1, 1 and 8. What is the mean of all seven, and what is the mean of the three means?
- [ ] It is 3 times too large :: That would happen without any division, and only with parts of equal size.
- [x] The single example counts as much as three others together :: It gets the weight 1/3, and each of the others 1/3 of 1/3. With the factors 3/7, 3/7 and 1/7 every example would have the weight 1/7.
- [ ] It holds the last example only, because each call replaces the one before :: `backward()` adds to `.grad`. The parts are all in there. Are they in there with the right weights?
:::

## Freezing a part

A pretrained model often gets a new last layer, and only that layer is to be trained. To **freeze** a part means that
training no longer changes its parameters. `part.requires_grad_(False)`, with the underscore at the end, does this for all
parameters of a module at once.

What you save depends on where the frozen part stands. If it comes **first**, nothing inside it requires a gradient, so
nothing is recorded there and its inner outputs are not kept. If it comes **last**, its own parameters get no gradient, but
the way back to the trainable part leads through it and must be recorded. In both cases the optimiser keeps no averages for
the frozen parameters, because it skips every parameter whose `.grad` is `None`.

::: quiz
An encoder feeds a head, and the loss is computed from the output of the head. The head is frozen with
`head.requires_grad_(False)`, the encoder is to be trained. To save memory, somebody also runs the head inside
`with torch.no_grad():`. What happens?

- [ ] The same training with less memory, since a frozen part needs no record :: That is true for a frozen part at the beginning of the model. Here, ask which way the gradient takes from the loss to the encoder.
- [x] `backward()` fails: the loss is not connected to the encoder any more :: The path back leads through the head. Freezing leaves that path open and only skips the head's own parameters. `no_grad` cuts it, so the loss has no `grad_fn`.
- [ ] The head starts to learn again, because `no_grad` overrides the freezing :: Both switch something off, and neither switches anything on. What else runs through the head on the way back?
- [ ] The encoder learns, but more slowly :: A gradient either finds a path or it does not. Look for the path from the loss to the encoder.
:::

Freezing covers parameters only. Batch norm also keeps **running statistics**, averages of the means and variances it has
seen. They are buffers, and in training mode every forward pass changes them, without any gradient:

::: predict
In training mode, `nn.BatchNorm1d` moves its running mean by one tenth of the way towards the mean of the batch. It starts
at 0. What does this print?

```python
import torch
from torch import nn

norm = nn.BatchNorm1d(1)
norm.requires_grad_(False)
norm(torch.tensor([[10.0], [30.0]]))
print(round(norm.running_mean.item(), 2))
```

The mean of the batch is 20, and a tenth of the way from 0 to 20 is 2.0. `requires_grad_(False)` froze the two parameters of
the layer and not its statistics. So a "frozen" model drifts away from the one you loaded, unless you also call `eval()`.
:::

So a frozen part with batch norm goes into eval mode as well. Mind the training loop: `model.train()` at the start of an epoch
switches **every** submodule back, so call `eval()` on the frozen part after it.

## Looking inside without changing the model

Sometimes you need the output of a layer in the middle, to see whether its values explode or to use them as features, and you
cannot rewrite `forward`. A **forward hook** is a function that you attach to a module. PyTorch calls it every time the module
has run, with three arguments: the module, a **tuple** of its inputs, and its output. `register_forward_hook` returns a
**handle**, and `handle.remove()` takes the hook off again.

::: trace hide=model,handle
The hook sits on the first layer, a sum of the two inputs. Compare what it saw with what comes out of the model.

```python
import torch
from torch import nn

seen = []

def look(module, inputs, output):
    seen.append(output.detach().clone())

model = nn.Sequential(nn.Linear(2, 1, bias=False), nn.ReLU())
nn.init.constant_(model[0].weight, 1.0)
x = torch.tensor([[1.0, 2.0], [3.0, -5.0], [0.0, 4.0]])
handle = model[0].register_forward_hook(look)
y = model(x)  #? seen[0].flatten().tolist()
handle.remove()
again = model(x)  #? len(seen)
```

The -2 is visible in `seen` only: the ReLU replaced it before it could reach the output of the model. After `remove()` the
model ran again and the hook did not.
:::

Three habits belong to every hook:

1. **Detach what you keep.** The output is part of the autograd record. A list of such outputs keeps every record alive, and
   the memory fills up.
2. **Copy what you keep.** `detach()` gives a tensor with the same memory. If a later layer writes in place, your stored
   numbers change. `clone()` prevents that.
3. **Remove the hook.** A forgotten one goes on running and storing, and if you attach one per experiment, the tenth
   experiment runs ten of them. Remove it in a `finally`, so that an error does not leave it behind.

If all you need is a number, such as the largest value, compute it inside the hook and keep only that. And let the hook
return nothing: whatever it returns **replaces** the output of the layer.

::: predict
`nn.Identity()` returns its input unchanged. `nn.ReLU(inplace=True)` writes its result into the tensor it receives. What has
the hook kept?

```python
import torch
from torch import nn

layer, relu = nn.Identity(), nn.ReLU(inplace=True)
kept = []
layer.register_forward_hook(lambda module, inputs, output: kept.append(output.detach()))
relu(layer(torch.tensor([3.0, -2.0, -1.0])))
print(kept[0].tolist())
```

The hook ran before the ReLU and saw 3, -2, -1. But `detach()` does not copy, so the kept tensor and the output share their
memory, and the ReLU then wrote its zeros into it: [3.0, 0.0, 0.0]. With `output.detach().clone()` the -2 and the -1 would
have survived.
:::

## Stopping and going on as if nothing had happened

Long runs are interrupted. A **checkpoint** is a file from which the run can go on. Everything that influences the next step
has to be in it, and that is more than the weights:

| what | where it is | what happens without it |
|---|---|---|
| parameters and buffers | `state_dict()` of the model | you start again; without the buffers, evaluation is wrong |
| the optimiser's state | its own `state_dict()` | its averages start again at 0, and the loss jumps |
| the schedule's state | its own `state_dict()` | the learning rate starts its warm-up again |
| step and epoch | two whole numbers | the run stops at the wrong time |
| random generators | a state you can read and set | other dropout masks: as good, but not the same run |
| the place in the data | epoch and batches done | some examples come twice, others not at all |

The optimiser is the one that people forget. This is what Adam holds for one parameter of shape (2, 3). Before the first step,
`state` is empty.

```text
opt.state_dict()    "param_groups"    the settings: lr, betas, weight_decay, ...
                    "state"           0:  step          one number: how many steps so far
                                          exp_avg       (2, 3), running average of the gradient
                                          exp_avg_sq    (2, 3), running average of its square
```

Adam moves a parameter by about `lr * average / sqrt(average of squares)`. When both have seen a single gradient g, that is
`lr * g / sqrt(g * g)`: the full `lr`, even if g is tiny. Close to the minimum such a step is far too long. Below, a fresh Adam
replaces the old one in the middle of a run, while the weights stay as they are:

```python run
import torch
from torch import nn

def run(fresh_adam_at=None):
    torch.manual_seed(0)
    x = torch.randn(64, 5)                                      # (examples, features)
    noise = 0.05 * torch.randn(64)
    y = x @ torch.tensor([1.0, -2.0, 0.5, 3.0, 0.0]) + noise    # (examples,)
    model = nn.Linear(5, 1)
    opt = torch.optim.Adam(model.parameters(), lr=0.05)
    losses = []
    for step in range(300):
        if step == fresh_adam_at:
            opt = torch.optim.Adam(model.parameters(), lr=0.05)     # the averages are gone
        loss = ((model(x)[:, 0] - y) ** 2).mean()
        opt.zero_grad()
        loss.backward()
        opt.step()
        losses.append(loss.item())
    return losses

through, replaced = run(), run(fresh_adam_at=250)
print("step  uninterrupted  Adam replaced at 250")
for step in (249, 250, 251, 253, 255, 260, 270, 290):
    print(f"{step}   {through[step]:.4f}         {replaced[step]:.4f}")
```

The loss at step 250 is the same, since the weights are. One step later it is several times larger, and it takes dozens of
steps to come back.

::: quiz
A run with Adam and a constant learning rate is stopped and continued from a file. The first training loss is what it was
before the stop. Then the loss jumps up and needs dozens of steps to recover. What was most likely missing in the file?

- [ ] The running statistics of batch norm :: They are used in eval mode. If they are missing, the evaluation is wrong at first. The loss in training mode does not read them.
- [ ] The state of the random generator :: Then the run sees other dropout masks and perhaps other batches. That changes the noise in the loss, and it does not make it jump.
- [ ] The step number :: With a schedule, a wrong step would mean a wrong learning rate. Here the learning rate is constant.
- [x] The state of the optimiser :: The weights are right, so the first loss is. But the running averages are empty, and the first steps have the full length of `lr` for every parameter.
:::

**Random generators.** A generator is a long, fixed sequence of numbers and a position in it. Its state can be read and put
back, and it then goes on at the same place. PyTorch has a global one, and so have Python's `random` and NumPy. Save each one
that the run draws from.

**The place in the data.** The order of an epoch is drawn at its start, so the state of the generator at the moment of
stopping does not bring back the order in use. Either save the state from the **start** of the epoch, or make the order depend
on nothing but the seed and the epoch number. The number of batches done says the rest.

## What it costs

- **Accumulation with k parts**: the same computing, about 1/k of the memory for layer outputs, and as much as before for
  parameters, gradients and optimiser.
- **A checkpoint with Adam**: three times the size of the parameters. For a billion parameters in `float32` that is 12 GB.

## Your turn

::: arrange
The first of two layers is frozen. Run one backward pass and print the names of the parameters that received a gradient.

```python
import torch
from torch import nn
model = nn.Sequential(nn.Linear(2, 3), nn.Linear(3, 1))
model[0].requires_grad_(False)
loss = model(torch.ones(4, 2)).sum()
loss.backward()
print([name for name, p in model.named_parameters() if p.grad is not None])
```
:::

::: exercise lmod11 complete
How much does each ReLU of a model switch off? Count inside a hook, over several batches, and leave the model as you found
it.
:::

::: exercise lmod12 write
A run was stopped in the middle of an epoch. Work out which batches are still to come. Nothing was saved but the seed, the
epoch and the number of batches done.
:::

::: explain
A batch of 32 does not fit into memory. You train with 4 parts of 8 examples, divide the mean loss of each part by 4, and
step once after the fourth. When is the update the same as with the batch of 32? Name two things that would make it differ.
---
It is the same, up to rounding, if each example contributes to the loss on its own and every part holds the same number of
things that the loss averages over: then each example has the weight 1/32, as before. It differs with batch norm in training
mode, whose means come from 8 examples and not from 32. It differs if the parts are uneven, for example with a smaller last
part, or with different numbers of tokens in a loss per token. Clipping each part on its own would change it too.
:::

## How to recognise it

The signals: "out of memory", "only the head should learn", "what does layer 3 put out?", "the job was killed at step 40 000".
Ask, in this order, what the loss averages over, whether the frozen part has buffers, who removes the hook, and which numbers
the next step reads.

Accumulation does not help when the parameters and the optimiser's state fill the memory on their own, or when a single
example is too large.

In the gym, "Gradient Accumulation, Checkpoints and Reproducibility" (pt15) asks for a step in parts and for a resume that is
exact to the last bit. "Forward Hooks: Capturing Intermediate Features" (pt14) turns the three habits into a tool for any
layer. "Parameter Groups: No-Decay Sets, LR Multipliers, Freezing" (pt11) freezes parameters by name and keeps them out of
the optimiser.
