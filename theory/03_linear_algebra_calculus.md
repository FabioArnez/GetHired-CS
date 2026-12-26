# Linear Algebra and Calculus

The mathematical toolkit behind every derivation in the other banks: spectral decompositions, least squares, matrix calculus, curvature, constrained optimisation and numerical stability.
Practise writing shapes next to every expression; most errors in live derivations are shape errors.

## Eigenvalues and the spectral view

### Q1. When does a matrix have an eigendecomposition, and what does the spectral theorem add? `[core]`

<details><summary>Answer</summary>

$A = V\Lambda V^{-1}$ exists iff $A$ has $n$ linearly independent eigenvectors (diagonalisable); the spectral theorem says every real symmetric matrix is orthogonally diagonalisable, $A = Q\Lambda Q^\top$ with real eigenvalues and orthonormal eigenvectors.
- Non-diagonalisable example: the $2\times2$ Jordan block with ones on the diagonal and a one in the top-right corner (eigenvalue 1 twice, one eigenvector); such matrices have a Jordan form instead.
- Symmetric case consequences: $A^k = Q\Lambda^kQ^\top$, $f(A) = Qf(\Lambda)Q^\top$, and the quadratic form $x^\top Ax$ decouples into $\sum_i\lambda_i (q_i^\top x)^2$.
- Covariances, Hessians, Gram matrices and graph Laplacians are symmetric, which is why this case dominates in ML.

</details>

### Q2. Define the SVD and relate it to the eigendecomposition. `[core]`

<details><summary>Answer</summary>

Every real $m\times n$ matrix factors as $A = U\Sigma V^\top$ with orthonormal $U$ ($m\times m$), $V$ ($n\times n$) and non-negative singular values $\sigma_1\ge\sigma_2\ge\dots$ on the diagonal of $\Sigma$.
- $A^\top A = V\Sigma^2V^\top$ and $AA^\top = U\Sigma^2U^\top$: singular values are square roots of the eigenvalues of $A^\top A$; right singular vectors are its eigenvectors.
- Geometric reading: rotate ($V^\top$), scale axes ($\Sigma$), rotate ($U$).
- Rank = number of non-zero singular values; $\Vert A\Vert_2 = \sigma_1$; $\Vert A\Vert_F^2 = \sum_i\sigma_i^2$.
- Unlike the eigendecomposition, it always exists, even for non-square or defective matrices.

</details>

### Q3. What does the Eckart–Young theorem say? `[core]`

<details><summary>Answer</summary>

The best rank-$k$ approximation of $A$, in both spectral and Frobenius norms, is the truncated SVD $A_k = \sum_{i=1}^k\sigma_iu_iv_i^\top$.
Errors: $\Vert A - A_k\Vert_2 = \sigma_{k+1}$ and $\Vert A - A_k\Vert_F = \sqrt{\sum_{i>k}\sigma_i^2}$.
Uses: PCA, low-rank compression of weight matrices, the motivation for LoRA (updates assumed low rank), denoising. The fraction $\sum_{i\le k}\sigma_i^2/\sum_i\sigma_i^2$ is the "energy" retained.

*Practise: np10*

</details>

### Q4. How do you compute PCA with the SVD, and why must you centre the data? `[core]`

<details><summary>Answer</summary>

Centre $X$ ($n\times d$) column-wise, take $X = U\Sigma V^\top$; the principal directions are the columns of $V$, the scores are $U\Sigma$, and the variance along direction $i$ is $\sigma_i^2/(n-1)$.
- The covariance is $C = X^\top X/(n-1) = V\frac{\Sigma^2}{n-1}V^\top$, so SVD of the data avoids forming $C$ (which squares the condition number).
- Without centring, the first component points towards the mean rather than along the direction of maximal variance.
- PCA maximises retained variance, equivalently minimises squared reconstruction error (Eckart–Young).
- When $n \ll d$, the non-zero eigenvalues of $X^\top X$ ($d\times d$) and $XX^\top$ ($n\times n$) coincide, so work with the smaller one.

*Practise: np10*

</details>

### Q5. Give equivalent characterisations of a positive semi-definite matrix. `[core]`

<details><summary>Answer</summary>

For symmetric $A$, the following are equivalent: $x^\top Ax \ge 0$ for all $x$; all eigenvalues are $\ge 0$; $A = B^\top B$ for some $B$; all principal minors (not just the leading ones) are $\ge 0$.
- Positive definite: strict inequalities; then Sylvester's criterion on leading principal minors suffices, and a Cholesky factor exists.
- Examples: covariance matrices, Gram/kernel matrices, $J^\top J$, Hessians of convex functions, $\operatorname{diag}(p) - pp^\top$ for a probability vector $p$.
- The PSD cone is closed under addition and positive scaling, and under congruence $A \mapsto C^\top AC$.

</details>

### Q6. What is the condition number, and why does it matter in ML? `[core]`

<details><summary>Answer</summary>

$\kappa(A) = \sigma_{\max}/\sigma_{\min}$ (for symmetric positive-definite $A$, $\lambda_{\max}/\lambda_{\min}$): the worst-case amplification of relative error when solving $Ax = b$.
- Numerics: you can lose about $\log_{10}\kappa$ digits of precision; forming $X^\top X$ squares $\kappa$.
- Optimisation: gradient descent on a quadratic with Hessian condition number $\kappa$ contracts by $\frac{\kappa-1}{\kappa+1}$ per step, so it needs $O(\kappa)$ iterations.
- Remedies: feature standardisation, normalisation layers, preconditioning (Adam's diagonal scaling, Shampoo, K-FAC), ridge regularisation ($\kappa$ of $X^\top X + \lambda I$ is $(\sigma_{\max}^2+\lambda)/(\sigma_{\min}^2+\lambda)$).

</details>

### Q7. What are the properties of orthogonal matrices? `[core]`

<details><summary>Answer</summary>

$Q^\top Q = I$: columns are orthonormal, $Q^{-1} = Q^\top$, and $Q$ preserves inner products and norms.
- $\det Q = \pm1$ (rotations have $+1$, reflections $-1$); eigenvalues lie on the unit circle; all singular values are 1, so $\kappa(Q) = 1$.
- Products of orthogonal matrices are orthogonal.
- ML uses: orthogonal initialisation for RNNs (preserves gradient norms), rotations in RoPE, Hadamard rotations to spread activation outliers before quantisation, whitening up to rotation.

</details>

### Q8. What is the Rayleigh quotient, and how does it characterise eigenvalues? `[deep]`

<details><summary>Answer</summary>

For symmetric $A$, $R(x) = \frac{x^\top Ax}{x^\top x}$ satisfies $\lambda_{\min}\le R(x)\le\lambda_{\max}$, with the extremes attained at the corresponding eigenvectors.
Courant–Fischer generalises this: $\lambda_k = \max_{\dim S = k}\min_{x\in S, x\ne0}R(x)$.
Uses: the first principal component maximises $u^\top Cu$ over unit $u$; sharpness is $\max_{\Vert v\Vert=1}v^\top Hv$; spectral clustering minimises a Rayleigh quotient of the graph Laplacian.

</details>

## Identities

### Q9. List the trace and determinant identities you should know cold. `[core]`

<details><summary>Answer</summary>

- $\operatorname{tr}(AB) = \operatorname{tr}(BA)$ and cyclic permutations: $\operatorname{tr}(ABC) = \operatorname{tr}(CAB)$.
- $x^\top Ax = \operatorname{tr}(Axx^\top)$, so $\mathbb E[x^\top Ax] = \operatorname{tr}(A\Sigma) + \mu^\top A\mu$.
- $\operatorname{tr}A = \sum_i\lambda_i$, $\det A = \prod_i\lambda_i$.
- $\det(AB) = \det A\det B$, $\det(A^{-1}) = 1/\det A$, $\det(cA) = c^n\det A$.
- Matrix determinant lemma: $\det(A + uv^\top) = (1 + v^\top A^{-1}u)\det A$.
- $\Vert A\Vert_F^2 = \operatorname{tr}(A^\top A)$.

</details>

### Q10. State the key rank facts. `[core]`

<details><summary>Answer</summary>

- $\operatorname{rank}(AB)\le\min(\operatorname{rank}A,\operatorname{rank}B)$ and $\operatorname{rank}(A+B)\le\operatorname{rank}A+\operatorname{rank}B$.
- $\operatorname{rank}(A^\top A) = \operatorname{rank}(A)$.
- Rank–nullity: $\operatorname{rank}A + \dim\ker A = n$ (number of columns).
- An outer product $uv^\top$ has rank 1; a sum of $r$ outer products has rank at most $r$.
- ML consequences: attention logits $QK^\top$ with head dimension $d_h$ have rank at most $d_h$; a LoRA update $BA$ has rank at most $r$; an embedding matrix with collapsed dimensions has low rank (which RankMe measures).

</details>

### Q11. State the Woodbury identity and where it is used. `[deep]`

<details><summary>Answer</summary>

$$(A + UCV)^{-1} = A^{-1} - A^{-1}U\big(C^{-1} + VA^{-1}U\big)^{-1}VA^{-1}.$$

It turns an $n\times n$ inverse into a $k\times k$ one when the update has rank $k \ll n$.
Rank-one case (Sherman–Morrison): $(A+uv^\top)^{-1} = A^{-1} - \frac{A^{-1}uv^\top A^{-1}}{1+v^\top A^{-1}u}$.
Uses: Kalman gain in information form, Gaussian process inference with inducing points, recursive least squares, Laplace approximations with low-rank plus diagonal structure.

</details>

### Q12. What is the Schur complement, and why does it appear in Gaussian conditioning? `[deep]`

<details><summary>Answer</summary>

For a block matrix with blocks $A$ (top-left), $B$, $C$, $D$ and invertible $D$, the Schur complement of $D$ is $S = A - BD^{-1}C$.
- The determinant of the whole block matrix is $\det D\cdot\det S$, and the top-left block of its inverse is $S^{-1}$.
- For a joint Gaussian, the conditional covariance $\Sigma_{11} - \Sigma_{12}\Sigma_{22}^{-1}\Sigma_{21}$ is the Schur complement of $\Sigma_{22}$; equivalently, the top-left block of the precision matrix is the inverse conditional covariance.
- A symmetric block matrix with $D \succ 0$ is PSD iff $S \succeq 0$.

</details>

### Q13. What does the determinant mean geometrically, and how does it enter the change-of-variables formula? `[core]`

<details><summary>Answer</summary>

$\lvert\det A\rvert$ is the factor by which $A$ scales volumes (the sign records orientation).
For an invertible, differentiable $y = f(x)$: $p_Y(y) = p_X(f^{-1}(y)) \big\lvert\det J_{f^{-1}}(y)\big\rvert$, i.e. $\log p_Y(y) = \log p_X(x) - \log\lvert\det J_f(x)\rvert$.
Normalising flows are built so that this log-determinant is cheap (triangular Jacobians in coupling layers). It is also why differential entropy changes under reparameterisation: $h(AX) = h(X) + \log\lvert\det A\rvert$.

</details>

### Q14. Define linear independence, and how do you test it numerically? `[core]`

<details><summary>Answer</summary>

*Reported: Google DeepMind research-scientist-intern quiz (candidate report on Glassdoor).*

Vectors $v_1,\dots,v_k$ are linearly independent if $\sum_ic_iv_i = 0$ forces $c = 0$, i.e. none is a combination of the others. Equivalently $V = [v_1\cdots v_k]$ has rank $k$ and a trivial null space, its Gram matrix $V^\top V$ is positive definite, and for $k = n$ its determinant is non-zero.
- In floating point, exact independence is not a meaningful test; use the SVD. The numerical rank is the number of singular values above a tolerance such as $\sigma_{\max}\cdot\max(n,k)\cdot\varepsilon_{\text{machine}}$ (NumPy's `matrix_rank` default); a small $\sigma_{\min}/\sigma_{\max}$ (large condition number) means nearly dependent.
- Do not use the determinant: it scales as $c^n$ under $V\mapsto cV$, overflows or underflows, and says nothing reliable about near-dependence.
- QR with column pivoting also reveals the rank and which columns are (nearly) dependent.
- ML consequences: collinear features make least squares ill-posed (ridge fixes it); collapsed embeddings have nearly dependent dimensions, which effective-rank measures such as RankMe detect.

</details>

### Q15. Evaluate the Gaussian integral, and use it to get the normalising constant and moments of a Gaussian. `[core]`

<details><summary>Answer</summary>

*Reported: Google DeepMind research-engineer maths round, "compute a given integral" (candidate report on Glassdoor). The integral was not specified; Gaussian integrals, change of variables and integration by parts are the standard practice set.*

$I = \int_{-\infty}^{\infty}e^{-x^2/2}dx = \sqrt{2\pi}$.
Square it and switch to polar coordinates, where $dx\,dy = r\,dr\,d\theta$ (the Jacobian determinant is $r$):
$$I^2 = \int_0^{2\pi}\int_0^\infty e^{-r^2/2}r\,dr\,d\theta = 2\pi\Big[-e^{-r^2/2}\Big]_0^\infty = 2\pi.$$
- Substituting $x = (y-\mu)/\sigma$ gives $\int e^{-(y-\mu)^2/(2\sigma^2)}dy = \sigma\sqrt{2\pi}$, the normaliser of $\mathcal N(\mu,\sigma^2)$; in $d$ dimensions it is $(2\pi)^{d/2}\lvert\Sigma\rvert^{1/2}$ (diagonalise $\Sigma$ and change variables).
- Second moment by parts, with $u = x$ and $dv = xe^{-x^2/2}dx$: $\int x^2e^{-x^2/2}dx = \big[-xe^{-x^2/2}\big]+\int e^{-x^2/2}dx = \sqrt{2\pi}$, so $\mathbb E[X^2] = 1$ for $X\sim\mathcal N(0,1)$. Stein's identity $\mathbb E[Xf(X)] = \mathbb E[f'(X)]$ gives $\mathbb E[X^{2k}] = (2k-1)!!$.
- $\mathbb E\lvert X\rvert = 2\int_0^\infty x\,\phi(x)\,dx = \sqrt{2/\pi}$.
- Completing the square: $\int e^{-ax^2/2+bx}dx = \sqrt{2\pi/a}\,e^{b^2/(2a)}$ for $a>0$, which gives the moment-generating function $\mathbb E[e^{tX}] = e^{t^2/2}$ and underlies Gaussian conjugacy calculations.
Related staples: $\Gamma(1/2) = \sqrt\pi$, and Laplace's method for integrals of the form $\int e^{nf(x)}dx$.

</details>

## Least squares and projections

### Q16. Derive the least-squares solution and give its geometric interpretation. `[core]`

<details><summary>Answer</summary>

Minimise $\Vert Xw - y\Vert^2$: the gradient $2X^\top(Xw - y) = 0$ gives the normal equations $X^\top Xw = X^\top y$, so $\hat w = (X^\top X)^{-1}X^\top y$ for full column rank.
Geometry: $X\hat w$ is the orthogonal projection of $y$ onto the column space of $X$; the residual $y - X\hat w$ is orthogonal to every column ($X^\top r = 0$).
The objective is convex with Hessian $2X^\top X \succeq 0$, so any stationary point is a global minimum; it is unique iff $X$ has full column rank.

*Practise: np07*

</details>

### Q17. What is the ridge solution, and what does it do in the SVD basis? `[core]`

<details><summary>Answer</summary>

$\hat w_\lambda = (X^\top X + \lambda I)^{-1}X^\top y$, which always exists for $\lambda > 0$.
With $X = U\Sigma V^\top$: $\hat w_\lambda = V\operatorname{diag}\Big(\frac{\sigma_i}{\sigma_i^2+\lambda}\Big)U^\top y$, compared with $V\operatorname{diag}(1/\sigma_i)U^\top y$ for OLS.
Directions with $\sigma_i^2 \gg \lambda$ are almost untouched; directions with $\sigma_i^2 \ll \lambda$ are shrunk towards zero instead of being amplified by $1/\sigma_i$. The effective degrees of freedom are $\sum_i\frac{\sigma_i^2}{\sigma_i^2+\lambda}$.

</details>

### Q18. What is the Moore–Penrose pseudo-inverse, and what does $X^{+}y$ solve? `[core]`

<details><summary>Answer</summary>

$X^{+} = V\Sigma^{+}U^\top$, where $\Sigma^{+}$ inverts the non-zero singular values and leaves zeros.
$X^{+}y$ is the minimum-norm least-squares solution: among all minimisers of $\Vert Xw - y\Vert$ it has the smallest $\Vert w\Vert$.
- Full column rank (tall): $X^{+} = (X^\top X)^{-1}X^\top$.
- Full row rank (wide, under-determined): $X^{+} = X^\top(XX^\top)^{-1}$, which gives the exact interpolant of minimum norm.
- Ridge with $\lambda\to0^+$ converges to $X^{+}y$, and gradient descent from zero on least squares converges to it too (relevant to double descent).

</details>

### Q19. What are the properties of an orthogonal projection matrix? `[core]`

<details><summary>Answer</summary>

$P = X(X^\top X)^{-1}X^\top$ projects onto the column space of $X$; it is symmetric and idempotent ($P^2 = P$, $P^\top = P$).
- Eigenvalues are 0 or 1; $\operatorname{tr}P = \operatorname{rank}P$.
- $I - P$ projects onto the orthogonal complement.
- Onto a unit vector $u$: $P = uu^\top$; with an orthonormal basis $Q$: $P = QQ^\top$.
- In regression, $P$ is the "hat matrix"; its diagonal gives the leverages.

</details>

### Q20. How should you solve least squares numerically? `[deep]`

<details><summary>Answer</summary>

Use QR (or SVD for rank-deficient problems), not the normal equations.
- Normal equations: fast, but $\kappa(X^\top X) = \kappa(X)^2$, so precision is lost for ill-conditioned $X$.
- QR: $X = QR$, then solve the triangular system $Rw = Q^\top y$; error governed by $\kappa(X)$.
- SVD: most robust; lets you truncate tiny singular values (a pseudo-inverse with a threshold).
- Huge problems: iterative solvers (conjugate gradient, LSQR) using only matrix–vector products.

</details>

## Matrix calculus

### Q21. What are the gradient and Hessian of $x^\top Ax$? `[core]`

<details><summary>Answer</summary>

$\nabla_x(x^\top Ax) = (A + A^\top)x$, which is $2Ax$ for symmetric $A$; the Hessian is $A + A^\top$.
Derivation: $x^\top Ax = \sum_{ij}x_iA_{ij}x_j$, so $\partial/\partial x_k = \sum_jA_{kj}x_j + \sum_ix_iA_{ik}$.
Related: $\nabla_x(b^\top x) = b$, $\nabla_x\Vert x\Vert^2 = 2x$, $\nabla_x\Vert x\Vert = x/\Vert x\Vert$ (for $x \ne 0$).

</details>

### Q22. What is the gradient of $\Vert Xw - y\Vert^2$ with respect to $w$, and of $\Vert XW - Y\Vert_F^2$ with respect to $W$? `[core]`

<details><summary>Answer</summary>

$\nabla_w\Vert Xw - y\Vert^2 = 2X^\top(Xw - y)$ and $\nabla_W\Vert XW - Y\Vert_F^2 = 2X^\top(XW - Y)$.
Shape check with $X$ of shape $n\times d$ and $W$ of shape $d\times k$: $X^\top$ is $d\times n$, the residual is $n\times k$, product $d\times k$, which matches $W$.
Rule of thumb: the gradient of a scalar with respect to a matrix has the matrix's shape, and you can usually fix transposes by matching shapes.

*Practise: np07*

</details>

### Q23. What are the derivatives of $\log\det A$, $A^{-1}$ and $\operatorname{tr}(AB)$? `[core]`

<details><summary>Answer</summary>

- $\nabla_A\log\det A = A^{-\top}$ (for $\det A > 0$; the same holds for $\log\lvert\det A\rvert$). From Jacobi's formula $d\det A = \det A\operatorname{tr}(A^{-1}dA)$.
- $d(A^{-1}) = -A^{-1}(dA)A^{-1}$ (differentiate $AA^{-1} = I$).
- $\nabla_A\operatorname{tr}(AB) = B^\top$, $\nabla_A\operatorname{tr}(A^\top B) = B$, $\nabla_A\operatorname{tr}(ABA^\top) = A(B + B^\top)$.
Application: the Gaussian MLE of the covariance. Setting the gradient of $-\frac n2\log\det\Sigma - \frac12\sum_i(x_i-\mu)^\top\Sigma^{-1}(x_i-\mu)$ to zero gives $\hat\Sigma = \frac1n\sum_i(x_i-\mu)(x_i-\mu)^\top$.

</details>

### Q24. Derive the Jacobian of the softmax. `[core]`

<details><summary>Answer</summary>

$\frac{\partial p_i}{\partial z_j} = p_i(\delta_{ij} - p_j)$, i.e. $J = \operatorname{diag}(p) - pp^\top$.
Derivation: $p_i = e^{z_i}/S$ with $S = \sum_k e^{z_k}$; the quotient rule gives $\delta_{ij}p_i - p_ip_j$.
Properties: symmetric, PSD, and $J\mathbf 1 = 0$ (adding a constant to all logits changes nothing), so its rank is at most $K-1$. Backprop through softmax: $\bar z = J\bar p = p\odot(\bar p - (p^\top\bar p)\mathbf 1)$; combined with cross-entropy this collapses to $p - y$.

*Practise: np02, np03*

</details>

### Q25. What are the gradient and Hessian of log-sum-exp, and what follows? `[core]`

<details><summary>Answer</summary>

$\nabla\operatorname{LSE}(z) = \operatorname{softmax}(z)$ and $\nabla^2\operatorname{LSE}(z) = \operatorname{diag}(p) - pp^\top \succeq 0$, so LSE is convex.
Consequences: cross-entropy $\operatorname{LSE}(z) - z_y$ is convex in the logits, hence softmax regression is convex in its weights. LSE is a smooth maximum: $\max_i z_i \le \operatorname{LSE}(z) \le \max_i z_i + \log K$, and $\tau\operatorname{LSE}(z/\tau)\to\max_iz_i$ as $\tau\to0$. The energy score for OoD detection is $-T\operatorname{LSE}(z/T)$.

</details>

### Q26. What is the Jacobian of L2 normalisation $x \mapsto x/\Vert x\Vert$? `[deep]`

<details><summary>Answer</summary>

$J = \frac{1}{\Vert x\Vert}\big(I - \hat x\hat x^\top\big)$ with $\hat x = x/\Vert x\Vert$.
The gradient is projected onto the tangent space of the sphere (radial components are removed) and scaled by $1/\Vert x\Vert$, so embeddings with small norms receive large gradients.
Relevance: cosine-similarity losses (CLIP, InfoNCE with normalised embeddings); the effective learning rate on the sphere decreases as the raw norm grows, which interacts with weight decay.

</details>

### Q27. Explain backpropagation as vector–Jacobian products, and why reverse mode is used for training. `[core]`

<details><summary>Answer</summary>

For a composition $L = f_K\circ\dots\circ f_1(x)$ with scalar $L$, the gradient is $\nabla_xL = J_1^\top J_2^\top\cdots J_K^\top\cdot 1$. Reverse mode evaluates this right-to-left as a chain of vector–Jacobian products, never forming a Jacobian.
- Cost: one reverse sweep gives the full gradient for a small constant multiple of the forward cost, regardless of the number of parameters. Forward mode (Jacobian–vector products) would need one pass per input dimension.
- Price: memory, since forward activations must be stored (or recomputed) for the backward pass.
- Forward mode wins when outputs outnumber inputs (e.g. Jacobians of small input spaces).

*Practise: np12*

</details>

### Q28. Backpropagate through a linear layer $Y = XW + b$. `[core]`

<details><summary>Answer</summary>

With $X$: $N\times d_{\text{in}}$, $W$: $d_{\text{in}}\times d_{\text{out}}$ and upstream gradient $G = \partial L/\partial Y$ ($N\times d_{\text{out}}$):
$\partial L/\partial W = X^\top G$, $\partial L/\partial X = GW^\top$, $\partial L/\partial b = \sum_{n}G_{n,:}$.
Every formula is forced by shape matching. For ReLU, multiply $G$ elementwise by $\mathbb 1[\text{pre-activation} > 0]$. Check with a finite-difference gradient test in float64.

*Practise: np12*

</details>

### Q29. Write the backward pass of batch normalisation. `[deep]`

<details><summary>Answer</summary>

With $\hat x_i = (x_i - \mu)/\sigma$, $\sigma = \sqrt{\operatorname{Var}_B + \epsilon}$, $y_i = \gamma\hat x_i + \beta$ over a batch of $N$:

$$\frac{\partial L}{\partial x_i} = \frac{\gamma}{N\sigma}\Big(N g_i - \sum_j g_j - \hat x_i\sum_j g_j\hat x_j\Big), \qquad g_i = \frac{\partial L}{\partial y_i},$$

and $\partial L/\partial\gamma = \sum_ig_i\hat x_i$, $\partial L/\partial\beta = \sum_ig_i$.
Interpretation: the input gradient is the upstream gradient with its mean and its component along $\hat x$ removed, because shifting or scaling the whole batch does not change $\hat x$. In SyncBN both sums must be all-reduced across devices.

*Practise: np14, ds06*

</details>

### Q30. How do you compute a Hessian–vector product without forming the Hessian, and what is it used for? `[deep]`

<details><summary>Answer</summary>

$Hv = \nabla_\theta\big(\nabla_\theta L\cdot v\big)$: differentiate the scalar $g^\top v$ a second time (reverse-over-reverse) or use forward-over-reverse (a JVP of the gradient), at a cost of a few gradient evaluations and $O(p)$ memory.
Uses: power iteration for the top Hessian eigenvalue (sharpness), Lanczos for spectral density, Newton–CG and truncated Newton methods, influence functions, and curvature-aware analyses such as Laplace approximations (usually via GGN/Fisher products instead).

</details>

### Q31. What are the Jacobian, the gradient and the Hessian, what are their shapes, and what does each cost with automatic differentiation? `[core]`

<details><summary>Answer</summary>

*Reported: Google DeepMind research-scientist-intern quiz, "what is a Jacobian?" (candidate report on Glassdoor).*

For $f:\mathbb R^n\to\mathbb R^m$, the Jacobian $J\in\mathbb R^{m\times n}$ has $J_{ij} = \partial f_i/\partial x_j$ and gives the best linear approximation $f(x+\delta)\approx f(x)+J\delta$. For scalar $f$, the gradient $\nabla f\in\mathbb R^n$ is the transpose of the $1\times n$ Jacobian, and the Hessian $H\in\mathbb R^{n\times n}$, $H_{ij} = \partial^2f/\partial x_i\partial x_j$, is the Jacobian of the gradient (symmetric when $f$ is twice continuously differentiable).
- Autodiff primitives, each a small constant multiple of one evaluation of $f$: a Jacobian–vector product $Jv$ (forward mode), a vector–Jacobian product $u^\top J$ (reverse mode), a Hessian–vector product $Hv$ (forward-over-reverse).
- The full Jacobian needs $n$ forward passes or $m$ reverse passes; for a scalar loss ($m = 1$) one reverse pass gives the whole gradient, which is why training uses reverse mode. The full Hessian needs $n$ Hessian–vector products and $O(n^2)$ memory, infeasible for a network.
- Chain rule: $J_{g\circ f}(x) = J_g(f(x))\,J_f(x)$; backprop evaluates the product right to left as vector–Jacobian products.
- Uses: Jacobian determinants in change of variables (flows), Jacobian norms for sensitivity and Lipschitz bounds, the Hessian for curvature, Newton steps and Laplace approximations.

</details>

### Q32. How do you check a gradient implementation numerically? `[core]`

<details><summary>Answer</summary>

*Reported: NVIDIA research-intern loop, "code a neural network from scratch" (candidate report on Glassdoor); gradient checking is the standard follow-up.*

Compare the analytic gradient with a central finite difference on random coordinates or random directions: $g_i\approx\frac{f(\theta+he_i)-f(\theta-he_i)}{2h}$, whose truncation error is $O(h^2)$ (a one-sided difference is only $O(h)$).
- Use float64 and $h$ around $10^{-5}$–$10^{-6}$: larger $h$ increases truncation error, smaller $h$ increases round-off, which scales like $\varepsilon_{\text{machine}}\lvert f\rvert/h$.
- Report a relative error $\lvert g_a-g_n\rvert/\max(\lvert g_a\rvert,\lvert g_n\rvert,\text{tiny})$: around $10^{-7}$ or below is good in float64, around $10^{-4}$ is suspicious, larger means a bug.
- For many parameters, check directions: compare $\frac{f(\theta+hv)-f(\theta-hv)}{2h}$ with $\nabla f\cdot v$ for random $v$.
- Pitfalls: kinks (ReLU at 0, max, abs) give spurious mismatches when the perturbation crosses them; fix all randomness (dropout, sampling); BatchNorm in training mode couples the examples in a batch; test a small network, with and without regularisation.
- `torch.autograd.gradcheck` automates this in double precision.

*Practise: np13, np12*

</details>

## Curvature, convexity and optimisation

### Q33. How does the Hessian characterise convexity and stationary points? `[core]`

<details><summary>Answer</summary>

A twice-differentiable $f$ is convex iff $\nabla^2f(x)\succeq0$ everywhere; $\mu$-strongly convex iff $\nabla^2f\succeq\mu I$; $L$-smooth (Lipschitz gradient) iff $-LI\preceq\nabla^2 f\preceq LI$.
At a stationary point: Hessian positive definite gives a strict local minimum, negative definite a maximum, indefinite a saddle; semi-definite is inconclusive.
For convex $f$ every local minimum is global, and strong convexity with smoothness gives linear convergence of GD with rate governed by $\kappa = L/\mu$.

</details>

### Q34. What does a second-order Taylor expansion tell you about the gradient-descent step size? `[core]`

<details><summary>Answer</summary>

$f(w - \eta g)\approx f(w) - \eta\Vert g\Vert^2 + \frac{\eta^2}{2}g^\top Hg$, so the loss decreases if $\eta < 2\Vert g\Vert^2/(g^\top Hg)$ and the locally optimal step is $\Vert g\Vert^2/(g^\top Hg)$.
For $L$-smooth $f$ (descent lemma): $f(y)\le f(x) + \nabla f(x)^\top(y-x) + \frac L2\Vert y-x\Vert^2$, so $\eta = 1/L$ guarantees $f(w - g/L)\le f(w) - \frac{\Vert g\Vert^2}{2L}$.
First-order Taylor also gives the delta method for uncertainty propagation: $\operatorname{Var}(f(X))\approx\nabla f^\top\Sigma\nabla f$.

</details>

### Q35. Describe Newton's method, its strengths and why it is rarely used directly for deep nets. `[core]`

<details><summary>Answer</summary>

$w \leftarrow w - H^{-1}g$: jump to the minimum of the local quadratic model.
- Strengths: quadratic convergence near a strict minimum; affine invariance (insensitive to conditioning).
- Weaknesses: $O(p^2)$ memory and $O(p^3)$ time for $p$ parameters; it is attracted to any stationary point, including saddles, when $H$ is indefinite; stochastic Hessians are noisy.
- Practical descendants: Gauss–Newton/Fisher (PSD curvature), natural gradient, K-FAC and Shampoo (Kronecker-factored preconditioners), L-BFGS, damping/trust regions. Adam is a crude diagonal preconditioner.

</details>

### Q36. Are saddle points or local minima the main obstacle in high-dimensional non-convex optimisation? `[deep]`

<details><summary>Answer</summary>

Saddle points (and flat regions) are far more common than poor local minima in high dimensions.
Heuristic: at a random critical point each Hessian eigenvalue's sign is roughly a coin flip, so having all $p$ positive is exponentially unlikely unless the loss is low; empirical and random-matrix analyses support that critical points with high loss are mostly saddles.
Gradient noise and perturbations let GD escape strict saddles, though it can slow down near them. In practice, plateaus, ill-conditioning and poor initialisation matter more than bad local minima.

</details>

### Q37. Why is a neural network's loss non-convex even for a two-layer network? `[core]`

<details><summary>Answer</summary>

Permutation symmetry: swapping two hidden units (with their incoming and outgoing weights) gives the same function, so every minimum has many equivalent copies. The average of two such copies is generally not a minimum, which a convex function would require.
Other symmetries: ReLU rescaling ($w_{\text{in}}\to cw_{\text{in}}$, $w_{\text{out}}\to w_{\text{out}}/c$ for $c > 0$), sign flips for odd activations. They create connected valleys and flat directions in the loss landscape; linear mode connectivity studies whether minima can be joined by low-loss paths after aligning permutations.

</details>

## Constrained optimisation

### Q38. How do Lagrange multipliers work? Use them to maximise $x^\top Ax$ on the unit sphere. `[core]`

<details><summary>Answer</summary>

At a constrained optimum of $f$ subject to $g(x) = 0$, the gradients are parallel: $\nabla f = \lambda\nabla g$ (stationary point of $\mathcal L = f - \lambda g$).
Example: $\max x^\top Ax$ subject to $x^\top x = 1$ gives $2Ax = 2\lambda x$, so $x$ is an eigenvector, and the objective equals $\lambda$; the maximum is $\lambda_{\max}$. This is PCA's first component.
Intuition: moving along the constraint surface cannot increase $f$ to first order, so $\nabla f$ has no tangential component.

</details>

### Q39. State the KKT conditions and interpret complementary slackness. `[core]`

<details><summary>Answer</summary>

For $\min f(x)$ subject to $g_i(x)\le0$ and $h_j(x) = 0$, with $\mathcal L = f + \sum_i\mu_ig_i + \sum_j\nu_jh_j$:
1. stationarity: $\nabla_x\mathcal L = 0$;
2. primal feasibility: $g_i\le0$, $h_j = 0$;
3. dual feasibility: $\mu_i\ge0$;
4. complementary slackness: $\mu_ig_i(x) = 0$.
Complementary slackness: a constraint either binds ($g_i = 0$) or its multiplier is zero. In SVMs, only points on or inside the margin have $\alpha_i > 0$ (support vectors).
KKT is necessary under constraint qualifications and sufficient for convex problems (with Slater's condition giving strong duality).

</details>

### Q40. Derive the maximum-entropy distribution with a fixed expected energy. `[deep]`

<details><summary>Answer</summary>

It is the Gibbs (Boltzmann) distribution $p_i\propto e^{-\beta E_i}$, i.e. a softmax of negative energies.
Maximise $-\sum_ip_i\log p_i$ subject to $\sum_ip_iE_i = \bar E$ and $\sum_ip_i = 1$. Stationarity of the Lagrangian gives $-\log p_i - 1 - \beta E_i - \nu = 0$, so $p_i = e^{-\beta E_i}/Z$; $\beta$ is chosen to match $\bar E$ and plays the role of an inverse temperature.
With constraints on the mean and variance of a continuous variable, the same argument yields a Gaussian. This is the link between energy-based models, softmax temperature, and MPPI's exponential weighting.

</details>

## Numerics

### Q41. Explain power iteration and give ML uses. `[core]`

<details><summary>Answer</summary>

Repeat $v\leftarrow Av/\Vert Av\Vert$; if $\lvert\lambda_1\rvert > \lvert\lambda_2\rvert$ and $v_0$ has a component along $u_1$, $v$ converges to $u_1$ with error shrinking like $\lvert\lambda_2/\lambda_1\rvert^k$; $v^\top Av$ estimates $\lambda_1$.
Uses: spectral normalisation (one power step per training step on $W^\top W$ to estimate $\sigma_{\max}(W)$), top Hessian eigenvalue via Hessian–vector products, PageRank. Deflation or subspace (block) iteration gives further eigenvectors; Lanczos converges faster.

</details>

### Q42. How do you compute softmax and log-sum-exp stably? `[core]`

<details><summary>Answer</summary>

Subtract the maximum: $\operatorname{softmax}(z) = \operatorname{softmax}(z - \max_iz_i)$ and $\operatorname{LSE}(z) = m + \log\sum_ie^{z_i - m}$ with $m = \max_iz_i$.
Without it, $e^{z}$ overflows for large logits (fp16 overflows above about $e^{11}$ since its maximum is 65,504) and underflows for very negative ones, producing NaN or $\log 0$.
Compute log-probabilities as $z - \operatorname{LSE}(z)$ directly; never take the log of a computed softmax. Fully masked attention rows (all $-\infty$) need special handling, since $\max$ is then $-\infty$.

*Practise: np02*

</details>

### Q43. How do you compute the sigmoid, softplus and binary cross-entropy stably? `[core]`

<details><summary>Answer</summary>

Work with logits and branch on the sign.
- $\operatorname{softplus}(z) = \log(1+e^z) = \max(z, 0) + \operatorname{log1p}(e^{-\lvert z\rvert})$.
- $\log\sigma(z) = -\operatorname{softplus}(-z)$ and $\log(1-\sigma(z)) = -\operatorname{softplus}(z)$.
- BCE with logits: $\max(z,0) - zy + \operatorname{log1p}(e^{-\lvert z\rvert})$.
- Use `log1p` and `expm1` for arguments near zero to avoid cancellation.
This is why frameworks provide a fused "with logits" loss.

*Practise: np03, pt12*

</details>

### Q44. Compare fp32, fp16 and bf16, and name two classic floating-point pitfalls. `[core]`

<details><summary>Answer</summary>

Bit layout (sign–exponent–mantissa): fp32 1–8–23, fp16 1–5–10, bf16 1–8–7.
- bf16 has fp32's dynamic range (maximum about $3.4\times10^{38}$) but coarse precision (spacing at 1 is $2^{-7}\approx 0.0078$).
- fp16 has finer precision ($2^{-10}\approx 0.00098$) but a small range (maximum 65,504, smallest normal about $6\times10^{-5}$), so gradients underflow without loss scaling.
- fp32's spacing at 1 is $2^{-23}\approx1.2\times10^{-7}$.
Pitfalls: catastrophic cancellation when subtracting nearly equal numbers (e.g. $\mathbb E[x^2] - \mathbb E[x]^2$ for the variance; use Welford or two-pass); swamping in long sums (adding small numbers to a large accumulator in low precision; accumulate in fp32, use pairwise or Kahan summation). Floating-point addition is not associative, which breaks bitwise reproducibility across different reduction orders.

</details>

### Q45. Why should you avoid computing explicit matrix inverses? `[core]`

<details><summary>Answer</summary>

To solve $Ax = b$, factorise (LU, or Cholesky for SPD) and use triangular solves; it is cheaper and more accurate than forming $A^{-1}$ and multiplying.
Explicit inversion costs more, amplifies rounding error, and destroys structure (sparsity, bandedness). Use `solve`, `cho_solve`, `lstsq`; compute $\log\det$ from the factorisation, not from $\det$ (which overflows or underflows).

</details>

### Q46. What is the Cholesky decomposition and what is it used for? `[core]`

<details><summary>Answer</summary>

Every symmetric positive-definite $A$ factors as $A = LL^\top$ with lower-triangular $L$ with positive diagonal; it costs about $n^3/3$ flops (half of LU) and is numerically stable without pivoting.
Uses: sampling $\mathcal N(\mu,\Sigma)$ as $\mu + Lz$; $\log\det A = 2\sum_i\log L_{ii}$; solving SPD systems (GPs, Kalman filters, Newton steps). If it fails, the matrix is not numerically positive definite; add jitter $\epsilon I$.

*Practise: np19*

</details>

### Q47. Define the spectral, Frobenius and nuclear norms, and bound a network's Lipschitz constant. `[deep]`

<details><summary>Answer</summary>

$\Vert A\Vert_2 = \sigma_1$, $\Vert A\Vert_F = \sqrt{\sum_i\sigma_i^2}$, $\Vert A\Vert_{\ast} = \sum_i\sigma_i$, with $\Vert A\Vert_2\le\Vert A\Vert_F\le\sqrt{r}\Vert A\Vert_2$ for rank $r$.
For $f = W_L\circ\phi\circ\dots\circ\phi\circ W_1$ with 1-Lipschitz activations (ReLU, tanh), $\operatorname{Lip}(f)\le\prod_l\Vert W_l\Vert_2$. The bound is usually very loose, but controlling it (spectral normalisation, Parseval networks) gives robustness certificates and distance-awareness for uncertainty (SNGP-style methods). The nuclear norm is the convex surrogate for rank.

</details>

### Q48. What does the Johnson–Lindenstrauss lemma say, and what does it tell you about random directions in high dimension? `[deep]`

<details><summary>Answer</summary>

$n$ points in $\mathbb R^d$ can be mapped by a random linear projection to $k = O(\epsilon^{-2}\log n)$ dimensions with all pairwise distances preserved within a factor $1\pm\epsilon$, independently of $d$.
Related fact: two independent uniformly random unit vectors in $\mathbb R^d$ have inner product with mean 0 and variance $1/d$, so they are nearly orthogonal in high dimension.
Implications: random projections are cheap sketches (random features, sliced statistics such as SIGReg's projections), and a handful of random directions sees only a thin sample of a high-dimensional distribution's structure, which is why directions are resampled.

</details>

### Q49. What are the time complexities of the common linear-algebra operations? `[core]`

<details><summary>Answer</summary>

*Reported: Google DeepMind research-scientist-intern quiz, "time complexity of [a linear-algebra operation]" (candidate report on Glassdoor).*

Leading-order costs for dense matrices:
- Dot product $O(n)$; matrix–vector $O(n^2)$; an $(n\times k)$ by $(k\times m)$ product $O(nkm)$ ($2nkm$ flops), so $O(n^3)$ for square matrices. Strassen-type algorithms are asymptotically faster (about $n^{2.81}$) but rarely used in ML.
- Factorisations of an $n\times n$ matrix: LU about $\frac23n^3$ flops, Cholesky about $\frac13n^3$, Householder QR about $\frac43n^3$; each later triangular solve costs $O(n^2)$.
- Explicit inverse about $2n^3$ flops; determinant and log-determinant via LU or Cholesky, $O(n^3)$.
- Symmetric eigendecomposition and SVD: $O(n^3)$ with larger constants; the thin SVD of an $m\times n$ matrix ($m\ge n$) costs $O(mn^2)$.
- Top-$k$ spectrum: power or Lanczos iterations, or randomised SVD, about $O(mnk)$ per pass for a few passes; they only need matrix–vector products, so sparse or implicit matrices (Hessians via Hessian–vector products) work.
- Structure helps: triangular $O(n^2)$, banded with bandwidth $b$ $O(nb^2)$, diagonal $O(n)$; conjugate gradients on an SPD system costs $O(\text{nnz})$ per iteration for about $\sqrt\kappa\log(1/\epsilon)$ iterations.
ML examples: attention scores $QK^\top$ cost $O(n^2d)$; exact GP regression needs one $O(n^3)$ Cholesky of the kernel matrix; PCA of $N\times d$ data costs $O(Nd^2)$ via the covariance or a thin SVD.

</details>

### Q50. How does Gaussian elimination with partial pivoting work, and how would you invert a matrix in place? `[deep]`

<details><summary>Answer</summary>

*Reported: Skild AI loop, "in-place matrix inversion; complexity" (candidate report on Glassdoor). It is also the follow-up to "how do you invert a matrix efficiently?" at Google DeepMind.*

Gaussian elimination factorises $PA = LU$ ($P$ a permutation, $L$ unit lower triangular, $U$ upper triangular) by eliminating the entries below each pivot; partial pivoting first swaps in the row with the largest absolute entry in the current column.
- Why pivot: a zero pivot stops the algorithm, and a tiny one creates huge multipliers that amplify rounding error. With partial pivoting every multiplier satisfies $\lvert l_{ij}\rvert\le1$; the element growth can be exponential in the worst case, but that is rare in practice, and the method is backward stable for practical purposes.
- Cost: about $\frac23n^3$ flops for the factorisation, then two $O(n^2)$ triangular solves per right-hand side.
- Gauss–Jordan in place: for each column $k$, pivot (swap rows and record the swap), scale the pivot row by $1/a_{kk}$, and eliminate column $k$ from every other row, storing the columns of the evolving inverse in the slots freed by the eliminated columns. It needs only $O(n)$ extra memory for the permutation record and about $2n^3$ flops. At the end, undo the recorded row swaps as column swaps in reverse order, because the loop has computed $(PA)^{-1} = A^{-1}P^{-1}$.
- Do you need the inverse at all? Rarely: for $A^{-1}b$ or $A^{-1}B$, factorise once and solve. For symmetric positive-definite matrices use Cholesky (no pivoting, half the cost).
- A pivot that is zero, or tiny relative to the matrix norm, means $A$ is singular to working precision.

</details>
