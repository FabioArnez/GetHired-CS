# Probability and Statistics

Rapid-fire material for fundamentals rounds: conditioning, moments, distributions, limit theorems, estimation, information theory, testing, Monte Carlo and the classic puzzles.
For puzzles, state the setup (states, indicators, symmetry) before computing; interviewers grade the method as much as the number.

## Bayes and conditioning

### Q1. A disease has 1% prevalence; a test has 99% sensitivity and 95% specificity. What is P(disease | positive)? `[core]`

<details><summary>Answer</summary>

About 17% (exactly $1/6$), because false positives from the 99% healthy population swamp the true positives.

$$P(D\mid +) = \frac{P(+\mid D)P(D)}{P(+\mid D)P(D) + P(+\mid \neg D)P(\neg D)} = \frac{0.99\cdot 0.01}{0.99\cdot 0.01 + 0.05\cdot 0.99} = \frac{0.0099}{0.0594} = \frac16.$$

Natural-frequency check: of 10,000 people, 100 are ill and 99 test positive; of 9,900 healthy, 495 test positive; $99/594 = 1/6$.

**Follow-up:** A second independent positive test? Use the posterior as the new prior: odds go from $1/5$ to $1/5 \times 19.8 \approx 4$, so about 80%.

</details>

### Q2. State Bayes' rule in odds form and explain why it is useful. `[core]`

<details><summary>Answer</summary>

Posterior odds = prior odds $\times$ likelihood ratio: $\frac{P(H\mid E)}{P(\neg H\mid E)} = \frac{P(H)}{P(\neg H)}\cdot\frac{P(E\mid H)}{P(E\mid \neg H)}$.
It makes sequential updating with independent evidence a product of likelihood ratios (a sum in log-odds), which is how naive Bayes and logistic regression combine features.
In Q1: prior odds $1/99$, $LR_+ = 0.99/0.05 = 19.8$, posterior odds $0.2$, probability $0.2/1.2 = 1/6$.

</details>

### Q3. Monty Hall: should you switch? `[core]`

<details><summary>Answer</summary>

Yes: switching wins with probability $2/3$.
Your first pick is right with probability $1/3$; the host, who knows where the car is and always opens a goat door you did not pick, never changes that. In the $2/3$ of cases where your pick is wrong, the only remaining closed door must hide the car.
The key is the host's protocol: if the host opened a random door that happened to show a goat, switching would win with probability $1/2$.

</details>

### Q4. A family has two children and at least one is a boy. What is the probability both are boys? What if the elder is a boy? `[core]`

<details><summary>Answer</summary>

$1/3$ and $1/2$ respectively.
Equally likely outcomes: BB, BG, GB, GG. "At least one boy" removes GG, leaving BB as one of three. "The elder is a boy" leaves BB and BG, so $1/2$.
The general lesson: conditioning depends on how the information was obtained; always write the sample space and the event you condition on.

</details>

### Q5. What is Simpson's paradox? Give an ML-flavoured example. `[core]`

<details><summary>Answer</summary>

A trend that holds within every subgroup can reverse when the groups are pooled, because group membership is correlated with both the treatment and the outcome.
Example: model A beats model B on both daytime and night-time images, yet has lower overall accuracy because A was evaluated mostly on (harder) night images and B mostly on daytime ones.
Fix: compare within strata or reweight to a common mix; think causally about which variable is a confounder.

</details>

## Expectation and variance

### Q6. What are the variance identities for sums, scaled variables and sample means? `[core]`

<details><summary>Answer</summary>

$\operatorname{Var}(aX + b) = a^2\operatorname{Var}(X)$ and $\operatorname{Var}(X+Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X,Y)$.
- $n$ i.i.d. variables with variance $\sigma^2$: the sum has variance $n\sigma^2$, the mean $\sigma^2/n$ (standard error $\sigma/\sqrt n$).
- Equicorrelated with correlation $\rho$: $\operatorname{Var}(\bar X) = \frac{\sigma^2}{n}\big(1 + (n-1)\rho\big) \to \rho\sigma^2$, so correlated samples (video frames, repeated scenes, ensemble members) average away much less noise than their count suggests.
- Expectation is linear with no independence needed; variance of a sum needs covariances.

</details>

### Q7. State the laws of total expectation and total variance, and interpret the latter. `[core]`

<details><summary>Answer</summary>

$\mathbb E[Y] = \mathbb E\big[\mathbb E[Y\mid X]\big]$ and $\operatorname{Var}(Y) = \mathbb E\big[\operatorname{Var}(Y\mid X)\big] + \operatorname{Var}\big(\mathbb E[Y\mid X]\big)$.
Interpretation: total variance = average within-group variance + variance between group means.
In deep ensembles for regression, condition on the ensemble member $m$: predictive variance $= \frac1M\sum_m \sigma_m^2(x)$ (aleatoric) $+ \operatorname{Var}_m[\mu_m(x)]$ (epistemic, disagreement).

*Practise: un06*

</details>

### Q8. How can you compute the expectation of a non-negative random variable from its tail? `[deep]`

<details><summary>Answer</summary>

$\mathbb E[X] = \sum_{k\ge 1} P(X \ge k)$ for non-negative integer $X$, and $\mathbb E[X] = \int_0^\infty P(X > t) dt$ for non-negative continuous $X$.
Proof (discrete): write $X = \sum_{k\ge1}\mathbb 1[X\ge k]$ and take expectations.
Example: geometric number of trials with success probability $p$ has $P(X \ge k) = (1-p)^{k-1}$, so $\mathbb E[X] = \sum_{k\ge1}(1-p)^{k-1} = 1/p$.

</details>

## Distributions

### Q9. List the means and variances of the common distributions. `[core]`

<details><summary>Answer</summary>

- Bernoulli$(p)$: $p$, $p(1-p)$. Binomial$(n,p)$: $np$, $np(1-p)$.
- Geometric (trials to first success): $1/p$, $(1-p)/p^2$.
- Poisson$(\lambda)$: $\lambda$, $\lambda$.
- Uniform$(a,b)$: $(a+b)/2$, $(b-a)^2/12$.
- Exponential (rate $\lambda$): $1/\lambda$, $1/\lambda^2$.
- Gaussian $\mathcal N(\mu,\sigma^2)$: $\mu$, $\sigma^2$. Laplace (scale $b$): $\mu$, $2b^2$.
- Beta$(\alpha,\beta)$: $\frac{\alpha}{\alpha+\beta}$, $\frac{\alpha\beta}{(\alpha+\beta)^2(\alpha+\beta+1)}$.
- Gamma (shape $k$, rate $\beta$): $k/\beta$, $k/\beta^2$. $\chi^2_k$: $k$, $2k$.
- Categorical/multinomial: counts have mean $np_k$, variance $np_k(1-p_k)$, covariance $-np_jp_k$.

</details>

### Q10. Which distributions are memoryless, and what does that mean? `[core]`

<details><summary>Answer</summary>

$P(X > s + t\mid X > s) = P(X > t)$: the remaining waiting time does not depend on how long you have waited.
The exponential is the only continuous memoryless distribution and the geometric the only discrete one.
Consequence: in a Poisson process, the time to the next event is exponential regardless of when you start watching, which is why "waiting time paradox" puzzles have the answers they do.

</details>

### Q11. What is the distribution of the minimum of independent exponentials, and of sums of independent Gaussians or Poissons? `[core]`

<details><summary>Answer</summary>

- $\min_i X_i$ with $X_i \sim \text{Exp}(\lambda_i)$ is $\text{Exp}(\sum_i\lambda_i)$, and $P(\arg\min = i) = \lambda_i/\sum_j\lambda_j$. Proof: $P(\min > t) = \prod_i e^{-\lambda_i t}$.
- Independent Gaussians: $\sum_i X_i \sim \mathcal N(\sum\mu_i, \sum\sigma_i^2)$.
- Independent Poissons: $\sum_i X_i \sim \text{Poisson}(\sum\lambda_i)$.
- A quick way to prove closure results: the characteristic function (or MGF) of a sum of independent variables is the product of the individual ones.

</details>

### Q12. Covariance, correlation and independence: how do they relate? `[core]`

<details><summary>Answer</summary>

Independence implies zero covariance, but zero covariance does not imply independence.
Counter-example: $X\sim\mathcal N(0,1)$, $Y = X^2$. Then $\operatorname{Cov}(X,Y) = \mathbb E[X^3] = 0$, yet $Y$ is a function of $X$.
Correlation $\rho = \operatorname{Cov}(X,Y)/(\sigma_X\sigma_Y) \in [-1,1]$ measures only linear dependence. Jointly Gaussian and uncorrelated implies independent; marginally Gaussian and uncorrelated does not (e.g. $Y = SX$ with an independent random sign $S$).
This is why decorrelation (VICReg's covariance term, Barlow Twins) is weaker than independence.

</details>

### Q13. Give the conditional distribution of a partitioned multivariate Gaussian. `[core]`

<details><summary>Answer</summary>

Partition $x = (x_1, x_2)$ jointly Gaussian with means $\mu_1,\mu_2$ and covariance blocks $\Sigma_{11},\Sigma_{12},\Sigma_{21},\Sigma_{22}$. Then

$$x_1\mid x_2 \sim \mathcal N\big(\mu_1 + \Sigma_{12}\Sigma_{22}^{-1}(x_2-\mu_2),\ \Sigma_{11} - \Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}\big).$$

The conditional covariance is the Schur complement: it does not depend on the observed value, and it can only shrink.
Bivariate case: $\mathbb E[Y\mid X=x] = \mu_Y + \rho\frac{\sigma_Y}{\sigma_X}(x-\mu_X)$ and $\operatorname{Var}(Y\mid X) = \sigma_Y^2(1-\rho^2)$.
This is the engine of Gaussian processes and the Kalman filter update.

</details>

### Q14. How do you sample from $\mathcal N(\mu, \Sigma)$, and what happens to a Gaussian under a linear map? `[core]`

<details><summary>Answer</summary>

Sample $z\sim\mathcal N(0,I)$ and set $x = \mu + Lz$ with $LL^\top = \Sigma$ (Cholesky).
In general, if $x\sim\mathcal N(\mu,\Sigma)$ then $Ax + b \sim \mathcal N(A\mu + b, A\Sigma A^\top)$; check: $\operatorname{Cov}(Lz) = LL^\top$.
Any square root works (e.g. $Q\Lambda^{1/2}$ from the eigendecomposition); Cholesky is cheapest and stable for positive-definite $\Sigma$. Add a small jitter to the diagonal if $\Sigma$ is near-singular. Whitening is the inverse map $L^{-1}(x-\mu)$.

*Practise: np18, np19*

</details>

### Q15. What is the KL divergence between two Gaussians? `[core]`

<details><summary>Answer</summary>

Univariate: $\mathrm{KL}\big(\mathcal N(\mu_1,\sigma_1^2)\Vert\mathcal N(\mu_2,\sigma_2^2)\big) = \log\frac{\sigma_2}{\sigma_1} + \frac{\sigma_1^2 + (\mu_1-\mu_2)^2}{2\sigma_2^2} - \frac12$.
Multivariate ($d$ dimensions):

$$\mathrm{KL}(\mathcal N_1\Vert\mathcal N_2) = \frac12\Big[\operatorname{tr}(\Sigma_2^{-1}\Sigma_1) + (\mu_2-\mu_1)^\top\Sigma_2^{-1}(\mu_2-\mu_1) - d + \log\frac{\det\Sigma_2}{\det\Sigma_1}\Big].$$

VAE special case: $\mathrm{KL}\big(\mathcal N(\mu,\operatorname{diag}\sigma^2)\Vert\mathcal N(0,I)\big) = \frac12\sum_j(\mu_j^2 + \sigma_j^2 - 1 - \log\sigma_j^2)$.

*Practise: np19, ar14*

</details>

### Q16. What is a probability density function, and how does it differ from a probability? `[core]`

<details><summary>Answer</summary>

*Reported: Google DeepMind research-scientist-intern quiz, "what is a pdf?" (candidate report on Glassdoor).*

A density $p$ is a non-negative function whose integral over a set is the probability of that set, $P(X\in A) = \int_Ap(x)\,dx$ with $\int p = 1$: probability per unit volume, not a probability.
- A density can exceed 1 (Uniform(0, 0.5) has density 2; $\mathcal N(0,\sigma^2)$ peaks at $1/(\sigma\sqrt{2\pi})$), and every single point of a continuous variable has probability zero.
- The CDF is $F(x) = P(X\le x)$ and the pdf is its derivative where it exists; a pmf gives actual probabilities for discrete variables; mixed variables (a ReLU output, zero-inflated data) have neither alone.
- Densities carry units (inverse units of $x$) and change under reparameterisation by the Jacobian factor, so density values and the mode are not invariant; probabilities of events are.
- Consequences in ML: continuous log-likelihoods can be positive and even unbounded (a GMM component collapsing onto one point), and comparing density values across parameterisations or dimensions, for example as OoD scores, needs care.

</details>

## Limit theorems and concentration

### Q17. State the law of large numbers and the central limit theorem, and what each buys you. `[core]`

<details><summary>Answer</summary>

LLN: the sample mean of i.i.d. variables with finite mean converges to $\mu$ (in probability for the weak law, almost surely for the strong law).
CLT: if the variance $\sigma^2$ is finite, $\sqrt n(\bar X_n - \mu) \to \mathcal N(0, \sigma^2)$ in distribution.
LLN justifies Monte Carlo and empirical risk; CLT gives error bars: $\bar X \pm 1.96 \sigma/\sqrt n$. Halving the error bar needs four times the samples.

</details>

### Q18. When does the CLT fail or converge slowly? `[deep]`

<details><summary>Answer</summary>

It fails without finite variance and is slow with heavy tails or strong skew.
- Cauchy: the sample mean of i.i.d. Cauchy variables is again standard Cauchy, whatever $n$.
- Berry–Esseen: the CDF error is at most $C\rho/(\sigma^3\sqrt n)$ with $\rho = \mathbb E\lvert X-\mu\rvert^3$, so skewed or heavy-tailed variables need many samples.
- Dependence (time series) changes the variance: use the long-run variance or block methods.
- ML relevance: importance weights and per-example losses can be heavy-tailed, making naive error bars over-optimistic.

</details>

### Q19. State Markov's and Chebyshev's inequalities. `[core]`

<details><summary>Answer</summary>

Markov: for $X \ge 0$ and $a > 0$, $P(X \ge a) \le \mathbb E[X]/a$.
Chebyshev (Markov applied to $(X-\mu)^2$): $P(\lvert X-\mu\rvert \ge k\sigma) \le 1/k^2$.
They need minimal assumptions and are loose; exponential bounds (Chernoff, Hoeffding) are much tighter for sums of bounded or sub-Gaussian variables.

</details>

### Q20. How many samples do you need to estimate a probability to within ±0.01 with 95% confidence? `[core]`

<details><summary>Answer</summary>

Hoeffding gives about 18,500 samples distribution-free; the CLT gives at most about 9,600.
Hoeffding for i.i.d. variables in $[0,1]$: $P(\lvert\bar X - \mu\rvert \ge \epsilon) \le 2e^{-2n\epsilon^2}$, so $n \ge \frac{\ln(2/\delta)}{2\epsilon^2} = \frac{\ln 40}{2\times 10^{-4}} \approx 18{,}445$.
CLT: $n = z^2 p(1-p)/\epsilon^2 \le 1.96^2\times 0.25/10^{-4} \approx 9{,}604$ (worst case $p = 1/2$).
Hoeffding is valid for any $n$; the CLT answer is asymptotic but tighter.

</details>

### Q21. What is the union bound and where does it appear in ML? `[deep]`

<details><summary>Answer</summary>

$P(\bigcup_i A_i) \le \sum_i P(A_i)$, with no independence required.
- Uniform convergence over a finite hypothesis class: $P(\exists h:\lvert R(h)-\hat R(h)\rvert > \epsilon) \le 2\lvert\mathcal H\rvert e^{-2n\epsilon^2}$, giving a $\sqrt{\log\lvert\mathcal H\rvert/n}$ gap.
- Multiple testing: Bonferroni is the union bound.
- Joint coverage over a horizon: calibrating each of $H$ steps at level $\alpha/H$ gives joint miscoverage at most $\alpha$ (conformal rollouts).

*Practise: un09*

</details>

## Estimation

### Q22. Derive the MLE of a Gaussian's mean and variance, and explain Bessel's correction. `[core]`

<details><summary>Answer</summary>

$\hat\mu = \bar x$ and $\hat\sigma^2_{\text{MLE}} = \frac1n\sum_i(x_i-\bar x)^2$, which is biased: $\mathbb E[\hat\sigma^2_{\text{MLE}}] = \frac{n-1}{n}\sigma^2$.
Why: $\sum_i(x_i-\bar x)^2 = \sum_i(x_i-\mu)^2 - n(\bar x-\mu)^2$, whose expectation is $n\sigma^2 - \sigma^2$. Using the fitted mean instead of the true one uses up one degree of freedom.
The unbiased estimator divides by $n-1$. Note that $s = \sqrt{s^2}$ is still biased for $\sigma$ (Jensen), and the MLE has lower MSE than the unbiased version.

</details>

### Q23. What is the MLE for a Bernoulli parameter, and how does a Beta prior fix the zero-count problem? `[core]`

<details><summary>Answer</summary>

$\hat p = k/n$; with $k = 0$ it predicts probability exactly zero, which is overconfident.
With a $\text{Beta}(\alpha,\beta)$ prior, the posterior is $\text{Beta}(\alpha+k, \beta+n-k)$ (conjugacy).
- Posterior mean $\frac{k+\alpha}{n+\alpha+\beta}$; MAP $\frac{k+\alpha-1}{n+\alpha+\beta-2}$.
- $\alpha=\beta=1$ (uniform) gives Laplace's rule of succession $\frac{k+1}{n+2}$.
- The prior acts as $\alpha+\beta$ pseudo-observations, and its influence vanishes as $n$ grows.

</details>

### Q24. What are the asymptotic properties of the MLE, and what is Fisher information? `[deep]`

<details><summary>Answer</summary>

Under regularity conditions the MLE is consistent, asymptotically normal and efficient: $\sqrt n(\hat\theta - \theta) \to \mathcal N(0, I(\theta)^{-1})$.
Fisher information: $I(\theta) = \mathbb E\big[(\partial_\theta \log p(x;\theta))^2\big] = -\mathbb E\big[\partial_\theta^2\log p(x;\theta)\big]$ (per observation). It is the curvature of the expected log-likelihood.
The MLE is also invariant: the MLE of $g(\theta)$ is $g(\hat\theta)$. It can be biased in finite samples and fails when the model is misspecified or the parameter count grows with $n$.
Fisher information reappears as the metric for natural gradient and as the curvature in Laplace approximations and EWC.

</details>

### Q25. State the Cramér–Rao bound and check it for the Bernoulli. `[deep]`

<details><summary>Answer</summary>

Any unbiased estimator from $n$ i.i.d. samples satisfies $\operatorname{Var}(\hat\theta) \ge \frac{1}{nI(\theta)}$.
Bernoulli: $\log p = x\log p + (1-x)\log(1-p)$, so $I(p) = \frac{1}{p(1-p)}$ and the bound is $\frac{p(1-p)}{n}$, which $\hat p = \bar x$ attains exactly.
Biased estimators can have lower MSE than the bound (shrinkage).

</details>

### Q26. Decompose the MSE of an estimator, and explain why shrinkage can beat the MLE. `[deep]`

<details><summary>Answer</summary>

$\operatorname{MSE}(\hat\theta) = \operatorname{bias}^2 + \operatorname{Var}(\hat\theta)$, so accepting a little bias can remove a lot of variance.
James–Stein: for $x\sim\mathcal N(\theta, I_d)$ with $d \ge 3$, the estimator $\big(1 - \frac{d-2}{\Vert x\Vert^2}\big)x$ has lower total MSE than the MLE $x$ for every $\theta$, so the MLE is inadmissible in that setting.
The same principle underlies ridge regression, weight decay and empirical-Bayes pooling across groups.

</details>

### Q27. Given $n$ samples from Uniform(0, θ), what are the MLE and an unbiased estimator of θ? `[core]`

<details><summary>Answer</summary>

The MLE is $M = \max_i x_i$; an unbiased estimator is $\frac{n+1}{n}M$.
The likelihood $\theta^{-n}\mathbb 1[\theta \ge M]$ is decreasing in $\theta$, so it is maximised at $M$. $P(M \le m) = (m/\theta)^n$ gives $\mathbb E[M] = \frac{n}{n+1}\theta$, so the MLE is biased low.
This is the continuous version of the German tank problem; it is also a case where the MLE is not asymptotically normal (the support depends on $\theta$) and the bootstrap fails.

</details>

### Q28. Compare MLE, MAP and full Bayesian inference. When does each fail? `[core]`

<details><summary>Answer</summary>

*Generic canon.*

MLE maximises $p(D\mid\theta)$; MAP maximises $p(D\mid\theta)p(\theta)$; full Bayesian inference keeps the posterior and predicts with $p(y\mid x,D) = \int p(y\mid x,\theta)\,p(\theta\mid D)\,d\theta$. The first two are point estimates; only the third represents parameter (epistemic) uncertainty.
- MLE fails when data are scarce relative to model size: overfitting and overconfidence (zero-count probabilities; weights diverging on separable logistic regression; a GMM component collapsing onto one point has unbounded likelihood). It is well behaved asymptotically for a correctly specified model.
- MAP adds the log-prior as a regulariser, which fixes those degenerate cases, but its answer depends on the parameterisation (the mode of a density is not invariant), the mode can be unrepresentative of where posterior mass lies in high dimension, and it still gives no uncertainty, so predictions stay overconfident away from the data.
- Full Bayes fails computationally (intractable integrals, hence VI, MCMC, Laplace or ensembles as approximations) and statistically under a misspecified prior or likelihood: the posterior can concentrate confidently on the wrong answer, and more data then increases confidence without increasing correctness (the cold-posterior effect in BNNs is one symptom).
- With a well-specified model and $n\to\infty$ the three agree: the posterior becomes Gaussian around the MLE with covariance $I(\theta)^{-1}/n$ (Bernstein–von Mises).

Link to uncertainty work: point estimates are one reason softmax networks are overconfident off-distribution, and why ensembles and Laplace approximations help.

</details>

## Information theory

### Q29. Define entropy, cross-entropy and KL divergence, and list KL's key properties. `[core]`

<details><summary>Answer</summary>

$H(p) = -\sum_x p(x)\log p(x)$, $H(p,q) = -\sum_x p(x)\log q(x)$, $\mathrm{KL}(p\Vert q) = \sum_x p(x)\log\frac{p(x)}{q(x)} = H(p,q) - H(p)$.
- $\mathrm{KL} \ge 0$ with equality iff $p = q$ (Gibbs' inequality, via Jensen on $-\log$).
- Not symmetric and no triangle inequality, so not a metric.
- Infinite if $q(x) = 0$ where $p(x) > 0$; undefined for distributions without densities on the same support (e.g. a point mass against a Gaussian).
- Invariant under invertible reparameterisation of $x$, unlike differential entropy.

</details>

### Q30. Forward versus reverse KL: which is mode-covering and which is mode-seeking? `[core]`

<details><summary>Answer</summary>

Minimising forward $\mathrm{KL}(p\Vert q)$ over $q$ is mass-covering; minimising reverse $\mathrm{KL}(q\Vert p)$ is mode-seeking.
- Forward: $\mathbb E_p[\log p/q]$ blows up where $p > 0$ and $q \approx 0$, so $q$ spreads to cover all of $p$'s mass (MLE behaves like this).
- Reverse: $\mathbb E_q[\log q/p]$ blows up where $q > 0$ and $p \approx 0$, so $q$ hides inside one mode (variational inference, which is why VI tends to underestimate posterior variance).
Fitting a single Gaussian to a bimodal $p$: forward gives a wide Gaussian between the modes, reverse picks one mode.

</details>

### Q31. Define mutual information and give two ML uses. `[core]`

<details><summary>Answer</summary>

$I(X;Y) = \mathrm{KL}\big(p(x,y)\Vert p(x)p(y)\big) = H(X) - H(X\mid Y)$: the reduction in uncertainty about $X$ from observing $Y$; zero iff independent.
- Contrastive learning: InfoNCE with $N$ candidates gives $I(X;Y) \ge \log N - \mathcal L_{\text{InfoNCE}}$, so the bound cannot exceed $\log N$.
- Epistemic uncertainty: BALD is $I(y;\theta\mid x, D) = H\big[\mathbb E_\theta p(y\mid x,\theta)\big] - \mathbb E_\theta H\big[p(y\mid x,\theta)\big]$.
- Also: information bottleneck, feature selection, the epistemic term in expected free energy.

*Practise: wm01, un04*

</details>

### Q32. State Jensen's inequality and three places it appears in ML. `[core]`

<details><summary>Answer</summary>

For convex $f$, $f(\mathbb E[X]) \le \mathbb E[f(X)]$ (reversed for concave).
- ELBO: $\log p(x) = \log\mathbb E_q[p(x,z)/q(z)] \ge \mathbb E_q[\log p(x,z) - \log q(z)]$.
- $\mathrm{KL} \ge 0$.
- Overestimation bias in Q-learning: $\mathbb E[\max_a \hat Q] \ge \max_a\mathbb E[\hat Q]$.
- Also: the entropy of a mixture exceeds the mean entropy of its components, which is why the BALD mutual information is non-negative.

</details>

### Q33. What is the differential entropy of a Gaussian, and why is the Gaussian the maximum-entropy distribution? `[deep]`

<details><summary>Answer</summary>

$h(\mathcal N(\mu,\Sigma)) = \frac12\log\big((2\pi e)^d\det\Sigma\big)$; among all densities with a given covariance, the Gaussian has the largest differential entropy.
Proof sketch: for any $p$ with covariance $\Sigma$ and Gaussian $g$ with the same covariance, $0 \le \mathrm{KL}(p\Vert g) = -h(p) - \mathbb E_p[\log g] = -h(p) + h(g)$, because $\log g$ is quadratic and so its expectation depends only on the first two moments.
Relevance: pushing embeddings towards an isotropic Gaussian (VICReg-style variance/covariance terms, SIGReg) maximises entropy at fixed scale, a way to prevent collapse.

</details>

### Q34. How would you compute KL(p‖q) between two continuous distributions when there is no closed form? `[core]`

<details><summary>Answer</summary>

*Reported: OpenAI interview question, "implement KL divergence for continuous distributions" (candidate report on interviewing.io).*

$\mathrm{KL}(p\Vert q) = \int p(x)\log\frac{p(x)}{q(x)}dx$: the expected extra nats needed to encode samples from $p$ with a code built for $q$; non-negative, asymmetric, infinite if $q = 0$ where $p>0$.
- Low dimension, both densities known: quadrature on a grid that covers $p$'s mass, computed from log-densities ($\log p-\log q$) to avoid underflow in the tails, weighted by $p$, trapezoid rule, with $0\log0 = 0$; refine the grid until the value stops changing.
- Any dimension, sampling from $p$ and evaluating both log-densities: Monte Carlo $\frac1N\sum_i\big(\log p(x_i)-\log q(x_i)\big)$ with $x_i\sim p$. Unbiased with $O(1/\sqrt N)$ error, but high variance when $q$ has lighter tails than $p$. With $r = q/p$, the per-sample estimator $(r-1)-\log r$ has the same mean and is always non-negative, which lowers the variance.
- Samples only, no densities: $k$-nearest-neighbour estimators or variational lower bounds with a trained critic (Donsker–Varadhan); both are biased in high dimension.
- Unit-test the code against the closed-form KL between two Gaussians.
Pitfalls: support mismatch (an infinite answer is correct, not a bug), heavy tails that fall outside the grid, and comparing KL values across dimensions.

*Practise: np19, np21*

</details>

## Characteristic functions and normality tests

### Q35. What is a characteristic function and why is it useful? `[core]`

<details><summary>Answer</summary>

$\varphi_X(t) = \mathbb E[e^{itX}]$: it always exists (bounded by 1), uniquely determines the distribution, and turns sums of independent variables into products.
- Gaussian: $\varphi(t) = \exp(i\mu t - \sigma^2 t^2/2)$.
- Lévy's continuity theorem: pointwise convergence of characteristic functions (with a limit continuous at 0) is equivalent to convergence in distribution, the standard route to proving the CLT.
- Empirical version $\hat\varphi_n(t) = \frac1n\sum_j e^{itx_j}$: a mean of bounded terms, so it is smooth in the samples and cheap to aggregate across devices (sum the cosines and sines).

</details>

### Q36. State the Cramér–Wold theorem and explain how it justifies sliced distribution tests. `[deep]`

<details><summary>Answer</summary>

The distribution of a random vector $X\in\mathbb R^d$ is uniquely determined by the distributions of all its one-dimensional projections $u^\top X$, $u \in S^{d-1}$.
Proof idea: $\varphi_X(tu) = \varphi_{u^\top X}(t)$, so knowing every projection's characteristic function gives $\varphi_X$ everywhere.
Consequence: to test $X \sim \mathcal N(0, I)$ you can test $u^\top X \sim \mathcal N(0,1)$ over directions; this is the basis of sliced Wasserstein distances and of SIGReg.
Caveat: the theorem needs all directions; with $M$ random directions per step the test only sees those, so an alternative that differs along few directions can be missed at any one step. Resampling directions every step spreads coverage over training.

*Practise: wm03*

</details>

### Q37. What is the Epps–Pulley statistic, and what is it equivalent to? `[deep]`

<details><summary>Answer</summary>

A univariate goodness-of-fit statistic: the weighted $L^2$ distance between the empirical characteristic function and the target's,

$$T_n = n\int_{-\infty}^{\infty}\big\lvert\hat\varphi_n(t) - \varphi_0(t)\big\rvert^2 w(t) dt, \qquad \varphi_0(t) = e^{-t^2/2}\ \text{for}\ \mathcal N(0,1),$$

with a Gaussian weight $w$ that emphasises low frequencies.
- It equals $n$ times a squared MMD between the empirical distribution and the target, with the translation-invariant kernel $k(x,y) = \int e^{it(x-y)}w(t) dt$ (the Fourier transform of $w$); a Gaussian weight gives a Gaussian kernel. Expand $\lvert\hat\varphi-\varphi_0\rvert^2$ and swap the integral and the expectations to see it.
- It is bounded, differentiable in the samples with bounded gradients (each $\cos(tx)$, $\sin(tx)$ has derivative at most $\lvert t\rvert$ in magnitude, damped by $w$), and needs no density estimation or sorting.
- Computation: a closed form that is $O(n^2)$, or quadrature over a grid of $t$ values, which is $O(n\cdot K)$ for $K$ nodes.

*Practise: np22, wm03*

</details>

## Testing and resampling

### Q38. What exactly is a p-value, and what are the common misreadings? `[core]`

<details><summary>Answer</summary>

The probability, computed assuming the null hypothesis is true, of a test statistic at least as extreme as the one observed.
Misreadings: it is not $P(H_0\mid\text{data})$; it is not the probability the result is due to chance; $p > 0.05$ is not evidence that $H_0$ is true; a tiny $p$ with a huge $n$ can accompany a negligible effect.
Report effect sizes with confidence intervals, and fix the analysis before looking (no p-hacking).

</details>

### Q39. Define type I and II errors and power, and explain Bonferroni versus Benjamini–Hochberg. `[core]`

<details><summary>Answer</summary>

Type I: rejecting a true null (rate $\alpha$). Type II: failing to reject a false null (rate $\beta$). Power $= 1-\beta$, which grows with effect size, sample size and $\alpha$.
Testing $m$ hypotheses:
- Bonferroni: test each at $\alpha/m$; controls the family-wise error rate (probability of any false rejection); conservative.
- Benjamini–Hochberg: sort p-values, find the largest $k$ with $p_{(k)} \le k\alpha/m$ and reject those $k$; controls the false discovery rate (expected fraction of false rejections) under independence or positive dependence; more powerful.

</details>

### Q40. How do you test whether model A is really better than model B on the same test set? `[core]`

<details><summary>Answer</summary>

Use a paired test on per-example outcomes, because both models see the same examples and their errors are correlated.
- McNemar's test: with $b$ = examples only A gets right and $c$ = only B gets right, $\chi^2 = (b-c)^2/(b+c)$ on one degree of freedom (or an exact binomial test on $b$ out of $b+c$).
- Paired bootstrap: resample test examples, recompute the metric difference, read off a confidence interval; works for any metric (AUROC, ECE, mAP).
- Also vary training seeds: seed variance is often larger than test-sampling variance.
Scale check: accuracy near 90% on 1,000 examples has a standard error of about $\sqrt{0.09/1000} \approx 1$ point, so a 1-point unpaired difference is noise.

</details>

### Q41. What does a 95% confidence interval mean? `[core]`

<details><summary>Answer</summary>

The procedure produces intervals that contain the true parameter in 95% of repeated experiments; any single realised interval either contains it or not.
It is not "95% probability the parameter lies in this interval"; that is a Bayesian credible interval, which requires a prior.
For a proportion near 0 or 1 with small $n$, use Wilson or Clopper–Pearson intervals rather than the normal approximation.

</details>

### Q42. How does the bootstrap work, and when does it fail? `[core]`

<details><summary>Answer</summary>

Resample the data with replacement $B$ times, recompute the statistic, and use the spread of those replicates to approximate its sampling distribution (standard errors, percentile intervals).
It fails or needs modification when:
- the statistic depends on extremes (the sample maximum: the maximum is repeated in about $1-(1-1/n)^n \to 63\%$ of resamples);
- data are dependent (use block bootstrap for time series, cluster bootstrap for grouped data);
- $n$ is very small or tails are very heavy;
- the parameter lies on a boundary.

*Practise: un10*

</details>

## Monte Carlo and sampling

### Q43. What is the error rate of Monte Carlo integration, and why does dimension not appear in it? `[core]`

<details><summary>Answer</summary>

The standard error is $\sigma_f/\sqrt n$, with $\sigma_f^2 = \operatorname{Var}_p(f(X))$; it is the CLT applied to $\frac1n\sum_i f(x_i)$.
Dimension does not appear explicitly (unlike grid quadrature, whose cost is exponential in $d$), but it hides in $\sigma_f$ and in how hard it is to sample from $p$.
Variance reduction: control variates, antithetic samples, stratification, importance sampling, quasi-Monte Carlo.

*Practise: np21*

</details>

### Q44. Explain importance sampling: estimator, optimal proposal, self-normalisation, and diagnostics. `[core]`

<details><summary>Answer</summary>

Estimate $\mathbb E_p[f]$ with samples from $q$: $\mathbb E_p[f] = \mathbb E_q\big[f(x)\frac{p(x)}{q(x)}\big] \approx \frac1n\sum_i w_i f(x_i)$, $w_i = p(x_i)/q(x_i)$.
- Unbiased if $q > 0$ wherever $pf \ne 0$. The variance-minimising proposal is $q^\star \propto \lvert f\rvert p$ (zero variance when $f \ge 0$).
- If $q$ has lighter tails than $p$, the weights have huge or infinite variance.
- Self-normalised IS, $\sum_i w_i f(x_i)/\sum_i w_i$, works with unnormalised $p$; it is biased but consistent.
- Diagnostic: effective sample size $\text{ESS} = (\sum_i w_i)^2/\sum_i w_i^2$.
Uses: off-policy evaluation, PPO's ratio, rare-event estimation for safety validation, covariate-shift weighting.

*Practise: np21*

</details>

### Q45. Describe inverse-transform sampling and rejection sampling. `[core]`

<details><summary>Answer</summary>

- Inverse transform: if $U\sim\text{Uniform}(0,1)$ then $F^{-1}(U)$ has CDF $F$. Exponential: $X = -\ln(1-U)/\lambda$.
- Rejection: with $p(x) \le Mq(x)$, draw $x\sim q$ and accept with probability $p(x)/(Mq(x))$; accepted samples are exactly from $p$, and the acceptance rate is $1/M$ (for normalised densities). It degrades exponentially with dimension because $M$ grows.
- Gaussians: Box–Muller, $\sqrt{-2\ln U_1}\cos(2\pi U_2)$.

*Practise: np18*

</details>

### Q46. Reparameterisation trick versus score-function estimator: how do you differentiate an expectation with respect to a distribution's parameters? `[core]`

<details><summary>Answer</summary>

Both estimate $\nabla_\phi\mathbb E_{q_\phi}[f(z)]$; reparameterisation has much lower variance but needs a differentiable $f$ and a reparameterisable $q$.
- Score function (REINFORCE): $\nabla_\phi\mathbb E_q[f] = \mathbb E_q[f(z)\nabla_\phi\log q_\phi(z)]$. Works for discrete $z$ and black-box $f$; high variance, reduced with baselines.
- Reparameterisation: write $z = g_\phi(\epsilon)$ with $\epsilon\sim p(\epsilon)$, e.g. $z = \mu + \sigma\epsilon$; then $\nabla_\phi\mathbb E[f] = \mathbb E_\epsilon[\nabla_\phi f(g_\phi(\epsilon))]$.
VAEs and SAC use reparameterisation; policy gradients use the score function because the environment is not differentiable.

*Practise: ar14, rl04, rl07*

</details>

### Q47. What is the Gumbel-max trick? `[deep]`

<details><summary>Answer</summary>

$\arg\max_i(\log p_i + G_i)$ with i.i.d. $G_i = -\log(-\log U_i)$ is an exact sample from $\text{Categorical}(p)$.
Gumbel-softmax replaces the argmax with $\operatorname{softmax}((\log p + G)/\tau)$, a differentiable relaxation that becomes one-hot as $\tau \to 0$ (with biased gradients). The straight-through variant uses the hard sample forward and the soft gradient backward.

</details>

### Q48. How do you sample uniformly on a sphere, and uniformly from a stream of unknown length? `[core]`

<details><summary>Answer</summary>

- Sphere: draw $z\sim\mathcal N(0, I_d)$ and return $z/\Vert z\Vert$; rotational invariance of the isotropic Gaussian makes the direction uniform. (This is how random projection directions are drawn for sliced tests.)
- Stream (reservoir sampling, size $k$): keep the first $k$ items; for item $i > k$, keep it with probability $k/i$, replacing a uniformly chosen reservoir item. By induction, each item seen so far is in the reservoir with probability $k/i$.

</details>

## Classic puzzles

### Q49. Coupon collector: how many draws on average to collect all $n$ coupons? `[core]`

<details><summary>Answer</summary>

$n H_n = n\sum_{k=1}^n \frac1k \approx n\ln n + \gamma n$ (with $\gamma \approx 0.577$).
Split the process into phases: having $k$ distinct coupons, each draw is new with probability $(n-k)/n$, so the phase is geometric with mean $n/(n-k)$. Summing over $k = 0,\dots,n-1$ gives $n\sum_{j=1}^n 1/j$.
For $n = 6$ (die faces): $6\times 2.45 = 14.7$ rolls.

</details>

### Q50. What is the expected number of fair coin tosses to see two heads in a row (HH)? And HT? `[core]`

<details><summary>Answer</summary>

6 for HH, 4 for HT.
States: $E_0$ (no progress) and $E_1$ (last toss was H).
$E_0 = 1 + \frac12E_1 + \frac12E_0$ and $E_1 = 1 + \frac12\cdot 0 + \frac12E_0$. The first gives $E_0 = 2 + E_1$; substituting, $E_1 = 2 + \frac12E_1$, so $E_1 = 4$ and $E_0 = 6$.
For HT, once you have an H you never lose progress (a further H keeps you in state "H"), so it is two geometric waits of mean 2: total 4. HH is slower because a T after H resets you.
General: $n$ heads in a row needs $2^{n+1}-2$ tosses.

</details>

### Q51. Break a stick at two uniformly random points. What is the probability the three pieces form a triangle? `[core]`

<details><summary>Answer</summary>

$1/4$.
The pieces form a triangle iff every piece is shorter than $1/2$. In the unit square of the two break points $(u, v)$, the region where all three pieces are below $1/2$ consists of two triangles of total area $1/4$. Equivalently, the probability that some piece exceeds $1/2$ is $3\times\frac14$ (each piece exceeds half with probability $1/4$, and at most one can).
**Follow-up:** Break once uniformly, then break the longer piece uniformly: with first piece $x < 1/2$, success probability is $x/(1-x)$, so $2\int_0^{1/2}\frac{x}{1-x}dx = 2\ln 2 - 1 \approx 0.386$.

</details>

### Q52. What is the expected number of fixed points of a uniformly random permutation of $n$ items? `[core]`

<details><summary>Answer</summary>

Exactly 1, for every $n$.
Indicator trick: $X = \sum_i \mathbb 1[\pi(i) = i]$ and each indicator has expectation $1/n$, so $\mathbb E[X] = n\cdot\frac1n = 1$ by linearity (no independence needed). The variance is also 1 for $n \ge 2$.
The probability of no fixed point (a derangement) tends to $1/e \approx 0.368$; the number of fixed points tends to Poisson(1).

</details>
