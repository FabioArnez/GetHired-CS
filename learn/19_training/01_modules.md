+++
id = "mod1"
title = "A module is a set of named parameters"
minutes = 45
tier = "core"
requires = ["ten1", "ten3"]
leads_to = ["pt06", "pt14"]
summary = "Write a module whose parameters the optimiser can find, count them on paper, and choose their starting values."
+++

**After this lesson you can** write a module whose parameters the optimiser finds, decide whether a tensor belongs in a
parameter, a buffer or a plain attribute, count parameters on paper, and choose starting values from which a network can
learn.

## Start with a guess

`nn.Linear(4, 3)` is a layer from PyTorch's library. It holds two trainable tensors: a table of weights, and one offset
per output, the bias. The class below keeps two such layers in a list. Guess first; a wrong answer is fine.

::: predict
How many trainable tensors does this network report?

```python
import torch.nn as nn

class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.layers = [nn.Linear(4, 3), nn.Linear(3, 2)]

net = Net()
print(len(list(net.parameters())))
```

Four would be right if the network knew about its layers. It does not. A module looks at what is assigned to its
attributes, and here that is a plain Python list. It does not look inside the list, so it reports nothing.
:::

An optimiser is given `net.parameters()` and trains what it finds there. This lesson is about how a tensor gets on that
list, and about what else is lost when it does not.

## The register

A **module** is an object of a class built on `nn.Module`. It has a method `forward`, which computes an output from an
input, and it owns the numbers that the computation needs. What `nn.Module` adds to a plain Python class is bookkeeping.
On every assignment `self.name = value` it looks at the type of the value:

1. **An `nn.Parameter`** is entered in a register under that name. A parameter is a tensor that is meant to be trained: it
   requires grad without being told to.
2. **Another module** is entered as a submodule. Its parameters belong to the outer module too, with a path as their name:
   `encoder.weight`.
3. **Anything else** (a number, a list, a plain tensor) becomes an ordinary attribute, as in any Python class.

The register has to exist before the first entry. That is why `super().__init__()` is the first line of every `__init__`:
without it, assigning a parameter or a layer raises an error.

::: trace
`gain` is a parameter and `offset` is a plain tensor. `forward` uses both. Watch which of them the module lists.

```python
import torch
import torch.nn as nn

class Rescale(nn.Module):
    def __init__(self):
        super().__init__()
        self.gain = nn.Parameter(torch.tensor([2.0, 10.0]))
        self.offset = torch.tensor([1.0, 0.0])

    def forward(self, x):
        scaled = x * self.gain
        return scaled + self.offset

model = Rescale()
gain = model.gain
names = [name for name, _ in model.named_parameters()]  #? names
x = torch.tensor([[1.0, 2.0], [3.0, 4.0], [0.0, 1.0]])
y = model(x)  #? y[0].tolist()
total = y.sum()
total.backward()  #? gain.grad.tolist()
```

Each number of `gain` acts on three rows, so its gradient is the sum of a column of `x`. `offset` took part in the
computation and is on no list. An optimiser built from this module will never move it, and nothing warns you.
:::

## Everything walks the same register

The list of parameters is only one of the things a module reads off its register:

| call | what it does | an unregistered tensor or layer |
|---|---|---|
| `parameters()`, `named_parameters()` | hands the parameters to the optimiser | is never trained |
| `state_dict()` | names and values, for saving | is missing from the file |
| `.to(device)`, `.double()` | moves or converts what is registered | stays behind, until an error mentions two devices |
| `zero_grad()` | clears the gradients | keeps adding them up |
| `train()`, `eval()` | tells every layer which mode it is in | a layer stays in its old mode |

So one missing registration shows up as several unrelated bugs, and in the first row it shows no error at all.

::: quiz
A model keeps ten blocks in a Python list, `self.blocks = [...]`, and its last layer in `self.out = nn.Linear(64, 5)`. The
optimiser was built from `model.parameters()`. What happens in training?

- [ ] All layers are trained, since the weights in the blocks require grad :: They do, and gradients arrive there. But who moves the numbers afterwards, and how does it know which numbers to move?
- [ ] The first step raises an error, because the optimiser misses the blocks :: An optimiser complains only when it is given no parameters at all. Here it is given two tensors.
- [x] Only the last layer learns, and the blocks keep their random starting values :: The optimiser was handed the weight and bias of `out` and nothing else. The loss may still fall a little, which hides the bug.
- [ ] All layers learn, but the blocks are missing when the model is saved :: They will be missing from the file. The same register also feeds the optimiser.
:::

## Several layers of the same kind: `ModuleList`

`nn.ModuleList` is a list that is itself a module, so what it holds is registered. The position becomes part of the name.
The model below reads several sensors, each with its own number of values:

```python
class SensorNet(nn.Module):
    def __init__(self, sizes, out):
        super().__init__()
        self.readers = nn.ModuleList([nn.Linear(n, out) for n in sizes])

    def forward(self, parts):                  # parts[i]: (batch, sizes[i])
        total = 0
        for read, part in zip(self.readers, parts):
            total = total + read(part)         # (batch, out)
        return total
```

```text
SensorNet([3, 5], out=2)      readers.0.weight  (2, 3)
                              readers.0.bias    (2,)
                              readers.1.weight  (2, 5)
                              readers.1.bias    (2,)
```

A `ModuleList` has no `forward` of its own: you write the loop. `nn.Sequential` is the variant that does have one, and it
sends the input through its layers one after the other. `nn.ModuleDict` and `nn.ParameterList` do the same service for a
dict of modules and a list of parameters.

## Saved and moved, but not trained: buffers

Some tensors belong to a module and must not be trained: a fixed table, a mask, a running count. They go into the register
with `self.register_buffer("name", tensor)`, and are then available as `self.name`.

| you store it as | trained | in `state_dict()` | moved by `.to()` |
|---|---|---|---|
| `nn.Parameter` | yes | yes | yes |
| a buffer | no | yes | yes |
| a plain tensor | no | no | no |

A buffer may change while the model runs. If `largest` is a buffer, `self.largest = torch.maximum(self.largest, new)` puts
another tensor under the same name, and it stays registered. A buffer that can be rebuilt at any time, such as a mask, is
kept out of the file with `persistent=False`.

::: predict
Two lines of output, each a list of names.

```python
import torch
import torch.nn as nn

class Scorer(nn.Module):
    def __init__(self):
        super().__init__()
        self.weight = nn.Parameter(torch.ones(2))
        self.register_buffer("seen", torch.zeros(3))
        self.cache = torch.zeros(4)

m = Scorer()
print([name for name, _ in m.named_parameters()])
print(list(m.state_dict()))
```

Only `weight` is trained. The state dict holds what has to be in a file to rebuild the module: parameters and buffers.
`cache` is a plain attribute, so it is in neither list.
:::

`state_dict()` maps every name to its tensor, and `load_state_dict` copies values back in by name. One property surprises
people who want to remember the best model of a run:

::: predict
What does this print?

```python
import torch.nn as nn

layer = nn.Linear(2, 1, bias=False)
nn.init.constant_(layer.weight, 1.0)
saved = layer.state_dict()
nn.init.constant_(layer.weight, 5.0)
print(saved["weight"].tolist())
```

The state dict holds the live tensors, not copies: they share memory with the parameters. So the "saved" values move
along with the training. Write `copy.deepcopy(layer.state_dict())` for a copy that stands still, or save it to a file.
:::

## Call the module, not `forward`

You write `forward` and you call `model(x)`. The call runs `forward` and, around it, the **hooks**: functions that someone
has attached to a module in order to look at what goes in and comes out. `model.forward(x)` gives the same numbers and
passes over the hooks without a word. The gym exercise on forward hooks (pt14) depends on this.

## Counting parameters on paper

`nn.Linear(n_in, n_out)` computes one weighted sum of the `n_in` inputs for each output, and adds the bias. It stores a
weight of shape (n_out, n_in) and a bias of shape (n_out,):

```text
parameters of a linear layer = n_in * n_out + n_out

30 inputs, 50 hidden units, 4 outputs:    30 * 50 + 50 = 1550
                                          50 *  4 +  4 =  204      together 1754
```

`nn.Embedding(rows, width)`, a table with one row of trainable numbers per id, has `rows * width` and no bias. Activations
such as ReLU have none. In `float32` a parameter takes 4 bytes. Training needs a gradient of the same size as well, and
the optimiser Adam keeps two more numbers for each: 16 bytes in all.

::: predict
Work it out on paper first.

```python
import torch.nn as nn

net = nn.Sequential(nn.Linear(10, 20), nn.ReLU(), nn.Linear(20, 5, bias=False))
print(sum(p.numel() for p in net.parameters()))
```

The first layer has 10 * 20 weights and 20 biases, 220 in all. The second has 20 * 5 = 100 weights and no bias.
:::

## The values you start from

Layers from the library choose their own starting values. For an `nn.Parameter` of your own, the choice is yours, and two
things can go wrong.

**All equal.** Two hidden units with the same weights compute the same number. If they also act on the output with the same
weight, they receive the same gradient, take the same step, and are the same again. However long you train, the layer is
worth one unit. All zeros is a special case of this. Random starting values make the units different.

```python run
import torch
import torch.nn as nn

torch.manual_seed(0)
x = torch.randn(64, 3)                              # (examples, inputs)
y = x[:, :1] * x[:, 1:2]                            # (examples, 1)
net = nn.Sequential(nn.Linear(3, 4), nn.Tanh(), nn.Linear(4, 1))
for p in net.parameters():
    nn.init.constant_(p, 0.5)                       # delete this loop and run it again
opt = torch.optim.SGD(net.parameters(), lr=0.1)
for step in range(500):                             # the next lesson takes these lines apart
    opt.zero_grad()
    loss = ((net(x) - y) ** 2).mean()
    loss.backward()
    opt.step()
print("loss", round(loss.item(), 2))
print(net[0].weight.detach().numpy().round(2))      # (4, 3): one row per hidden unit
```

After 500 steps the four rows are still identical and the loss is stuck near 0.5. From random values it comes close to 0.

**Too large or too small.** An output is a sum of n products, one per input. If the inputs have standard deviation 1 and
the weights standard deviation s, all drawn independently around 0, the sum has standard deviation `s * sqrt(n)`. The next
layer multiplies by such a factor again. With n = 100 only s = 0.1 keeps the size:

```python run
import torch

for s in (1.0, 0.1, 0.01):
    torch.manual_seed(0)
    h = torch.randn(500, 100)                       # (examples, units), standard deviation 1
    sizes = []
    for layer in range(10):
        weight = torch.randn(100, 100) * s
        h = h @ weight                              # (500, 100)
        sizes.append(f"{h.std().item():.0e}")
    print(s, " ".join(sizes))
```

After ten layers the signal has grown to 10 billion or shrunk to a ten-billionth, and on the way back the gradients suffer
the same fate. So the rule is **a standard deviation near 1 / sqrt(n_in)**. An activation changes the factor: after ReLU,
which sets about half of the values to 0, it is `sqrt(2 / n_in)`. A bias may start at 0, because random weights already
make the units different.

::: quiz
A network with one hidden layer of 64 units is built with every weight at 0.1 and every bias at 0. It has no dropout. What
does the hidden layer look like after a long training?

- [x] 64 copies of a single unit :: Equal weights give equal outputs, equal gradients and equal steps. Nothing ever makes two units different.
- [ ] 64 different units, since the gradients pull them apart :: A unit's gradient depends on its own weights and on the weight that leads from it to the output. Where should a difference between two units come from?
- [ ] All weights are still 0.1, since no gradient reaches them :: The output depends on these weights, so gradients do arrive. Compare the gradient of one unit with that of its neighbour.
- [ ] All weights have shrunk to nearly 0 :: Signals shrink from layer to layer when weights start too small. That is a question of size, and nothing here pulls the weights to 0.
:::

## Your turn

::: arrange
A module that multiplies each input by a trainable factor of its own. Build it and print one result.

```python
import torch
import torch.nn as nn
class Stretch(nn.Module):
    def __init__(self, n):
        super().__init__()
        self.factor = nn.Parameter(torch.full((n,), 3.0))
    def forward(self, x):
        return x * self.factor
model = Stretch(2)
print(model(torch.tensor([1.0, 4.0])).tolist())
```
:::

::: exercise lmod01 complete
Which reader suits which book? A module that scores every pair with a trainable table. Register what has to be trained,
then compute all scores at once.
:::

::: exercise lmod02 write
A panel of judges, each a small layer, and a fixed amount of trust in each. Decide for every tensor how it has to be
stored.
:::

::: explain
A module holds a table of fixed numbers in `self.table = torch.tensor([...])`. On a GPU it stops with an error about two
devices. Why, and why is turning the table into an `nn.Parameter` not the right repair?
---
`model.to(device)` moves only what is registered, and a plain tensor is not, so the table stays on the CPU. As a parameter
it would be moved and saved, but it would also be handed to the optimiser, and training would change numbers that should
stay fixed. `register_buffer` is made for this: moved and saved, never trained.
:::

## How to recognise it

Think of the register whenever something about a model is silently ignored: a layer that does not learn, a name that is
missing from the saved file, a tensor on the wrong device. The first check takes one line: print the names and shapes in
`model.named_parameters()`, and compare their total with the count on paper.

Not everything needs a module. A function without numbers of its own, such as a sum or a reshape, can stay a function.

In the gym, "Writing nn.Modules: Linear and MLP" (pt06) asks for the layers used here as if they were not in the library,
and "Forward Hooks: Capturing Intermediate Features" (pt14) looks inside a model through its registered names.
