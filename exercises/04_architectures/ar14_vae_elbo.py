"""ar14 · Variational Autoencoder and the ELBO  (medium · 35 min)

Skills: reparameterization trick, analytic Gaussian KL, Bernoulli likelihood    Similar: Kingma & Welling (2014)
Why it matters: the VAE is the "V" of Ha & Schmidhuber's World Models, and the ELBO is the variational
free energy that links latent-variable models to Active Inference. Expect to derive the KL term on a
whiteboard, explain why the sample must be reparameterized, and get the reductions right in code.

Problem
-------
Data x: (B, x_dim) with entries in [0, 1] (binary pixels). Latent z: (B, z_dim).

1. `gaussian_kl(mu, logvar) -> (B,)`: KL( N(mu, diag(exp(logvar))) || N(0, I) ) for each row,
   summed over the latent dimensions, in closed form (no sampling).

2. `reparameterize(mu, logvar, eps=None) -> z`: z = mu + exp(logvar / 2) * eps, eps ~ N(0, I) of the
   same shape as mu (draw it yourself when eps is None). Gradients must flow to mu and logvar.

3. `VAE(x_dim, h_dim, z_dim)` (nn.Module):
     * encoder: Linear(x_dim, h_dim) -> ReLU, then two heads Linear(h_dim, z_dim) for mu and logvar;
     * decoder: Linear(z_dim, h_dim) -> ReLU -> Linear(h_dim, x_dim), producing Bernoulli LOGITS
       (no sigmoid in the model);
     * `encode(x) -> (mu, logvar)`, `decode(z) -> logits`,
       `forward(x) -> (logits, mu, logvar)` with z = reparameterize(mu, logvar).

4. `negative_elbo(x, logits, mu, logvar) -> scalar`: the training loss, -ELBO,

       -ELBO(x) = sum_pixels BCE(logits, x)  +  KL(q(z|x) || N(0, I))
                  (reconstruction: -log p(x|z))   (regularizer)

   Sum over pixels and over latent dimensions, then MEAN over the batch. Use a numerically stable
   BCE on logits (F.binary_cross_entropy_with_logits).

Examples
--------
    gaussian_kl(torch.zeros(1, 3), torch.zeros(1, 3))                    -> tensor([0.])
    gaussian_kl(torch.tensor([[1.0]]), torch.tensor([[0.0]]))            -> tensor([0.5])
    reparameterize(mu=[[1., 2.]], logvar=[[0., log 4]], eps=[[1., 1.]])  -> [[2., 4.]]
    vae = VAE(16, 32, 2); logits, mu, logvar = vae(x)   # (B, 16), (B, 2), (B, 2)

Shapes
------
    x (B, X) -> h (B, H) -> mu, logvar (B, Z) -> z (B, Z) -> logits (B, X)
    BCE per pixel (B, X) -> sum -> (B,);  KL (B, Z) -> sum -> (B,);  loss = mean over B -> ()

Aim for
-------
Derive the KL out loud: 0.5 * sum( exp(logvar) + mu^2 - 1 - logvar ). Predict logvar (not sigma) so
that the variance is positive without a constraint.
"""

from __future__ import annotations

import torch
import torch.nn as nn
import torch.nn.functional as F


def gaussian_kl(mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


def reparameterize(mu: torch.Tensor, logvar: torch.Tensor, eps: torch.Tensor | None = None) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError


class VAE(nn.Module):
    def __init__(self, x_dim: int, h_dim: int, z_dim: int):
        super().__init__()
        # TODO: encoder Linear(x_dim, h_dim) -> ReLU with two heads Linear(h_dim, z_dim) (mu, logvar);
        #       decoder Linear(z_dim, h_dim) -> ReLU -> Linear(h_dim, x_dim) producing logits.
        raise NotImplementedError

    def encode(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # TODO: your code here
        raise NotImplementedError

    def decode(self, z: torch.Tensor) -> torch.Tensor:
        # TODO: your code here
        raise NotImplementedError

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        # TODO: your code here
        raise NotImplementedError


def negative_elbo(x: torch.Tensor, logits: torch.Tensor, mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
    # TODO: your code here
    raise NotImplementedError
