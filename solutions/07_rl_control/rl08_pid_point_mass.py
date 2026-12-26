"""rl08 · PID Control of a Point Mass  (easy · 20 min)

Skills: discrete-time control loops, integrator windup, derivative kick     Similar: every controls screen
Why it matters: PID loops run inside every drone flight controller (PX4's rate and attitude loops)
and most robot joints. A robotics interviewer expects you to write one in a few minutes and to know
the two classic practical fixes: anti-windup and derivative on measurement.

Problem
-------
Implement `PID(kp, ki, kd, dt, output_limits=(None, None), anti_windup=True)`, a discrete PID
controller called once per time step as `u = pid(setpoint, measurement)`:

    e_t = setpoint - measurement_t
    P_t = kp * e_t
    I_t = I_{t-1} + ki * e_t * dt           (store the integral term in output units)
    D_t = -kd * (measurement_t - measurement_{t-1}) / dt      (0 on the first call after reset)
    u_t = clip(P_t + I_t + D_t, low, high)                    (a limit of None means unbounded)

* Derivative on measurement: differentiate -measurement, not the error, so a setpoint jump does
  not produce a huge spike ("derivative kick"). For a constant setpoint the two are identical.
* Anti-windup by clamping the integrator: when `anti_windup` is True, clamp the integral term I_t
  to [low, high] right after updating it, so it can never store more "push" than the actuator can
  deliver. When False, the integral is never clamped (only the output is).
* `reset()` clears the integral and the stored previous measurement.

The plant for the tests is `simulate(...)` (given): a 1-D point mass (double integrator)
x'' = (u + disturbance) / mass, integrated with semi-implicit Euler at the same dt.

Examples
--------
    pid = PID(kp=2.0, ki=0.0, kd=0.0, dt=0.1);  pid(1.0, 0.25)          -> 1.5
    pid = PID(0.0, 1.0, 0.0, dt=0.1);  pid(1.0, 0.0); pid(1.0, 0.0)     -> 0.1, then 0.2
    pid = PID(0.0, 0.0, 1.0, dt=0.1);  pid(0.0, 0.0); pid(5.0, 0.0)     -> 0.0, 0.0  (no kick)
    pid = PID(0.0, 0.0, 1.0, dt=0.1);  pid(0.0, 0.0); pid(0.0, 0.2)     -> 0.0, -2.0
    pid = PID(0.0, 1.0, 0.0, dt=1.0, output_limits=(-1, 1))
    pid(5, 0); pid(5, 0); pid(-5, 0)   -> 1, 1, -1    (integral 5 -> 1, 1 + 5 -> 1, 1 - 5 -> -1)
    same with anti_windup=False        -> 1, 1, 1     (integral 5, 10, 5: still pushing the wrong way)

Aim for
-------
O(1) per call. Be ready to say what each gain does to rise time, overshoot and steady-state error.
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Keep two pieces of state: self.integral (in output units) and self.prev_measurement (None after "
    "reset). The derivative term is 0 when prev_measurement is None.",
    "Store the limits as floats with -inf / +inf for None; then np.clip(value, low, high) handles every case.",
    "Order of a call: e, P, D (update prev_measurement), integral += ki * e * dt, clamp the integral if "
    "anti_windup, u = clip(P + integral + D).",
]
# <<< HIDE


def simulate(
    controller,
    setpoint: float,
    steps: int = 1000,
    dt: float = 0.01,
    x0: float = 0.0,
    v0: float = 0.0,
    mass: float = 1.0,
    disturbance: float = 0.0,
) -> tuple[np.ndarray, np.ndarray]:
    """Closed loop with a point mass: returns (positions (steps,), controls (steps,))."""
    x, v = x0, v0
    xs, us = np.empty(steps), np.empty(steps)
    for t in range(steps):
        u = controller(setpoint, x)
        v += (u + disturbance) / mass * dt  # semi-implicit Euler: velocity first,
        x += v * dt  # then position with the new velocity
        xs[t], us[t] = x, u
    return xs, us


class PID:
    def __init__(
        self,
        kp: float,
        ki: float,
        kd: float,
        dt: float,
        output_limits: tuple[float | None, float | None] = (None, None),
        anti_windup: bool = True,
    ):
        # >>> SOLUTION
        self.kp, self.ki, self.kd, self.dt = kp, ki, kd, dt
        low, high = output_limits
        self.low = -np.inf if low is None else low
        self.high = np.inf if high is None else high
        self.anti_windup = anti_windup
        self.reset()
        # === STUB
        # # TODO: store the gains, dt, the limits (None = unbounded) and anti_windup; then self.reset()
        # raise NotImplementedError
        # <<< SOLUTION

    def reset(self) -> None:
        # >>> SOLUTION
        self.integral = 0.0
        self.prev_measurement = None
        # <<< SOLUTION

    def __call__(self, setpoint: float, measurement: float) -> float:
        # >>> SOLUTION
        e = setpoint - measurement
        p = self.kp * e
        # derivative on measurement: d(-y)/dt, so setpoint jumps do not kick the output
        d = 0.0 if self.prev_measurement is None else -self.kd * (measurement - self.prev_measurement) / self.dt
        self.prev_measurement = measurement

        self.integral += self.ki * e * self.dt
        if self.anti_windup:  # the integrator may not store more than the actuator can deliver
            self.integral = float(np.clip(self.integral, self.low, self.high))
        return float(np.clip(p + self.integral + d, self.low, self.high))
        # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * What each gain does (say this out loud): P reacts to the present error (faster rise, but alone
#   leaves a steady-state error against a constant disturbance: e_ss = d / kp here); I removes that
#   steady-state error by accumulating the past (too much -> overshoot, oscillation); D damps using
#   the rate of change (reduces overshoot, amplifies sensor noise -> low-pass filter the derivative).
# * For the double integrator x'' = u, PD gives the closed loop s^2 + kd s + kp: natural frequency
#   sqrt(kp), damping ratio kd / (2 sqrt(kp)). Adding I gives s^3 + kd s^2 + kp s + ki, stable iff
#   kd * kp > ki (Routh-Hurwitz).
# * Windup: while the actuator is saturated, the plant responds slower than the controller assumes,
#   so the integral keeps growing; after the error changes sign it takes a long time to unwind, which
#   causes large overshoot. Fixes: clamping the integral term (this solution, as in Beauregard's
#   "Improving the Beginner's PID"); conditional integration (stop integrating while the output is
#   saturated AND the error pushes further into saturation: MATLAB's "clamping" option); or
#   back-calculation (feed u_sat - u_raw back into the integrator with gain 1/Tt). Conditional
#   integration usually gives less overshoot than integral clamping when P alone saturates the output.
# * Storing ki * integral(e) instead of integral(e) makes online gain changes bumpless.
# * Pitfalls: derivative kick from differentiating the error; dividing by dt on the first call with
#   no previous measurement; forgetting to clip; integrating with the wrong sign of e.
# * Drone context: PX4 runs cascaded loops (position -> velocity -> attitude -> body rate), each a
#   (P)ID, the inner loops faster. Follow-ups: feed-forward terms, gain scheduling, why cascades work
#   (time-scale separation), and when to move to LQR/MPC (rl10) for coupled multi-input systems.
# <<< HIDE
