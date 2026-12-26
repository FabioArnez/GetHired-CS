"""ar17 · LSTM Cell from Scratch  (medium · 25 min)

Skills: gate arithmetic, PyTorch's packed weight layout, unrolling in time      Similar: nn.LSTMCell, nn.LSTM
Why it matters: recurrent models are back (world-model RNNs, SSMs, xLSTM), and "write an LSTM cell"
checks gate bookkeeping and whether you can explain why the cell state fixes vanishing gradients.
World Models' M component (the MDN-RNN) is an LSTM.

Problem
-------
1. `LSTMCell(input_size, hidden_size)` with PyTorch's parameter names and layout (the tests copy the
   weights into nn.LSTMCell / nn.LSTM):
     * `weight_ih`: (4H, input_size), `weight_hh`: (4H, H), `bias_ih`: (4H,), `bias_hh`: (4H,)
     * the 4H rows are stacked in gate order i, f, g, o (input, forget, cell candidate, output)
     * initialise every parameter uniformly in [-1/sqrt(H), 1/sqrt(H)] (PyTorch's default)
   `forward(x, state=None) -> (h, c)` for one time step, x: (B, input_size), state = (h, c), each
   (B, H), zeros when None:

       gates = x W_ih^T + b_ih + h W_hh^T + b_hh          (B, 4H) -> split into i, f, g, o
       i = sigmoid(i), f = sigmoid(f), g = tanh(g), o = sigmoid(o)
       c' = f * c + i * g
       h' = o * tanh(c')

2. `LSTM(input_size, hidden_size)`: one layer, batch-first, with attribute `self.cell = LSTMCell(...)`.
   `forward(x, state=None) -> (outputs, (h_T, c_T))`, x: (B, T, input_size), outputs: (B, T, H) = the
   hidden state after every step; (h_T, c_T) the final state, each (B, H).

Examples
--------
    cell = LSTMCell(3, 5);  h, c = cell(torch.randn(2, 3))              # (2, 5), (2, 5)
    lstm = LSTM(3, 5);      out, (h, c) = lstm(torch.randn(2, 7, 3))    # (2, 7, 5), (2, 5), (2, 5)
    out[:, -1] == h

Shapes
------
    x (B, I) @ W_ih^T (I, 4H) -> (B, 4H);  h (B, H) @ W_hh^T (H, 4H) -> (B, 4H);  chunk(4) -> 4 x (B, H)

Aim for
-------
One matmul per weight matrix per step (all four gates at once), no loop over gates. A loop over time
steps is unavoidable in LSTM.forward: that sequential dependency is the LSTM's main cost.
"""

from __future__ import annotations

import math

import torch
import torch.nn as nn


class LSTMCell(nn.Module):
    def __init__(self, input_size: int, hidden_size: int):
        super().__init__()
        # TODO: store self.hidden_size; create nn.Parameter tensors
        #   self.weight_ih (4H, input_size), self.weight_hh (4H, H), self.bias_ih (4H,), self.bias_hh (4H,)
        # and initialise them uniformly in [-1/sqrt(H), 1/sqrt(H)].
        raise NotImplementedError

    def forward(
        self, x: torch.Tensor, state: tuple[torch.Tensor, torch.Tensor] | None = None
    ) -> tuple[torch.Tensor, torch.Tensor]:
        # TODO: your code here
        raise NotImplementedError


class LSTM(nn.Module):
    def __init__(self, input_size: int, hidden_size: int):
        super().__init__()
        # TODO: self.cell = LSTMCell(input_size, hidden_size)
        raise NotImplementedError

    def forward(
        self, x: torch.Tensor, state: tuple[torch.Tensor, torch.Tensor] | None = None
    ) -> tuple[torch.Tensor, tuple[torch.Tensor, torch.Tensor]]:
        # TODO: your code here
        raise NotImplementedError
