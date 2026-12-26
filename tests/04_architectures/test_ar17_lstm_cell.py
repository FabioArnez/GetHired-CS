import math

import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)

I, H = 3, 5


def make_cell():
    torch.manual_seed(0)
    return m.LSTMCell(I, H)


def make_lstm():
    torch.manual_seed(0)
    return m.LSTM(I, H)


def torch_lstm_from(cell):
    ref = nn.LSTM(I, H, batch_first=True)
    with torch.no_grad():
        ref.weight_ih_l0.copy_(cell.weight_ih)
        ref.weight_hh_l0.copy_(cell.weight_hh)
        ref.bias_ih_l0.copy_(cell.bias_ih)
        ref.bias_hh_l0.copy_(cell.bias_hh)
    return ref


def test_parameter_names_shapes_and_init():
    cell = make_cell()
    shapes = {name: tuple(p.shape) for name, p in cell.named_parameters()}
    want = {"weight_ih": (4 * H, I), "weight_hh": (4 * H, H), "bias_ih": (4 * H,), "bias_hh": (4 * H,)}
    assert shapes == want, f"parameters {shapes}, expected {want}"
    bound = 1 / math.sqrt(H)
    for name, p in cell.named_parameters():
        assert p.abs().max() <= bound and p.abs().max() > 0.5 * bound, f"{name}: expected U(-1/sqrt(H), 1/sqrt(H))"


def test_cell_matches_nn_lstmcell():
    cell = make_cell()
    ref = nn.LSTMCell(I, H)
    ref.load_state_dict(cell.state_dict())  # same names and layout
    x, h0, c0 = torch.randn(4, I), torch.randn(4, H), torch.randn(4, H)
    h, c = cell(x, (h0, c0))
    h_ref, c_ref = ref(x, (h0, c0))
    assert h.shape == (4, H) and c.shape == (4, H)
    torch.testing.assert_close(c, c_ref, atol=1e-6, rtol=1e-5, msg="cell state differs from nn.LSTMCell")
    torch.testing.assert_close(h, h_ref, atol=1e-6, rtol=1e-5, msg="hidden state differs from nn.LSTMCell")


def test_cell_default_state_is_zeros():
    cell = make_cell()
    ref = nn.LSTMCell(I, H)
    ref.load_state_dict(cell.state_dict())
    x = torch.randn(2, I)
    h, c = cell(x)
    h_ref, c_ref = ref(x)
    torch.testing.assert_close(h, h_ref, atol=1e-6, rtol=1e-5)
    torch.testing.assert_close(c, c_ref, atol=1e-6, rtol=1e-5)


def test_sequence_matches_nn_lstm():
    lstm = make_lstm()
    ref = torch_lstm_from(lstm.cell)
    x = torch.randn(2, 7, I)
    out, (h, c) = lstm(x)
    out_ref, (h_ref, c_ref) = ref(x)
    assert out.shape == (2, 7, H), f"outputs must be (B, T, H) = (2, 7, {H}), got {tuple(out.shape)}"
    torch.testing.assert_close(out, out_ref, atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(h, h_ref[0], atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(c, c_ref[0], atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(out[:, -1], h, msg="the last output must be the final hidden state")


def test_sequence_with_initial_state_and_gradients_match():
    lstm = make_lstm()
    ref = torch_lstm_from(lstm.cell)
    x, h0, c0 = torch.randn(3, 5, I), torch.randn(3, H), torch.randn(3, H)
    out, (h, c) = lstm(x, (h0, c0))
    out_ref, (h_ref, c_ref) = ref(x, (h0[None], c0[None]))
    torch.testing.assert_close(out, out_ref, atol=1e-5, rtol=1e-5)
    torch.testing.assert_close(c, c_ref[0], atol=1e-5, rtol=1e-5)
    (out.pow(2).sum() + c.sum()).backward()
    (out_ref.pow(2).sum() + c_ref.sum()).backward()
    torch.testing.assert_close(lstm.cell.weight_hh.grad, ref.weight_hh_l0.grad, atol=1e-5, rtol=1e-4)
    torch.testing.assert_close(lstm.cell.bias_ih.grad, ref.bias_ih_l0.grad, atol=1e-5, rtol=1e-4)


def test_constant_error_carousel():
    # Forget gate saturated open (f = 1), input gate shut (i = 0): the cell state is copied unchanged
    # through time, and so is its gradient. Gate order i, f, g, o decides which bias block is which.
    lstm = make_lstm()
    with torch.no_grad():
        for p in lstm.cell.parameters():
            p.zero_()
        lstm.cell.bias_hh[0:H] = -30.0  # i -> 0
        lstm.cell.bias_hh[H : 2 * H] = 30.0  # f -> 1
    c0 = torch.randn(2, H, requires_grad=True)
    x = torch.randn(2, 50, I)
    _, (h, c) = lstm(x, (torch.zeros(2, H), c0))
    torch.testing.assert_close(c, c0.detach(), msg="with f = 1 and i = 0 the cell state must be carried unchanged")
    torch.testing.assert_close(h, torch.sigmoid(torch.tensor(0.0)) * torch.tanh(c0.detach()),
                               msg="h = o * tanh(c) with o = sigmoid(0) = 0.5")
    c.sum().backward()
    torch.testing.assert_close(c0.grad, torch.ones(2, H), msg="d c_T / d c_0 must be 1 through 50 steps")
