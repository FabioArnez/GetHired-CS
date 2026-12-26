"""ar14 · Variational Autoencoder and the ELBO  (medium · 35 min)

Skills: reparameterisation trick, analytic Gaussian KL, Bernoulli likelihood    Similar: Kingma & Welling (2014)
Why it matters: the VAE is the "V" of Ha & Schmidhuber's World Models, and the ELBO is the variational
free energy that links latent-variable models to Active Inference. Expect to derive the KL term on a
whiteboard, explain why the sample must be reparameterised, and get the reductions right in code.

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
                  (reconstruction: -log p(x|z))   (regulariser)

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

# >>> HIDE
HINTS = [
    "KL between two Gaussians, per dimension: log(s2/s1) + (s1^2 + (m1 - m2)^2) / (2 s2^2) - 1/2. "
    "With m2 = 0, s2 = 1 and s1^2 = exp(logvar) it becomes 0.5 * (exp(logvar) + mu^2 - 1 - logvar).",
    "Reparameterise: std = torch.exp(0.5 * logvar); eps = torch.randn_like(std); z = mu + std * eps. "
    "The randomness is in eps, which does not depend on the parameters, so autograd sees a plain function.",
    "Loss: F.binary_cross_entropy_with_logits(logits, x, reduction='none').sum(-1) gives (B,); add "
    "gaussian_kl(mu, logvar) (B,) and take .mean(). reduction='mean' would average over pixels too and "
    "silently up-weight the KL by a factor x_dim.",
]
# <<< HIDE


def gaussian_kl(mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    return 0.5 * (logvar.exp() + mu.pow(2) - 1.0 - logvar).sum(dim=-1)  # (B,)
    # <<< SOLUTION


def reparameterize(mu: torch.Tensor, logvar: torch.Tensor, eps: torch.Tensor | None = None) -> torch.Tensor:
    # >>> SOLUTION
    std = torch.exp(0.5 * logvar)
    if eps is None:
        eps = torch.randn_like(std)  # the only source of randomness; no gradient needed through it
    return mu + std * eps
    # <<< SOLUTION


class VAE(nn.Module):
    def __init__(self, x_dim: int, h_dim: int, z_dim: int):
        super().__init__()
        # >>> SOLUTION
        self.encoder = nn.Sequential(nn.Linear(x_dim, h_dim), nn.ReLU())
        self.mu_head = nn.Linear(h_dim, z_dim)
        self.logvar_head = nn.Linear(h_dim, z_dim)
        self.decoder = nn.Sequential(nn.Linear(z_dim, h_dim), nn.ReLU(), nn.Linear(h_dim, x_dim))
        # === STUB
        # # TODO: encoder Linear(x_dim, h_dim) -> ReLU with two heads Linear(h_dim, z_dim) (mu, logvar);
        # #       decoder Linear(z_dim, h_dim) -> ReLU -> Linear(h_dim, x_dim) producing logits.
        # raise NotImplementedError
        # <<< SOLUTION

    def encode(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor]:
        # >>> SOLUTION
        h = self.encoder(x)
        return self.mu_head(h), self.logvar_head(h)
        # <<< SOLUTION

    def decode(self, z: torch.Tensor) -> torch.Tensor:
        # >>> SOLUTION
        return self.decoder(z)  # Bernoulli logits
        # <<< SOLUTION

    def forward(self, x: torch.Tensor) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        # >>> SOLUTION
        mu, logvar = self.encode(x)
        z = reparameterize(mu, logvar)
        return self.decode(z), mu, logvar
        # <<< SOLUTION


def negative_elbo(x: torch.Tensor, logits: torch.Tensor, mu: torch.Tensor, logvar: torch.Tensor) -> torch.Tensor:
    # >>> SOLUTION
    recon = F.binary_cross_entropy_with_logits(logits, x, reduction="none").sum(dim=-1)  # (B,) = -log p(x|z)
    return (recon + gaussian_kl(mu, logvar)).mean()  # sum over pixels / latents, mean over the batch
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * The bound: log p(x) = ELBO(q) + KL(q(z|x) || p(z|x)) >= ELBO(q), with
#   ELBO = E_q[log p(x|z)] - KL(q(z|x) || p(z)). So -ELBO is an upper bound on -log p(x), tight when the
#   encoder q matches the true posterior. The reconstruction term is estimated with ONE sample of z per
#   data point (unbiased); the KL term is exact because both distributions are Gaussian.
# * -ELBO IS the variational free energy: F(q) = E_q[-log p(x, z)] - H[q] = complexity (KL to the prior)
#   - accuracy (expected log-likelihood). This is the same F that Active Inference minimises for
#   perception. A useful identity when relating it to SIGReg-style regularisers ("ELBO surgery",
#   Hoffman & Johnson 2016): averaged over the data, E_x KL(q(z|x) || p(z)) = I_q(x; z) + KL(q(z) || p(z)).
#   A regulariser that pushes the AGGREGATE embedding distribution q(z) towards an isotropic Gaussian
#   only targets the second term, not the per-sample posteriors.
# * Why reparameterise: the loss depends on z ~ q_phi(z|x). Writing z = mu + sigma * eps moves the
#   randomness into eps, so d loss / d phi is an ordinary backprop through a deterministic function
#   (the pathwise gradient). The alternative, the score-function / REINFORCE estimator
#   E[loss * grad log q], is unbiased but has much higher variance; it is what you use for discrete z.
# * Pitfalls: reduction='mean' in the BCE (averages over pixels -> the KL is up-weighted by x_dim ->
#   posterior collapse / blurry samples); sigmoid + BCE instead of BCE-with-logits (log(0) = -inf);
#   predicting sigma directly (needs softplus, can hit 0); using exp(logvar) as the std (it is the
#   variance); summing over the batch in one term and averaging in the other.
# * World Models (Ha & Schmidhuber, 2018): V is a convolutional VAE compressing each 64 x 64 frame to
#   z (32-d); M is an MDN-RNN (an LSTM, see ar17) predicting p(z_{t+1} | z_t, a_t, h_t) as a mixture of
#   Gaussians; C is a tiny linear controller on [z_t, h_t], trained with CMA-ES, even inside M's "dream".
#   JEPA-style world models drop the decoder: they predict in latent space and need a different
#   anti-collapse mechanism (EMA teacher, VICReg / SIGReg regularisers) instead of the reconstruction term.
# * Follow-ups an interviewer may ask:
#   - Gaussian likelihood instead of Bernoulli? -log p(x|z) = ||x - x_hat||^2 / (2 sigma^2) + const; the
#     fixed sigma sets the reconstruction-vs-KL trade-off, like beta in a beta-VAE.
#   - Posterior collapse? A strong decoder can ignore z and the KL drives q to the prior. Remedies: KL
#     annealing (warm-up), free bits (a minimum KL per dimension), a weaker decoder.
#   - How do you sample new data? z ~ N(0, I) -> decode -> sigmoid (the mean) or Bernoulli samples.
#   - Tighter bounds? IWAE: log (1/K) sum_k p(x, z_k) / q(z_k|x) with K samples; K = 1 gives the ELBO.
# * Related: np19 (Gaussians and KL), ar17 (LSTM, the M model), ar15 (diffusion: a hierarchical VAE
#   with a fixed encoder), wm03 (SIGReg).
# <<< HIDE
