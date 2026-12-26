Questions for the placement check: does the learner know what a module registers, and which line of a training step
changes what?

::: predict
What does this print?

```python
import torch
import torch.nn as nn

class Net(nn.Module):
    def __init__(self):
        super().__init__()
        self.first = nn.Linear(6, 2)
        self.scale = torch.ones(5)
        self.rest = nn.ModuleList([nn.Linear(2, 2, bias=False) for _ in range(2)])

print(sum(p.numel() for p in Net().parameters()))
```

`first` has 6 * 2 weights and 2 biases, 14 in all. The two layers in the `ModuleList` have 4 weights each. `scale` is a
plain tensor, not an `nn.Parameter`, so it is not counted: 14 + 8 = 22.
:::

::: quiz
A model with linear layers, dropout and batch normalisation is in training mode. Which of these lines, run on its own, can
change a value in `model.state_dict()`?

- [ ] `loss.backward()` :: It fills the `.grad` of the parameters. The parameters themselves stay as they are until the optimiser steps, and gradients are not in the state dict.
- [x] `model(x)` :: In training mode a forward pass updates the running averages of batch normalisation. They are buffers, and buffers are in the state dict.
- [ ] `optimizer.zero_grad()` :: It empties the `.grad` of the parameters, and gradients are not in the state dict.
- [ ] `model.eval()` :: It sets a flag on every layer, which changes what later forward passes do. The flag is not in the state dict.
:::
