import math

import torch

from gymlib.loader import load_for

m = load_for(__file__)


def test_accuracy_function():
    logits = torch.tensor([[2.0, 0.0], [0.0, 3.0], [1.0, 0.0], [0.0, 1.0]])
    y = torch.tensor([0, 1, 1, 1])
    assert abs(m.accuracy(logits, y) - 0.75) < 1e-6


def test_accuracy_with_three_classes():
    logits = torch.eye(3).repeat(2, 1)  # predictions 0,1,2,0,1,2
    y = torch.tensor([0, 1, 2, 2, 1, 0])
    assert abs(m.accuracy(logits, y) - 4 / 6) < 1e-6


def test_initial_loss_is_log_num_classes():
    _, losses, _ = m.train_classifier(steps=1)
    assert abs(losses[0] - math.log(2)) < 0.25, f"step-0 loss {losses[0]:.3f}, expected about log(2)"


def test_loss_decreases_a_lot():
    _, losses, _ = m.train_classifier()
    assert losses[-1] < 0.2 * losses[0], f"loss went from {losses[0]:.3f} to {losses[-1]:.3f}"


def test_reaches_high_accuracy():
    _, _, acc = m.train_classifier()
    assert acc > 0.95, f"final training accuracy {acc:.3f}"
