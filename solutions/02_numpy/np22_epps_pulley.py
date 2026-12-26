"""np22 · The Epps–Pulley Normality Statistic  (hard · 35 min)

Skills: empirical characteristic functions, quadrature, 3-axis broadcasting    Similar: LeJEPA / LeWorldModel SIGReg
Why it matters: this statistic is the core of SIGReg, the regulariser of LeJEPA and LeWorldModel:
embeddings are pushed towards an isotropic Gaussian by testing random 1-D projections against
N(0, 1). Coding it from scratch, and explaining why it works (characteristic functions,
Cramér–Wold, minibatch bias, quadrature error), is exactly the kind of depth a world-model lab
expects from someone who works on JEPA theory.

Problem
-------
The characteristic function (CF) of a random variable X is psi(t) = E[exp(i t X)]. For samples
x_1..x_N the empirical CF is psi_N(t) = mean_n exp(i t x_n). The target is N(0, 1), whose CF is
phi(t) = exp(-t^2 / 2). The Epps–Pulley statistic is

    EP = N * integral_{-t_max}^{t_max} |psi_N(t) - phi(t)|^2 w(t) dt,     w(t) = exp(-t^2 / 2).

The integrand is even in t, so it is computed on [0, t_max] and doubled (LeWorldModel recipe):

  * ecf(x, t) -> (real, imag)
        x (N,) and t (K,): real = mean_n cos(t x_n), imag = mean_n sin(t x_n), each (K,).
        Also accept x of shape (N, M) (M separate 1-D samples, e.g. M projections) and then
        return arrays of shape (M, K). The mean is always over axis 0 of x.
  * quadrature(t_max=3.0, n_points=17) -> (t, weights), both (n_points,)
        t = linspace(0, t_max, n_points), dt = t_max / (n_points - 1).
        Trapezoid weights on [0, t_max] doubled for the symmetry: 2 * dt at interior knots and
        dt (half of that) at the two endpoints. Then multiply by w(t) = exp(-t^2 / 2).
        So sum_k g(t_k) * weights[k] ~ integral_{-t_max}^{t_max} g(t) w(t) dt for even g.
  * epps_pulley(x, t_max=3.0, n_points=17) -> float
        err(t) = (mean cos(t x) - phi(t))^2 + (mean sin(t x))^2 = |psi_N(t) - phi(t)|^2;
        statistic = N * sum_k err(t_k) * weights[k].
  * sliced_epps_pulley(z, n_directions, rng, t_max=3.0, n_points=17) -> float
        z (N, D). Draw a (D, M) matrix of standard normal directions (M = n_directions) with
        `rng`, normalise each column to unit length, project: z @ A is (N, M). Compute the 1-D
        statistic of every column at once (no Python loop over directions) and return their mean.

Examples
--------
    ecf(np.zeros(3), np.array([0.0, 1.0]))    -> ([1.0, 1.0], [0.0, 0.0])
    t, w = quadrature(3.0, 3)                 -> t = [0, 1.5, 3], w = [1.5, 3 e^{-1.125}, 1.5 e^{-4.5}]
    epps_pulley(rng.standard_normal(1000))    -> about 1 (its mean under N(0, 1) is ~1.05)
    epps_pulley(np.zeros(1000))               -> about 402  (collapsed: huge)
    epps_pulley(3 * rng.standard_normal(1000))-> about 540  (wrong scale: huge)

Shapes
------
    x (N,) -> x[:, None] * t (N, K) -> means over N -> (K,)
    z (N, D) @ A (D, M) -> proj (N, M) -> proj[..., None] * t (N, M, K) -> (M, K) -> (M,) -> mean

Aim for
-------
O(N M K) time, fully vectorised. Be ready to explain every factor: the 2 (symmetry), the halved
endpoints (trapezoid), the extra exp(-t^2/2) (the weight w), and the leading N.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "ecf: xt = x[..., None] * t has shape x.shape + (K,); take np.cos(xt).mean(axis=0) and "
    "np.sin(xt).mean(axis=0). The same line handles x of shape (N,) and (N, M).",
    "quadrature: t = np.linspace(0, t_max, n_points); weights = np.full(n_points, 2 * dt); "
    "weights[[0, -1]] = dt; then weights *= np.exp(-t ** 2 / 2).",
    "epps_pulley: phi = np.exp(-t ** 2 / 2); re, im = ecf(x, t); err = (re - phi) ** 2 + im ** 2; "
    "return N * err @ weights.",
    "sliced: A = rng.standard_normal((D, M)); A /= np.linalg.norm(A, axis=0) (column norms); "
    "proj = z @ A; ecf(proj, t) gives (M, K) arrays; err @ weights gives (M,) statistics; times N, then mean.",
]
# <<< HIDE


def ecf(x: np.ndarray, t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    xt = np.asarray(x, dtype=np.float64)[..., None] * t  # (N, K) or (N, M, K)
    return np.cos(xt).mean(axis=0), np.sin(xt).mean(axis=0)  # real and imaginary parts of mean exp(i t x)
    # <<< SOLUTION


def quadrature(t_max: float = 3.0, n_points: int = 17) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    t = np.linspace(0.0, t_max, n_points)
    dt = t_max / (n_points - 1)
    weights = np.full(n_points, 2.0 * dt)  # trapezoid on [0, t_max] (dt per knot) doubled for [-t_max, 0]
    weights[[0, -1]] = dt  # trapezoid: endpoints get half weight
    return t, weights * np.exp(-0.5 * t**2)  # fold in the weight function w(t) = exp(-t^2/2)
    # <<< SOLUTION


def epps_pulley(x: np.ndarray, t_max: float = 3.0, n_points: int = 17) -> float:
    # >>> SOLUTION
    t, weights = quadrature(t_max, n_points)
    phi = np.exp(-0.5 * t**2)  # CF of N(0, 1): real and even, so the imaginary target is 0
    re, im = ecf(x, t)
    err = (re - phi) ** 2 + im**2  # |psi_N(t) - phi(t)|^2 at every knot
    return float(x.shape[0] * (err @ weights))
    # <<< SOLUTION


def sliced_epps_pulley(
    z: np.ndarray, n_directions: int, rng: np.random.Generator, t_max: float = 3.0, n_points: int = 17
) -> float:
    # >>> SOLUTION
    N, D = z.shape
    A = rng.standard_normal((D, n_directions))
    A /= np.linalg.norm(A, axis=0, keepdims=True)  # unit columns: a^T z ~ N(0, 1) if z ~ N(0, I)
    proj = z @ A  # (N, M)
    t, weights = quadrature(t_max, n_points)
    phi = np.exp(-0.5 * t**2)
    re, im = ecf(proj, t)  # (M, K) each
    stats = N * (((re - phi) ** 2 + im**2) @ weights)  # (M,) one statistic per direction
    return float(stats.mean())
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: O(N K) for one direction; O(N D M) to project plus O(N M K) time and memory for the sliced
#   version. With N = 256, M = 1024, K = 17 that is a 4.5M-entry array: cheap next to an encoder.
# * Characteristic function: psi(t) = E[e^{itX}] always exists (|e^{itX}| = 1), determines the
#   distribution uniquely, and its empirical version is a bounded, unbiased average. Because every
#   term is bounded, the statistic is robust to outliers, unlike matching higher moments.
# * Cramér–Wold: the law of a random vector Z in R^D is determined by the laws of all 1-D projections
#   a^T Z, because psi_Z(s a) = psi_{a^T Z}(s). So "every unit projection is N(0, 1)" <=> Z ~ N(0, I).
#   SIGReg tests only M random directions per step, but resamples them every step, so over
#   training every direction gets tested. Normalising the directions matters: for unit a and
#   Z ~ N(0, I), a^T Z is exactly N(0, 1); unnormalised Gaussian directions have |a|^2 ~ D.
# * The O(1/N) minibatch bias: E|psi_N(t) - phi(t)|^2 = |psi(t) - phi(t)|^2 + (1 - |psi(t)|^2) / N
#   (expand |psi_N|^2 = (1/N^2) sum_{j,k} cos(t (x_j - x_k)); the N diagonal terms contribute 1/N).
#   So EP / N over-estimates the population distance by an O(1/N) amount, and even perfectly Gaussian
#   data has E[EP] = integral (1 - e^{-t^2}) e^{-t^2/2} dt ~ 1.05 (t_max = 3): a noise floor, not
#   zero. The bias term favours large |psi| (concentrated data), but its weight relative to the
#   population term vanishes as N grows. Dropping the diagonal (a U-statistic) removes it.
# * Quadrature bias. Truncation to [-t_max, t_max]: the integrand is >= 0, so cutting the tails can
#   only UNDER-estimate, by at most 4 N * integral_{|t|>t_max} w (about 0.027 N for t_max = 3);
#   in practice ~1-2% for a collapsed batch. The trapezoid rule on 17 knots adds well under 0.1% for
#   the distributions in the tests. Crucially, both errors are small in the direction that matters:
#   near the target psi_N ~ phi, the integrand is ~0 and smooth everywhere, so the approximation is
#   accurate around the optimum and only degrades far from it, where the statistic is huge anyway.
#   Caveat: differences only visible at frequencies |t| > t_max (fine lattice-like structure) are
#   invisible; a CF on a finite interval does not pin down a distribution in general.
# * Not a KL divergence: it is a weighted L2 distance between characteristic functions. It is
#   symmetric, bounded, finite for every pair of distributions (a collapsed embedding has no
#   density, so KL to a Gaussian is infinite/undefined, yet EP is finite with useful gradients).
#   Over the whole line it equals sqrt(2 pi) * MMD^2 with the Gaussian kernel exp(-(x - y)^2 / 2),
#   because the Fourier transform of w is a Gaussian (the BHEP/Henze-Zirkler family of tests).
# Follow-ups
#   - "Why quadrature instead of the O(N^2) closed form?": O(N K) cost, and the ECF is a mean over
#     samples, so in distributed training you all-reduce an (M, K) array and use the global N.
#   - "Why not just whiten (VICReg-style mean/covariance penalties)?": matching two moments allows
#     any non-Gaussian shape with identity covariance (clusters, a uniform cube). The CF test
#     constrains the whole 1-D law of each projection; LeJEPA argues isotropic Gaussian embeddings
#     are the best target for downstream linear probes.
#   - "What does the w(t) = e^{-t^2/2} weight do?": focuses on low frequencies (location, scale,
#     overall shape), damps noisy high-frequency ECF values, and makes the integral finite.
#   - "Why multiply by N?": under H0 the N-scaled statistic has a non-degenerate limit (a weighted
#     sum of chi-squares), which makes it a proper test statistic; as a loss it also means the
#     penalty for a fixed non-Gaussian distribution grows with the batch size.
# Related: np19 (KL vs other divergences), np18 (sampling), np21 (Monte Carlo error bars).
# <<< HIDE
