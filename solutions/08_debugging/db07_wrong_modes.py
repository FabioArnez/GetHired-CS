"""db07 · Wrong Modes: BatchNorm, Dropout and MC Dropout (3 bugs)  (medium · 20 min)

Skills: model.train() / model.eval(), BatchNorm statistics, MC dropout      Similar: Gal & Ghahramani (2016)
Why it matters: train/eval mode bugs never crash (almost), they just make numbers wrong: evaluation
that changes the model, uncertainty estimates that corrupt it, training that silently turns dropout
off. Uncertainty and reliability teams use MC dropout routinely, so they expect you to get it right.

The situation
-------------
`Net` is an MLP with BatchNorm1d and Dropout (given, correct). Three helpers use it:

  * `evaluate(model, x, y) -> float`: accuracy of the deterministic model (dropout off, BatchNorm with
    its running statistics). It must not change the model's parameters or buffers, and its result must
    not depend on how many examples are evaluated together.
  * `train(model, x, y, x_val, y_val, steps, eval_every, ...) -> list[float]`: minibatch training;
    every `eval_every` steps it appends evaluate(model, x_val, y_val) to the history. Every training
    step must run in training mode (dropout on, BatchNorm with batch statistics, running statistics
    updated once per step).
  * `mc_dropout_predict(model, x, n_samples) -> (n_samples, N, C)`: softmax probabilities from
    `n_samples` stochastic forward passes with dropout ON but BatchNorm in eval mode (running
    statistics, not updated). The model is left in eval mode.

Observed: validation accuracy fluctuates between two evaluations of the same checkpoint and depends
on the validation batch size; evaluating a single example raises "Expected more than 1 value per
channel when training". Computing MC-dropout uncertainties on a test set changes the model's later
deterministic predictions. And a colleague who fixed the evaluation reports a new symptom: from the
first evaluation on, the training loss curve changes character (the dropout noise disappears) and the
BatchNorm running statistics stop moving. There are exactly 3 bugs.

What the tests check
--------------------
  * evaluate: leaves every buffer unchanged, works on one example, matches a manual eval-mode accuracy.
  * train: BatchNorm's num_batches_tracked equals the number of training steps, and it learns.
  * mc_dropout_predict: leaves BatchNorm statistics unchanged; with p = 0 it equals the eval-mode
    prediction; with p > 0 the samples differ; works on one example; leaves the model in eval mode.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F

# >>> HIDE
HINTS = [
    "Snapshot the buffers ({n: b.clone() for n, b in model.named_buffers()}) before and after each helper. "
    "Which helpers change BatchNorm's running_mean or num_batches_tracked?",
    "torch.no_grad() only switches off gradient tracking; it does NOT change the behaviour of Dropout or "
    "BatchNorm. That is what model.eval() / model.train() do.",
    "model.train() is recursive: it puts BatchNorm in training mode too. For MC dropout, put the whole "
    "model in eval mode and then switch ONLY the nn.Dropout modules back to train mode.",
    "In the training loop, evaluate() switches the model to eval mode. Who switches it back?",
]
# <<< HIDE


class Net(nn.Module):
    def __init__(self, in_dim: int = 4, hidden: int = 32, n_classes: int = 3, p: float = 0.2):
        super().__init__()
        self.fc1 = nn.Linear(in_dim, hidden)
        self.bn = nn.BatchNorm1d(hidden)
        self.drop = nn.Dropout(p)
        self.fc2 = nn.Linear(hidden, n_classes)

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return self.fc2(self.drop(F.relu(self.bn(self.fc1(x)))))


def make_blobs(n: int = 300, seed: int = 0) -> tuple[torch.Tensor, torch.Tensor]:
    g = torch.Generator().manual_seed(seed)
    centres = torch.tensor([[2.0, 0.0, 0.0, 0.0], [0.0, 2.0, 0.0, 0.0], [0.0, 0.0, 2.0, 0.0]])
    y = torch.randint(0, 3, (n,), generator=g)
    x = centres[y] + 0.7 * torch.randn(n, 4, generator=g) + 5.0  # offset: BatchNorm statistics matter
    return x, y


def evaluate(model: nn.Module, x: torch.Tensor, y: torch.Tensor) -> float:
    # >>> SOLUTION
    model.eval()  # dropout off, BatchNorm uses (and does not update) its running statistics
    with torch.no_grad():  # no graph: saves memory, but does NOT change layer behaviour
        logits = model(x)
    return (logits.argmax(dim=1) == y).float().mean().item()
    # === STUB
    # with torch.no_grad():
    #     logits = model(x)
    # return (logits.argmax(dim=1) == y).float().mean().item()
    # <<< SOLUTION


def train(
    model: nn.Module,
    x: torch.Tensor,
    y: torch.Tensor,
    x_val: torch.Tensor,
    y_val: torch.Tensor,
    steps: int = 150,
    eval_every: int = 25,
    batch_size: int = 32,
    lr: float = 1e-2,
    seed: int = 0,
) -> list[float]:
    # >>> SOLUTION
    g = torch.Generator().manual_seed(seed)
    opt = torch.optim.Adam(model.parameters(), lr=lr)
    history = []
    for step in range(steps):
        model.train()  # every step: evaluate() below leaves the model in eval mode
        idx = torch.randint(0, len(x), (batch_size,), generator=g)
        loss = F.cross_entropy(model(x[idx]), y[idx])
        opt.zero_grad()
        loss.backward()
        opt.step()
        if (step + 1) % eval_every == 0:
            history.append(evaluate(model, x_val, y_val))
    return history
    # === STUB
    # g = torch.Generator().manual_seed(seed)
    # opt = torch.optim.Adam(model.parameters(), lr=lr)
    # history = []
    # model.train()
    # for step in range(steps):
    #     idx = torch.randint(0, len(x), (batch_size,), generator=g)
    #     loss = F.cross_entropy(model(x[idx]), y[idx])
    #     opt.zero_grad()
    #     loss.backward()
    #     opt.step()
    #     if (step + 1) % eval_every == 0:
    #         history.append(evaluate(model, x_val, y_val))
    # return history
    # <<< SOLUTION


def mc_dropout_predict(model: nn.Module, x: torch.Tensor, n_samples: int = 20) -> torch.Tensor:
    # >>> SOLUTION
    model.eval()
    for module in model.modules():  # re-enable ONLY the dropout layers
        if isinstance(module, nn.Dropout):
            module.train()
    with torch.no_grad():
        probs = torch.stack([model(x).softmax(dim=-1) for _ in range(n_samples)])
    model.eval()
    return probs
    # === STUB
    # model.train()
    # with torch.no_grad():
    #     probs = torch.stack([model(x).softmax(dim=-1) for _ in range(n_samples)])
    # model.eval()
    # return probs
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# The three bugs
# 1. evaluate() never calls model.eval(): torch.no_grad() only disables autograd. In train mode dropout
#    is active (accuracy fluctuates between identical calls), BatchNorm normalises with the statistics
#    of the evaluation batch (accuracy depends on batch size and composition; a batch of one crashes)
#    and every call updates the running statistics with validation data (evaluation changes the model).
#    Find it: evaluate the same checkpoint twice and with batch size 1; snapshot the buffers around the
#    call. Fix: model.eval() before the forward pass.
# 2. mc_dropout_predict() calls model.train(): dropout is on, as wanted, but so is BatchNorm's training
#    mode, so each of the n_samples passes normalises with test-batch statistics and pushes the running
#    statistics towards the test distribution. Later deterministic predictions change, and the MC
#    samples mix model uncertainty with batch composition. Find it: snapshot the BatchNorm buffers
#    around the call; with p = 0 every MC sample must equal the eval-mode prediction. Fix: model.eval(),
#    then .train() on the nn.Dropout modules only (nn.Dropout1d/2d/3d are separate classes: include
#    them if the model uses them).
# 3. train() calls model.train() once, before the loop. Once evaluate() is fixed, the first evaluation
#    switches to eval mode, and every later step trains with dropout off and BatchNorm frozen at its
#    running statistics (bug 1 was masking this one: fixing a bug can expose another):
#    regularisation silently disappears (the curve "changes character") and the running statistics
#    stop following the changing features. Fix: model.train() at the start of every step (or right
#    after each evaluation). A helper that restores the previous mode also works:
#    was_training = model.training; ...; model.train(was_training).
#
# Method
# * Assert modes where they matter: assert model.training at the top of the training step;
#   assert not any(m.training for m in model.modules() if isinstance(m, nn.BatchNorm1d)) in eval code.
# * Snapshot buffers around any function that "only reads" the model.
# * Evaluate the same checkpoint twice and with two batch sizes: the numbers must be identical.
#
# Follow-ups
# * Why does MC dropout approximate Bayesian inference? Dropout training ~ variational inference with a
#   Bernoulli approximate posterior over weights (Gal & Ghahramani, 2016); averaging T stochastic passes
#   approximates the posterior predictive. Its quality is debated; deep ensembles are usually stronger.
# * Which uncertainty to report? Predictive entropy of the mean (total), mean of per-sample entropies
#   (aleatoric part), their difference = mutual information (epistemic, the BALD score).
# * BatchNorm with batch size 1 at train time: batch statistics are undefined; use GroupNorm/LayerNorm
#   or freeze BN (common when fine-tuning detection models with small batches).
# Related: db01 (training loop), db06 (an EMA teacher kept in eval mode).
# <<< HIDE
