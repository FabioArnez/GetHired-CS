"""pt06 · Writing nn.Modules: Linear and MLP  (easy · 20 min)

Skills: nn.Parameter, register_buffer, nn.Sequential / nn.ModuleList, default initialisation
Similar: "implement nn.Linear" warm-ups
Why it matters: every architecture question starts with "write the module". Interviewers look
for correctly registered parameters (so optimisers and .to(device) see them), buffers for
non-trainable state, and knowing what PyTorch's default initialisation actually is.

Background
----------
  * Assigning an nn.Parameter (or an nn.Module) as an attribute inside __init__ REGISTERS it:
    it shows up in .parameters(), .state_dict(), and moves with .to(). A plain tensor
    attribute, or modules kept in a plain Python list, are invisible to all of that.
  * register_buffer(name, tensor): state that is saved and moved with the module but is not
    trained (running statistics, normalisation constants, masks).
  * Optional parameters: register_parameter("bias", None) keeps `self.bias` defined (as None).
  * nn.Linear's default init (reset_parameters): kaiming_uniform_(weight, a=sqrt(5)), which is
    U(-1/sqrt(fan_in), 1/sqrt(fan_in)), then bias ~ U(-1/sqrt(fan_in), 1/sqrt(fan_in)).

Problem
-------
  1. `MyLinear(in_features, out_features, bias=True)`, a drop-in nn.Linear:
       - `self.weight`: Parameter (out_features, in_features); `self.bias`: Parameter
         (out_features,) or None when bias=False (registered, so state_dict has no "bias").
       - `reset_parameters()`: the same initialisation as nn.Linear, drawing random numbers in
         the same order (weight first, then bias), so that after torch.manual_seed(s) your
         layer and nn.Linear get IDENTICAL values. __init__ calls it.
       - `forward(x)`: x (..., in_features) -> (..., out_features), y = x W^T + b.
         Do not call nn.Linear or F.linear.
  2. `MLP(sizes, activation=nn.ReLU, dropout=0.0)`: sizes = [d_in, h_1, ..., h_k, d_out].
     nn.Linear(sizes[i], sizes[i+1]) for each consecutive pair; after every layer EXCEPT the
     last, an `activation()` instance and, if dropout > 0, nn.Dropout(dropout). The output
     layer has no activation (it returns logits). Use nn.Linear here (the tests look for it)
     and register everything (nn.Sequential or nn.ModuleList).
  3. `Standardize(mean, std, eps=1e-6)`: forward(x) = (x - mean) / (std + eps), where COPIES of
     the given mean and std tensors are stored as BUFFERS named "mean" and "std" (not
     parameters, not plain attributes): they must appear in state_dict and follow
     .to(dtype) / .double().

Examples
--------
    torch.manual_seed(0); a = MyLinear(5, 3)
    torch.manual_seed(0); b = nn.Linear(5, 3)
    torch.equal(a.weight, b.weight) and torch.equal(a.bias, b.bias)     -> True
    MyLinear(5, 3, bias=False).state_dict().keys()                       -> ['weight']
    MLP([4, 16, 16, 2])  ->  Linear(4,16), ReLU, Linear(16,16), ReLU, Linear(16,2)
    sorted(Standardize(torch.zeros(3), torch.ones(3)).state_dict())     -> ['mean', 'std']

Aim for
-------
Clean, idiomatic modules. Say where each tensor is registered and why.
"""

from __future__ import annotations

import math

import torch
import torch.nn as nn

# >>> HIDE
HINTS = [
    "MyLinear.__init__: self.weight = nn.Parameter(torch.empty(out_features, in_features)); for the bias "
    "either nn.Parameter(torch.empty(out_features)) or self.register_parameter('bias', None). Then "
    "self.reset_parameters().",
    "reset_parameters: nn.init.kaiming_uniform_(self.weight, a=math.sqrt(5)), then "
    "nn.init.uniform_(self.bias, -b, b) with b = 1 / math.sqrt(in_features). Order matters for the RNG.",
    "MLP: build a Python list of layers in a loop over zip(sizes[:-1], sizes[1:]); append the activation "
    "(and dropout) unless it is the last layer; wrap with nn.Sequential(*layers).",
    "Standardize: self.register_buffer('mean', mean.detach().clone()) and the same for std.",
]
# <<< HIDE


class MyLinear(nn.Module):
    def __init__(self, in_features: int, out_features: int, bias: bool = True):
        super().__init__()
        # >>> SOLUTION
        self.in_features, self.out_features = in_features, out_features
        self.weight = nn.Parameter(torch.empty(out_features, in_features))  # (out, in): y = x W^T
        if bias:
            self.bias = nn.Parameter(torch.empty(out_features))
        else:
            self.register_parameter("bias", None)  # attribute exists, not in state_dict
        self.reset_parameters()
        # === STUB
        # # TODO: store in_features / out_features; create self.weight (out, in) and self.bias (out,)
        # #       as nn.Parameter (or register_parameter("bias", None)); call self.reset_parameters()
        # raise NotImplementedError
        # <<< SOLUTION

    def reset_parameters(self) -> None:
        # >>> SOLUTION
        # a = sqrt(5) makes the kaiming bound gain * sqrt(3 / fan_in) = sqrt(1/3) * sqrt(3 / fan_in)
        # = 1 / sqrt(fan_in): the same U(-1/sqrt(fan_in), 1/sqrt(fan_in)) as the bias.
        nn.init.kaiming_uniform_(self.weight, a=math.sqrt(5))
        if self.bias is not None:
            bound = 1.0 / math.sqrt(self.in_features) if self.in_features > 0 else 0.0
            nn.init.uniform_(self.bias, -bound, bound)
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        y = x @ self.weight.T  # (..., in) @ (in, out) -> (..., out); matmul broadcasts leading dims
        if self.bias is not None:
            y = y + self.bias
        return y
        # <<< SOLUTION


class MLP(nn.Module):
    def __init__(self, sizes: list[int], activation: type[nn.Module] = nn.ReLU, dropout: float = 0.0):
        super().__init__()
        # >>> SOLUTION
        layers: list[nn.Module] = []
        n_layers = len(sizes) - 1
        for i, (d_in, d_out) in enumerate(zip(sizes[:-1], sizes[1:])):
            layers.append(nn.Linear(d_in, d_out))
            if i < n_layers - 1:  # hidden layers only: the output layer returns raw logits
                layers.append(activation())
                if dropout > 0:
                    layers.append(nn.Dropout(dropout))
        self.net = nn.Sequential(*layers)  # registers every layer (a plain list would not)
        # === STUB
        # # TODO: build the layers and register them (e.g. self.net = nn.Sequential(*layers))
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        return self.net(x)
        # <<< SOLUTION


class Standardize(nn.Module):
    def __init__(self, mean: torch.Tensor, std: torch.Tensor, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        # >>> SOLUTION
        # Buffers: saved in state_dict, moved/cast by .to(), never returned by .parameters().
        self.register_buffer("mean", mean.detach().clone())
        self.register_buffer("std", std.detach().clone())
        # === STUB
        # # TODO: store mean and std as buffers named "mean" and "std"
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        return (x - self.mean) / (self.std + self.eps)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Registration is done by nn.Module.__setattr__: it checks whether the value is a Parameter,
#   a Module or (via register_buffer) a buffer. That is why super().__init__() must run first
#   ("cannot assign parameter before Module.__init__() call"), and why a Python list of layers
#   is invisible: use nn.ModuleList / nn.ModuleDict / nn.Sequential.
# * Why the odd a = sqrt(5)? Historical: it reproduces the old Lua-Torch init
#   U(-1/sqrt(fan_in), 1/sqrt(fan_in)). It is NOT Kaiming-correct for ReLU nets (that would be
#   std = sqrt(2 / fan_in)); deep ReLU MLPs often use nn.init.kaiming_normal_(w,
#   nonlinearity="relu") or the transformer convention N(0, 0.02). Good follow-up question.
# * Weight layout (out, in) lets forward use x @ W.T, and each output unit's weights are one
#   contiguous row. F.linear computes addmm(b, x, W.T) in one fused kernel.
# * Buffers: register_buffer(..., persistent=False) keeps a buffer out of state_dict (e.g. a
#   causal mask you can rebuild). Buffers get cast by .double()/.half() only if floating point.
# * Dropout placement: after the activation of hidden layers; never on the output logits.
#   model.eval() disables it (pt07). nn.Dropout scales kept units by 1 / (1 - p) at train time,
#   so no rescaling is needed at test time ("inverted dropout").
# * Follow-ups: "count the parameters of MLP([784, 256, 10])" -> 784*256 + 256 + 256*10 + 10 =
#   203,530; "how would you share weights between two layers?" -> assign the same Parameter
#   object to both (weight tying); "LayerNorm / residual MLP block?" -> see pt13 and 04_architectures.
# * Related: pt01 (count_parameters), pt07 (train/eval), pt11 (parameter groups), pt13 (norms).
# <<< HIDE
