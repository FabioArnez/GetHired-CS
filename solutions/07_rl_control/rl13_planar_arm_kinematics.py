"""rl13 · Planar Arm: Forward Kinematics, Jacobian and Inverse Kinematics  (medium · 35 min)

Skills: kinematic chains as prefix sums, analytic Jacobians, damped least squares IK     Similar: Buss (2004) IK survey
Why it matters: kinematics is the first topic listed in the robotics quiz reported for Google DeepMind
robotics research-engineer loops (Glassdoor).
Expect "derive the Jacobian", "what happens at a singularity?" and "why damping?". Damped least squares
is ridge regression / Levenberg-Marquardt on the linearised problem, so the ML intuition carries over.

Problem
-------
A planar serial arm has n revolute joints and its base at the origin. Joint angles q (n,) are in
radians, each measured RELATIVE to the previous link (q[0] from the world x-axis), counter-clockwise
positive. Link lengths L (n,) are positive. Link i therefore points at the absolute angle
theta_i = q[0] + ... + q[i]. Inputs may be lists or arrays; use NumPy only.

1. `forward_kinematics(q, L) -> (joints, pose)`
   * joints (n+1, 2): joints[0] = (0, 0) is the base, joints[i+1] = joints[i] + L[i] (cos theta_i,
     sin theta_i), and joints[n] is the end effector ("tip").
   * pose (3,): (x, y, phi) with (x, y) = joints[n] and phi = theta_{n-1} = sum(q), the absolute
     angle of the last link (any value equal modulo 2 pi is accepted).
2. `jacobian(q, L) -> J (2, n)`: the analytic position Jacobian, J[:, j] = d(x, y) / d q[j].
   No finite differences (the tests compare against them).
3. `ik_damped_least_squares(target, q0, L, lam=0.1, iters=500, tol=1e-9, max_err=None) -> q (n,)`:
   start from a COPY of q0 (do not modify the caller's array) and repeat at most `iters` times:
       e = target - (x, y)(q)                        position error, shape (2,)
       if ||e|| < tol: stop
       if max_err is not None and ||e|| > max_err: e = e * max_err / ||e||      (clamp the error)
       dq = J^T (J J^T + lam^2 I)^{-1} e             damped least squares, J = jacobian(q, L)
       q = q + dq                                    (no extra step size, no angle wrapping needed)
   Return the final q. The loop must never produce NaN or blow up, including at singular
   configurations (arm fully stretched or folded) and for targets the arm cannot reach.

Examples
--------
    forward_kinematics([0, 0], [1, 1])          -> joints [[0, 0], [1, 0], [2, 0]],  pose (2, 0, 0)
    forward_kinematics([pi/2, pi/2], [2, 1])    -> joints [[0, 0], [0, 2], [-1, 2]], pose (-1, 2, pi)
    jacobian([0, 0], [1, 1])                    -> [[0, 0], [2, 1]]   (rank 1: nothing moves the tip along x)
    jacobian([0, pi/2], [1, 1])                 -> [[-1, -1], [1, 0]]
    q = ik_damped_least_squares([1.2, 0.3], [0, 0], [1, 1])
    forward_kinematics(q, [1, 1])[1][:2]        -> [1.2, 0.3]   (up to ~1e-9, from a singular start)

Shapes
------
    q, L (n,)   joints (n+1, 2)   pose (3,)   J (2, n)   target (2,)   n >= 1

Aim for
-------
O(n) FK and Jacobian with np.cumsum (no Python loop over links), np.linalg.solve on the 2 x 2 system
(never an explicit inverse). Be ready to explain what lam does at a singularity and how to pick it.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Absolute link angles are a prefix sum: theta = np.cumsum(q). Link i is the vector "
    "L_i (cos theta_i, sin theta_i); joint positions are the prefix sums of those vectors, with the "
    "origin prepended. Check yourself on forward_kinematics([pi/2, pi/2], [2, 1]).",
    "Turning joint j rigidly swings everything beyond it about joints[j], so the tip moves with velocity "
    "z x r, where r = p_tip - joints[j]: the column is (-r_y, r_x). Equivalently "
    "J[:, j] = sum_{i >= j} L_i (-sin theta_i, cos theta_i), a reversed cumulative sum.",
    "IK loop: q = np.array(q0, dtype=float) (a copy); e = target - tip; stop if np.linalg.norm(e) < tol; "
    "clamp e if max_err is set; J = jacobian(q, L); "
    "dq = J.T @ np.linalg.solve(J @ J.T + lam**2 * np.eye(2), e); q = q + dq.",
]
# <<< HIDE


def forward_kinematics(q, L) -> tuple[np.ndarray, np.ndarray]:
    # >>> SOLUTION
    q = np.asarray(q, dtype=float)
    L = np.asarray(L, dtype=float)
    theta = np.cumsum(q)  # relative joint angles -> absolute link angles
    links = L[:, None] * np.stack([np.cos(theta), np.sin(theta)], axis=1)  # (n, 2) link vectors
    joints = np.vstack([np.zeros((1, 2)), np.cumsum(links, axis=0)])  # (n+1, 2), base first
    pose = np.array([joints[-1, 0], joints[-1, 1], theta[-1]])
    return joints, pose
    # <<< SOLUTION


def jacobian(q, L) -> np.ndarray:
    # >>> SOLUTION
    joints, _ = forward_kinematics(q, L)
    r = joints[-1] - joints[:-1]  # (n, 2): from each joint to the tip
    # a revolute joint about z moves the tip with velocity z x r = (-r_y, r_x) per unit dq_j
    return np.stack([-r[:, 1], r[:, 0]])  # (2, n)
    # <<< SOLUTION


def ik_damped_least_squares(
    target,
    q0,
    L,
    lam: float = 0.1,
    iters: int = 500,
    tol: float = 1e-9,
    max_err: float | None = None,
) -> np.ndarray:
    # >>> SOLUTION
    target = np.asarray(target, dtype=float)
    q = np.array(q0, dtype=float)  # np.array copies: never update the caller's q0 in place
    eye = np.eye(2)
    for _ in range(iters):
        _, pose = forward_kinematics(q, L)
        e = target - pose[:2]
        err = np.linalg.norm(e)
        if err < tol:
            break
        if max_err is not None and err > max_err:
            e = e * (max_err / err)  # only trust the linearisation over a short distance
        J = jacobian(q, L)
        # ridge-regularised Gauss-Newton step; J J^T + lam^2 I is 2 x 2 and positive definite for lam > 0,
        # so the solve never fails, even where J is rank-deficient
        q = q + J.T @ np.linalg.solve(J @ J.T + lam**2 * eye, e)
    return q
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Complexity: FK and J are O(n) with prefix sums (a double loop for J is O(n^2)). One IK iteration is
#   O(n) plus a 2 x 2 solve. By the push-through identity J^T (J J^T + lam^2 I)^{-1} = (J^T J + lam^2 I)^{-1} J^T,
#   so you may solve the n x n system instead; the m x m form (m = task dimension, here 2) is cheaper
#   whenever n > m.
# * What DLS is: dq = argmin ||J dq - e||^2 + lam^2 ||dq||^2, i.e. ridge regression on the linearised
#   problem, i.e. one Levenberg-Marquardt step on 1/2 ||target - f(q)||^2. lam -> 0 gives Gauss-Newton,
#   the pseudo-inverse step J^+ e; lam -> infinity gives J^T e / lam^2, the "Jacobian transpose" method,
#   which is plain gradient descent (the gradient of 1/2 ||e||^2 w.r.t. q is -J^T e).
# * Singularities are configurations where J loses rank. For 2 links det J = L1 L2 sin q2, zero when the
#   arm is stretched or folded, i.e. on the outer or inner boundary of the workspace. Write
#   J = sum_i sigma_i u_i v_i^T. The pseudo-inverse applies gain 1 / sigma_i along u_i, which explodes as
#   sigma_i -> 0: near a singularity a tiny task error demands huge joint velocities. DLS applies
#   sigma_i / (sigma_i^2 + lam^2) <= 1 / (2 lam), so ||dq|| <= ||e|| / (2 lam) everywhere. The price is a
#   small tracking error near singularities and linear convergence, with the error shrinking by
#   lam^2 / (sigma_i^2 + lam^2) per step along u_i.
# * Choosing lam: fixed and small (1-10 % of the arm length) is common. Adaptive schemes grow lam only
#   when the manipulability sqrt(det(J J^T)) (Yoshikawa) or sigma_min drops below a threshold
#   (DLS: Wampler 1986, Nakamura & Hanafusa 1986). LM-style: increase lam when a step raises the error,
#   decrease it when the step is accepted.
# * Why clamp e (Buss 2004 survey): the linearisation is only valid nearby. With a large e and small
#   lam, pure DLS takes big, wrong steps; for an unreachable target it jitters around the stretched pose
#   instead of settling. Clamping ||e|| keeps steps short, and unreachable targets then converge to the
#   least-squares pose: the arm pointing straight at the target.
# * A trap worth knowing: starting exactly singular with a purely radial error (q0 = 0, target on the
#   x-axis) gives J^T e = 0, so the transpose, pseudo-inverse and DLS steps are all zero. It is a saddle of
#   the error. Fixes: start from a non-singular "home" pose, perturb q0, or restart.
# * Redundancy: with n > 2 joints and a 2-D position task the solutions form a self-motion manifold.
#   dq = J^+ e + (I - J^+ J) z adds any joint motion z projected onto the null space of J, which leaves
#   the tip still to first order. Choose z = -k grad h(q) to optimise a secondary objective: distance to
#   joint limits, manipulability, obstacle clearance. Without z, DLS takes the (damped) minimum-norm
#   step, so the solution found depends on q0. Task-priority frameworks (Siciliano & Slotine 1991) stack
#   several tasks this way.
# * Orientation: phi = sum(q), so its Jacobian row is [1, 1, ..., 1]; stack it under J to track a full
#   (x, y, phi) pose. Wrap the angle error to (-pi, pi] and weight position against orientation, since
#   their units differ.
# * 3-D generalisation: each link is a homogeneous transform (see rl11). With Denavit-Hartenberg
#   parameters (theta_i, d_i, a_i, alpha_i), A_i = Rot_z(theta_i) Trans_z(d_i) Trans_x(a_i) Rot_x(alpha_i)
#   and T_0n = A_1 ... A_n. The geometric Jacobian of a revolute joint is the 6-vector
#   [z_i x (p_tip - p_i); z_i] (linear velocity; angular velocity); a prismatic joint gives [z_i; 0]. In
#   the plane every z_i = (0, 0, 1), which is exactly the z x r column used above. Modern texts and
#   libraries (Lynch & Park, "Modern Robotics") use the product of exponentials instead of DH.
# * Analytic IK exists for 2 links (law of cosines: cos q2 = (x^2 + y^2 - L1^2 - L2^2) / (2 L1 L2),
#   two branches, elbow up / elbow down) and for 6-DoF arms with a spherical wrist (Pieper). Numerical
#   IK like this is the general fallback. Why IK is harder than FK: FK is one closed form, while IK can
#   have zero, finitely many or infinitely many solutions.
# * Duality follow-up: p_dot = J(q) q_dot maps joint velocities to tip velocity, and by virtual work
#   tau = J^T F maps a tip force to joint torques. That is the basis of impedance and operational-space
#   control, and of estimating contact forces from joint torques.
# * How to test a Jacobian: central differences (f(q + h e_j) - f(q - h e_j)) / 2h have O(h^2) error;
#   h ~ 1e-6 gives agreement to ~1e-9 in float64.
# * Pitfalls: treating q as absolute angles (no cumsum); summing i <= j instead of i >= j in J;
#   e = tip - target (wrong sign, so the iteration walks away); lam instead of lam^2; q = q0 then
#   q += dq (mutates the caller's array); np.linalg.inv(J @ J.T) with lam = 0 (singular matrix).
# * Related: rl11 (rotations and homogeneous transforms), rl10 (LQR), rl08 (PID), rl09 (Kalman filter).
# <<< HIDE
