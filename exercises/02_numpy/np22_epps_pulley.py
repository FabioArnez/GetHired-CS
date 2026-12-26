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


def ecf(x: np.ndarray, t: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def quadrature(t_max: float = 3.0, n_points: int = 17) -> tuple[np.ndarray, np.ndarray]:
    # TODO: your code here
    raise NotImplementedError


def epps_pulley(x: np.ndarray, t_max: float = 3.0, n_points: int = 17) -> float:
    # TODO: your code here
    raise NotImplementedError


def sliced_epps_pulley(
    z: np.ndarray, n_directions: int, rng: np.random.Generator, t_max: float = 3.0, n_points: int = 17
) -> float:
    # TODO: your code here
    raise NotImplementedError
