"""un06 · Deep Ensembles with Heteroscedastic Gaussian Heads  (medium · 35 min)

Skills: two-headed nn.Module, Gaussian NLL, training loop (PyTorch)     Similar: Lakshminarayanan et al. 2017
Why it matters: deep ensembles are the baseline every uncertainty method is compared against,
and "separate aleatoric from epistemic in regression" is a standard whiteboard question. The
live-coding version checks a clean module, a correct NLL, a tidy training loop, and the mixture
moments, which is exactly what robustness and model-evaluation teams do day to day.

Problem
-------
PyTorch. 1-D (or low-dimensional) regression, x (N, in_dim), y (N, 1).

  * class GaussianMLP(nn.Module), GaussianMLP(in_dim=1, hidden=64)
        Layers: Linear(in_dim, hidden) -> ReLU -> Linear(hidden, hidden) -> ReLU -> Linear(hidden, 2).
        forward(x) -> (mu, log_var), each (N, 1): column 0 of the last layer is the mean, column 1
        the log-variance, clamped to [-10, 10] for numerical safety.
  * gaussian_nll(mu, log_var, y) -> scalar tensor
        mean over the batch of 0.5 * (log_var + (y - mu)^2 / exp(log_var)): the Gaussian negative
        log-likelihood without the constant 0.5 log(2 pi). This is exactly
        F.gaussian_nll_loss(mu, y, log_var.exp(), full=False, reduction="mean") (the tests check it;
        do not call it).
  * train_ensemble(x, y, n_members=5, steps=300, lr=1e-2, seed=0) -> list[GaussianMLP]
        For member k: torch.manual_seed(seed + k), build a GaussianMLP(x.shape[1]), train it with
        full-batch Adam(lr) on gaussian_nll for `steps` steps. Different initialisations are the only
        source of diversity here (no bootstrap).
  * ensemble_predict(models, x) -> (mean, aleatoric, epistemic, total), each (N, 1), no grad
        Treat the ensemble as a uniform mixture of the M Gaussians N(mu_m, var_m):
            mean      = (1/M) sum_m mu_m
            aleatoric = (1/M) sum_m var_m                     average predicted noise
            epistemic = (1/M) sum_m (mu_m - mean)^2           spread of the means (divide by M, not M-1)
            total     = aleatoric + epistemic                 = variance of the mixture

Examples
--------
    two members with (mu, var) = (0, 1) and (2, 3) at some x:
        mean 1.0, aleatoric 2.0, epistemic 1.0, total 3.0
    Trained on x in [-1, 1]: epistemic is tiny inside [-1, 1] and much larger at x = 3.

Shapes
------
    x (N, in_dim) -> mu, log_var (N, 1);  M members stacked -> (M, N, 1) -> reduce over axis 0

Aim for
-------
Say "law of total variance" when you write the combination, and say why the population
variance (1/M) is the right one here.
"""

from __future__ import annotations

import torch
import torch.nn as nn

# >>> HIDE
HINTS = [
    "GaussianMLP: one nn.Sequential for the whole network with 2 outputs; forward splits them with "
    "out[:, :1] and out[:, 1:] (slicing keeps the (N, 1) shape).",
    "NLL: 0.5 * (log_var + (y - mu) ** 2 * torch.exp(-log_var)).mean(). Multiplying by exp(-log_var) avoids "
    "a division and is stable.",
    "Training loop per member: opt.zero_grad(); mu, log_var = model(x); loss = gaussian_nll(...); "
    "loss.backward(); opt.step().",
    "ensemble_predict: under torch.no_grad(), stack the members' mu and exp(log_var) into (M, N, 1) tensors; "
    "epistemic = mus.var(dim=0, unbiased=False).",
]
# <<< HIDE


class GaussianMLP(nn.Module):
    def __init__(self, in_dim: int = 1, hidden: int = 64):
        super().__init__()
        # >>> SOLUTION
        self.net = nn.Sequential(
            nn.Linear(in_dim, hidden), nn.ReLU(),
            nn.Linear(hidden, hidden), nn.ReLU(),
            nn.Linear(hidden, 2),  # (mu, log_var)
        )
        # === STUB
        # # TODO: self.net = Linear(in_dim, hidden) -> ReLU -> Linear(hidden, hidden) -> ReLU -> Linear(hidden, 2)
        # raise NotImplementedError
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # >>> SOLUTION
        out = self.net(x)
        mu, log_var = out[:, :1], out[:, 1:]
        return mu, log_var.clamp(-10.0, 10.0)  # keeps exp(-log_var) finite early in training
        # <<< SOLUTION


def gaussian_nll(mu: torch.Tensor, log_var: torch.Tensor, y: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return 0.5 * (log_var + (y - mu) ** 2 * torch.exp(-log_var)).mean()
    # <<< SOLUTION


def train_ensemble(
    x: torch.Tensor, y: torch.Tensor, n_members: int = 5, steps: int = 300, lr: float = 1e-2, seed: int = 0
) -> list[GaussianMLP]:
    # >>> SOLUTION
    members = []
    for k in range(n_members):
        torch.manual_seed(seed + k)  # a different initialisation per member: the source of diversity
        model = GaussianMLP(x.shape[1])
        opt = torch.optim.Adam(model.parameters(), lr=lr)
        for _ in range(steps):
            opt.zero_grad()
            mu, log_var = model(x)
            loss = gaussian_nll(mu, log_var, y)
            loss.backward()
            opt.step()
        members.append(model)
    return members
    # <<< SOLUTION


def ensemble_predict(
    models: list[nn.Module], x: torch.Tensor
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor, torch.Tensor]:
    # >>> SOLUTION
    with torch.no_grad():
        outs = [model(x) for model in models]
        mus = torch.stack([mu for mu, _ in outs])  # (M, N, 1)
        variances = torch.stack([log_var.exp() for _, log_var in outs])  # (M, N, 1)
    mean = mus.mean(dim=0)
    aleatoric = variances.mean(dim=0)  # E_m[var_m]
    epistemic = mus.var(dim=0, unbiased=False)  # Var_m[mu_m], population variance of the mixture weights
    return mean, aleatoric, epistemic, aleatoric + epistemic
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: M independent trainings (embarrassingly parallel) and M forward passes at test time.
#   Cheaper relatives: snapshot ensembles, BatchEnsemble, multi-head/shared-trunk ensembles, MC dropout
#   (un05), last-layer Laplace; all trade diversity for cost.
# * Law of total variance: Var[y] = E_m[Var[y | m]] + Var_m[E[y | m]] for the uniform mixture over m.
#   That is why epistemic uses 1/M: we compute the variance OF the mixture, not an unbiased estimate of
#   a population of means. (For M = 5 the difference is a factor 5/4, not negligible.)
# * Why log_var: variance must be positive; exp keeps it so, and the NLL is then smooth in log_var.
#   Softplus(raw) + eps is the other common choice (gentler for large values). Clamp or add a floor:
#   otherwise a perfectly fitted point drives var -> 0 and the loss -> -inf.
# * Training pitfalls:
#     - the NLL down-weights points with large predicted variance, so the mean can get stuck fitting
#       only the easy region ("rich get richer"). Fixes: warm up with MSE, beta-NLL (Seitzer et al. 2022,
#       weight the loss by var^beta with stop-gradient), or separate mean/variance learning rates.
#     - mixing up F.gaussian_nll_loss's argument order (input, target, var) and passing log_var as var.
#     - evaluating the mixture NLL as the average of the members' NLLs: the mixture density is
#       (1/M) sum_m N(y; mu_m, var_m), use logsumexp over members.
# * What the test shows: with ReLU networks, members agree where there is data and extrapolate linearly
#   with different slopes elsewhere, so epistemic variance grows away from the data while aleatoric
#   variance tracks the noise level only where it was observed. Far from the data the aleatoric head is
#   also an extrapolation: do not trust it there (the method has no guarantee that epistemic "wins").
# * Follow-ups:
#     - "Why do random inits give diversity?" Different basins of a non-convex loss; functional
#       diversity is what matters (Fort et al. 2019). Bootstrapping the data usually hurts deep nets.
#     - "Classification?" Average the probabilities, then un04's entropy/MI decomposition.
#     - "Calibrate the intervals?" Ensembles are often still miscalibrated: conformalise them
#       (split conformal on |y - mean| / sqrt(total), a normalised score) as in un08/un09.
#     - "World models?" Ensembles of dynamics models (PETS, MBPO) use epistemic disagreement to
#       penalise or explore uncertain regions; the same decomposition applies per predicted step.
# * Related: un04 (classification analogue), un05 (MC dropout), un09 (conformal on rollouts).
# <<< HIDE
