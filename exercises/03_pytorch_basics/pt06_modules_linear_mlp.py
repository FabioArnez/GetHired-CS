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


class MyLinear(nn.Module):
    def __init__(self, in_features: int, out_features: int, bias: bool = True):
        super().__init__()
        # TODO: store in_features / out_features; create self.weight (out, in) and self.bias (out,)
        #       as nn.Parameter (or register_parameter("bias", None)); call self.reset_parameters()
        raise NotImplementedError

    def reset_parameters(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


class MLP(nn.Module):
    def __init__(self, sizes: list[int], activation: type[nn.Module] = nn.ReLU, dropout: float = 0.0):
        super().__init__()
        # TODO: build the layers and register them (e.g. self.net = nn.Sequential(*layers))
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError


class Standardize(nn.Module):
    def __init__(self, mean: torch.Tensor, std: torch.Tensor, eps: float = 1e-6):
        super().__init__()
        self.eps = eps
        # TODO: store mean and std as buffers named "mean" and "std"
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError
