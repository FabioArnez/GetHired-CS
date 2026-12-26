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
     * initialize every parameter uniformly in [-1/sqrt(H), 1/sqrt(H)] (PyTorch's default)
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

# >>> HIDE
HINTS = [
    "Create the four tensors with nn.Parameter(torch.empty(...)), then nn.init.uniform_(p, -k, k) with "
    "k = 1 / math.sqrt(hidden_size) for every p in self.parameters().",
    "gates = x @ self.weight_ih.T + self.bias_ih + h @ self.weight_hh.T + self.bias_hh; "
    "i, f, g, o = gates.chunk(4, dim=-1). Only g uses tanh; i, f, o use sigmoid.",
    "Use the NEW cell state for the output: h = o * torch.tanh(c_new).",
    "LSTM.forward: state = None; for t in range(T): state = self.cell(x[:, t], state); collect state[0]; "
    "return torch.stack(outputs, dim=1), state.",
]
# <<< HIDE


class LSTMCell(nn.Module):
    def __init__(self, input_size: int, hidden_size: int):
        super().__init__()
        # >>> SOLUTION
        self.input_size, self.hidden_size = input_size, hidden_size
        H = hidden_size
        self.weight_ih = nn.Parameter(torch.empty(4 * H, input_size))  # rows: [i; f; g; o]
        self.weight_hh = nn.Parameter(torch.empty(4 * H, H))
        self.bias_ih = nn.Parameter(torch.empty(4 * H))
        self.bias_hh = nn.Parameter(torch.empty(4 * H))  # redundant with bias_ih; kept for cuDNN parity
        bound = 1.0 / math.sqrt(H)
        for p in self.parameters():
            nn.init.uniform_(p, -bound, bound)
        # === STUB
        # # TODO: store self.hidden_size; create nn.Parameter tensors
        # #   self.weight_ih (4H, input_size), self.weight_hh (4H, H), self.bias_ih (4H,), self.bias_hh (4H,)
        # # and initialize them uniformly in [-1/sqrt(H), 1/sqrt(H)].
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(
        self, x: torch.Tensor, state: tuple[torch.Tensor, torch.Tensor] | None = None
    ) -> tuple[torch.Tensor, torch.Tensor]:
        # >>> SOLUTION
        if state is None:
            zeros = x.new_zeros(x.shape[0], self.hidden_size)
            state = (zeros, zeros)
        h, c = state
        gates = x @ self.weight_ih.T + self.bias_ih + h @ self.weight_hh.T + self.bias_hh  # (B, 4H)
        i, f, g, o = gates.chunk(4, dim=-1)  # PyTorch order: input, forget, cell candidate, output
        i, f, o = torch.sigmoid(i), torch.sigmoid(f), torch.sigmoid(o)
        g = torch.tanh(g)
        c = f * c + i * g  # additive update: the "constant error carousel"
        h = o * torch.tanh(c)
        return h, c
        # <<< SOLUTION


class LSTM(nn.Module):
    def __init__(self, input_size: int, hidden_size: int):
        super().__init__()
        # >>> SOLUTION
        self.cell = LSTMCell(input_size, hidden_size)
        # === STUB
        # # TODO: self.cell = LSTMCell(input_size, hidden_size)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(
        self, x: torch.Tensor, state: tuple[torch.Tensor, torch.Tensor] | None = None
    ) -> tuple[torch.Tensor, tuple[torch.Tensor, torch.Tensor]]:
        # >>> SOLUTION
        outputs = []
        for t in range(x.shape[1]):  # sequential: step t needs the state from step t-1
            state = self.cell(x[:, t], state)
            outputs.append(state[0])
        return torch.stack(outputs, dim=1), state  # (B, T, H), (h_T, c_T)
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Why the cell state fixes vanishing gradients: along the direct path, dc_t / dc_{t-1} = diag(f_t), so
#   the gradient from step T back to step 0 is (roughly) the product of forget gates, which the network
#   can hold near 1. In a vanilla RNN, dh_t / dh_{t-1} = diag(tanh'(.)) W_hh, and a product of T such
#   Jacobians shrinks (or explodes) geometrically. The additive update c' = f c + i g is Hochreiter &
#   Schmidhuber's "constant error carousel" (the 1997 LSTM had no forget gate, i.e. f = 1; Gers et al.
#   2000 added it so the cell can reset). The tests check the carousel: with f = 1 and i = 0,
#   c_T = c_0 and dc_T / dc_0 = I after 50 steps.
# * Practical tip: initialize the forget-gate bias to 1 (Jozefowicz et al., 2015) so memories persist
#   early in training; PyTorch does NOT do this by default.
# * Cost: O(T * B * 4H * (I + H)) FLOPs. Speed-up: compute x W_ih^T + b_ih for all T steps in one big
#   matmul before the loop; only the h W_hh^T part is truly sequential. That sequential dependency is why
#   Transformers (parallel over time in training) replaced LSTMs, and why SSMs / linear RNNs (Mamba, xLSTM's
#   mLSTM) use recurrences that can be computed with a parallel scan.
# * Pitfalls: gate order (PyTorch: i, f, g, o; Keras: i, f, c, o; some papers differ); sigmoid on g; tanh of
#   the OLD cell for h; forgetting one of the two biases when loading PyTorch weights; nn.LSTM returns h_n
#   of shape (num_layers * num_directions, B, H), not (B, H).
# * Follow-ups an interviewer may ask:
#   - GRU? Two gates (update z, reset r), no separate cell: h' = (1 - z) h + z tanh(W x + U (r * h)).
#     Fewer parameters (3 blocks instead of 4), similar quality.
#   - The MDN-RNN in World Models? An LSTM (256 units) that takes (z_t, a_t) and outputs the parameters of
#     a Gaussian mixture over z_{t+1}; a temperature on the mixture makes "dreams" harder for the
#     controller, which reads [z_t, h_t].
#   - Gradient clipping? Still used with LSTMs: the carousel stops vanishing, not exploding gradients.
# * Related: ar14 (VAE, the V model), ar05 (Transformer baseline), wm08 (latent world-model training).
# <<< HIDE
