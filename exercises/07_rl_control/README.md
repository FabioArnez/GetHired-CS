# Track 07 · RL, control & robotics

The RL, control and robot-learning pieces that robotics research-engineer loops expect you to write from memory:
returns and GAE, dynamic programming, Q-learning, policy-gradient and PPO losses, DQN plumbing, SAC's squashed
Gaussian, PID, Kalman filtering, LQR, rotations and frames, and behaviour cloning with action chunks.

These questions rarely need a big model or a GPU. What interviewers check is whether your implementation handles the
details that break real systems: episode boundaries, stop-gradients, terminal versus truncated states, covariance
symmetry, frame conventions, padding masks. They also check whether you can connect the pieces: LQR is value
iteration, the Kalman filter is Bayes' rule, and SAC's actor is a reparameterised change of variables.

Conventions for the whole track:

- Rollouts are **time-major**: `(T,)` for one environment and `(T, N)` for N parallel environments.
- **`dones[t] = 1` means the episode ended with the transition at step t.** Do not bootstrap across it. Row t+1
  starts a new episode (rl01, rl03, rl12). A time-limit cut is *not* terminal (see the pitfalls below).
- Returns, tabular, control and geometry exercises (rl01-rl03, rl08-rl11) and the replay buffer use NumPy. Losses
  and policies use PyTorch.
- Quaternions are `(w, x, y, z)` (scalar first, Hamilton product). Rotation matrices act on column vectors.
  Transforms compose as `T_a_c = T_a_b @ T_b_c`.
- Randomness comes from an explicit `np.random.Generator` or `torch.Generator` passed as an argument, so runs are
  reproducible and the tests are exact.

## MDPs and Bellman equations

An MDP is `(S, A, P, R, gamma)`: the transition kernel is `P(s' | s, a)`, the reward is `R(s, a)` and the discount is
`gamma in [0, 1)`. A policy is `pi(a | s)`. The return is `G_t = sum_k gamma^k r_{t+k}`.

```
V^pi(s)   = E_pi[ G_t | s_t = s ]                 Q^pi(s, a) = E_pi[ G_t | s_t = s, a_t = a ]
V^pi(s)   = sum_a pi(a|s) [ R(s,a) + gamma sum_s' P(s'|s,a) V^pi(s') ]          (expectation equation)
V*(s)     = max_a [ R(s,a) + gamma sum_s' P(s'|s,a) V*(s') ]                   (optimality equation)
Q*(s, a)  = R(s,a) + gamma E_s'[ max_a' Q*(s', a') ]
A^pi(s,a) = Q^pi(s,a) - V^pi(s)                                                  (advantage)
```

- The expectation equation is **linear** in `V^pi`. You can solve it exactly with `(I - gamma P_pi)^{-1} R_pi`
  (policy evaluation, rl02).
- The optimality operator is a **gamma-contraction** in the sup norm. Value iteration converges geometrically, and
  policy iteration terminates in finitely many steps (rl02).
- Every model-free method replaces the expectation over `s'` with samples. TD(0) and Q-learning do it for one step
  (rl03). Monte Carlo uses the full return. GAE interpolates between the two (rl01).

## The map of methods

| | Learns | On/off-policy | Action space | Examples |
|---|---|---|---|---|
| Value-based | `Q(s, a)`; act greedily | off-policy | discrete (the max must be cheap) | Q-learning (rl03), DQN (rl06) |
| Policy gradient | `pi_theta` directly | on-policy | any | REINFORCE (rl04) |
| Actor-critic, on-policy | `pi_theta` + `V_phi` baseline | on-policy | any | A2C, PPO (rl05) |
| Actor-critic, off-policy | `pi_theta` + `Q_phi` | off-policy | continuous | DDPG, TD3, SAC (rl07) |
| Model-based | a dynamics model, then plan or train in imagination | usually off-policy | any | PETS, Dreamer, TD-MPC, MPC |

**On- vs off-policy.** On-policy methods need data from the *current* policy. PPO reuses a rollout for a few epochs,
and only because its clipped ratio keeps the policy close to the one that collected it. Off-policy methods learn
from data collected by any behaviour policy, for example a replay buffer or demonstrations. The Q-learning target
`max_a' Q(s', a')` evaluates the greedy policy whatever the behaviour was. SARSA's `Q(s', a'_taken)` evaluates the
behaviour policy itself, which is why it learns the safer path on the cliff (rl03 Notes).

**The policy-gradient theorem in one line:**
`grad_theta J = E_{s ~ d^pi, a ~ pi}[ grad_theta log pi_theta(a | s) * A^pi(s, a) ]`.
You can replace `A` with `Q`, with `G_t - b(s)` or with a GAE estimate. Subtracting any action-independent baseline
`b(s)` leaves the gradient unbiased because `E_a[grad log pi] = 0`, and it lowers the variance (rl04).

**Advantage estimation (rl01).** `delta_t = r_t + gamma V(s_{t+1}) - V(s_t)` is the one-step TD error.
`A^GAE = sum_k (gamma lambda)^k delta_{t+k}`. With `lambda = 0` you get the TD error: low variance, biased by errors
in V. With `lambda = 1` you get the Monte Carlo advantage `G_t - V(s_t)`: unbiased, high variance. PPO defaults are
`gamma = 0.99` and `lambda = 0.95`. The critic regresses on `returns = A + V`.

### Three algorithms in one paragraph each

**DQN** (Mnih et al., 2015). Q-learning with a neural network. Three additions make it stable. A replay buffer
decorrelates samples and reuses data. A target network, synced every C steps or Polyak-averaged, holds the regression
target still. A Huber loss caps the gradient from large TD errors. Double DQN chooses `a*` with the online network
and evaluates it with the target network, which removes most of the overestimation bias of `max`. It only handles
discrete actions, because acting requires `argmax_a`. Pieces: rl06.

**PPO** (Schulman et al., 2017). An on-policy actor-critic. Collect a rollout with `pi_old`, compute GAE, then run K
epochs of minibatch SGD on `-min(r A, clip(r, 1 - eps, 1 + eps) A)` with `r = pi / pi_old`, plus a value loss and an
entropy bonus. The clip is a cheap first-order stand-in for TRPO's KL trust region. It is the default for massively
parallel simulation (locomotion, drone racing) and for RLHF. Watch the clip fraction and the approximate KL
(rl05).

**SAC** (Haarnoja et al., 2018). An off-policy actor-critic with a maximum-entropy objective
`E[sum r + alpha H(pi(. | s))]`. It uses twin Q-networks, takes their min against overestimation (as TD3 does), and
keeps Polyak target networks. The actor is a tanh-squashed Gaussian trained through the reparameterisation trick,
and the temperature `alpha` is tuned automatically towards a target entropy. It is sample efficient, which matters
when the data comes from a real robot. The actor's log-density with its tanh Jacobian is rl07.

## Model-based RL and MPC

Learn or derive a dynamics model `s' = f(s, a)` and use it for one of three things:

- **Planning at every step (MPC).** Optimise an action sequence over a horizon H from the current state, execute the
  first action (or a few), and re-plan. With linear dynamics and quadratic cost, the optimisation has a closed form
  (LQR, rl10). iLQR/DDP linearise around a trajectory and iterate. Sampling-based MPC (random shooting, **CEM**,
  **MPPI**) works with any learned model and any cost. See `wm11` (CEM planner in latent space) in track 05, which is
  the planner used by latent world models such as PlaNet, TD-MPC and JEPA-style models.
- **Training in imagination.** Dyna, MBPO and Dreamer roll the model out to generate synthetic experience for a
  model-free learner.
- **Value expansion.** Use short model rollouts to form better targets.

The central difficulty is **model exploitation**: the optimiser finds actions where the model is wrong and
optimistic. The usual fixes are ensembles and uncertainty penalties (PETS, MOPO), short horizons and re-planning.
Your uncertainty-estimation background is directly relevant here.

## Classical control and estimation

- **PID** (rl08): `u = kp e + ki integral(e) + kd de/dt`. In practice you add anti-windup (clamp or stop the
  integrator while the actuator saturates), derivative on measurement (no kick on setpoint jumps) and a low-pass
  filter on D. PX4 runs cascaded P/PID loops: position, then velocity, then attitude, then body rate.
- **LQR** (rl10): for `x' = A x + B u` with cost `sum x^T Q x + u^T R u`, the value function is `x^T P x` and the
  optimal control is `u = -K x`. The backward Riccati recursion is exactly value iteration restricted to quadratics.
- **Kalman filter** (rl09): the exact Bayesian filter for linear-Gaussian systems. Predict pushes the belief through
  the dynamics (`P <- F P F^T + Q`). Update applies Bayes' rule with the gain `K = P H^T S^-1`. The **EKF**
  linearises nonlinear models with Jacobians (PX4's EKF2). The **UKF** propagates sigma points instead.
- **LQG / separation principle**: for linear-Gaussian systems with quadratic cost, the optimal controller is a
  Kalman filter feeding an LQR gain. The two Riccati recursions are duals of each other.
- **Rigid-body transforms** (rl11): SO(3) as rotation matrices or unit quaternions (with double cover `q ~ -q`),
  SE(3) as 4x4 homogeneous transforms, and axis-angle as the exponential map (Rodrigues). Always state your
  conventions: w-first or w-last, active or passive, which frame maps to which.

## Imitation learning and sim-to-real

- **Behaviour cloning** is supervised learning on expert `(o, a)` pairs. Its failure mode is *compounding error*:
  small mistakes take the robot to states the expert never visited. Naive BC's regret grows with `T^2`. **DAgger**
  fixes this by querying the expert on the learner's own states.
- **Action chunking** (ACT; rl12) predicts H future actions per observation. The policy makes H times fewer
  decisions, commits to one mode of a multimodal demonstration, and smooths execution with temporal ensembling over
  overlapping chunks. You need padding masks at episode ends.
- **Diffusion Policy** models `p(action chunk | obs)` with a denoising diffusion model, which captures multimodal
  demonstrations. It executes part of each predicted chunk (receding horizon). Flow matching is the faster cousin
  used by pi0.
- **VLA models** start from a pretrained vision-language model and output actions. RT-2 and OpenVLA emit discretised
  action tokens. OpenVLA-OFT and pi0 predict continuous action chunks (L1 regression, or a flow-matching action
  expert). They are pretrained on large cross-embodiment datasets such as Open X-Embodiment and fine-tuned per robot.
- **Sim-to-real**: domain randomisation (dynamics, visuals, latency, sensor noise); system identification and learned
  actuator models; teacher-student distillation from a privileged-observation policy to one that sees only onboard
  sensors; adaptation modules (RMA). Agile drone flight and legged locomotion are the canonical successes: policies
  trained with PPO in simulation, sometimes with residual models fitted on a little real data, then deployed on
  hardware.

## Pitfalls that come up again and again

| Pitfall | Symptom | Fix |
|---|---|---|
| Bootstrapping across `done` | value leaks between episodes, returns too large | multiply by `(1 - done)` in both the bootstrap and the GAE carry (rl01) |
| Treating time-limit truncation as terminal | value underestimated near the time limit | bootstrap from `V(s_final)` when truncated (`terminated` vs `truncated`) |
| No stop-gradient on the baseline / old log-probs / targets | critic trained by the actor loss, unstable updates | `.detach()` (rl04, rl05, rl06) |
| Wrong sign on the policy loss or the entropy bonus | the policy gets worse, entropy collapses | loss = `-(A * log pi).mean() - c * H` |
| `q[:, actions]` instead of `gather` | a `(B, B)` matrix, silently wrong loss | `q.gather(1, a[:, None]).squeeze(1)` (rl06) |
| Sampling unfilled replay slots | training on zeros early on | sample `rng.integers(0, size)` (rl06) |
| Missing the tanh Jacobian, or `log(1 - tanh^2)` | the policy saturates at the bounds, `-inf` log-probs | `2 (log 2 - u - softplus(-2u))` (rl07) |
| `(I - K H) P` covariance update | P loses symmetry or PSD, filter diverges | Joseph form, symmetrise (rl09) |
| `u = +K x` or `P[t]` instead of `P[t+1]` | unstable closed loop, wrong cost-to-go | check the spectral radius of `A - B K` (rl10) |
| w-first vs w-last quaternions, `R` vs `R^T` | rotations off by a transpose or a frame | write the convention next to the code (rl11) |
| Chunks crossing episode boundaries | the model learns to "teleport" at episode ends | episode ids + padding mask (rl12) |

## Exercises

Difficulty and target times are in `python gym.py list 07`.

| ID | Title | What it trains |
|---|---|---|
| rl01 | Discounted Returns and GAE | Backward recursions, the `dones` convention, lambda between TD and Monte Carlo, vectorising over envs |
| rl02 | Value Iteration and Policy Iteration | Bellman backups as array ops, exact policy evaluation, contraction, tie-safe policy iteration |
| rl03 | Tabular Q-Learning on a Gridworld | Epsilon-greedy with random ties, terminal vs time-limit bootstrapping, Q-learning vs SARSA on the cliff |
| rl04 | REINFORCE with a Baseline | The score-function surrogate loss, stop-gradient on the baseline, advantage normalisation, a contextual bandit |
| rl05 | PPO Clipped Objective | Log-space ratios, where the clip zeroes the gradient, value and entropy terms, clip fraction and approx-KL |
| rl06 | DQN Pieces: Replay Buffer and Double-DQN Targets | Ring buffer on preallocated arrays, double-DQN targets, Huber loss, `gather`, target networks |
| rl07 | Tanh-Squashed Gaussian Policy | Reparameterised sampling, the stable tanh log-Jacobian, action rescaling, SAC's actor |
| rl08 | PID Control of a Point Mass | P/I/D terms, derivative on measurement, integrator anti-windup, steady-state error under disturbance |
| rl09 | Kalman Filter for Constant-Velocity Tracking | Predict/update, the CV model and its Q, Joseph form, steady-state gain, filtering as exact Bayes |
| rl10 | LQR via the Riccati Recursion | Deriving and coding the backward pass, DARE, closed-loop stability, cost-to-go checks |
| rl11 | Rotations: Quaternions, Rotation Matrices, Homogeneous Transforms | Conversions (with Shepperd's robust branch), Hamilton product, Rodrigues, SE(3) inverse and composition |
| rl12 | Behaviour Cloning with Action Chunking | Chunk windows with padding masks, masked L1, ACT temporal ensembling, fitting a chunked policy |
| rl13 | Planar Arm: Forward Kinematics, Jacobian and Inverse Kinematics | FK chains, the analytic Jacobian, damped least-squares IK near singularities |
| rl14 | Extended Kalman Filter for a Mobile Robot | Nonlinear motion and range-bearing models, their Jacobians, angle wrapping, consistency |
| rl15 | A Flow-Matching Action Head | Conditional flow matching for action chunks, Euler sampling, why regression averages the modes |
| rl16 | Pinhole Cameras: Projection and Triangulation | Intrinsics/extrinsics, homogeneous coordinates, DLT triangulation, reprojection error |

**Suggested order.** RL core: rl01 → rl04 → rl05, then rl02 → rl03 → rl06 → rl07. Control and estimation:
rl08 → rl09 → rl10 → rl11. Imitation: rl12 (after rl01 for the `dones` convention).

- For roles centred on RL and control (continuous control, autonomy), prioritise rl05, rl07, rl10, rl09 and rl11.
- For manipulation and VLA roles, prioritise rl12, rl11, rl07 and rl05, and pair them with track 05 (world models
  and the CEM planner).

**Mock round.** From an empty file and in 30 minutes, write GAE plus the PPO loss (rl01 + rl05). Narrate the
`dones` convention and say where the gradient is zero. Then derive the LQR gain on the whiteboard in 10 minutes,
without notes.
