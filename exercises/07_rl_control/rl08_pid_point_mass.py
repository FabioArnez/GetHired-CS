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
        # TODO: store the gains, dt, the limits (None = unbounded) and anti_windup; then self.reset()
        raise NotImplementedError

    def reset(self) -> None:
        # TODO: your code here
        raise NotImplementedError

    def __call__(self, setpoint: float, measurement: float) -> float:
        # TODO: your code here
        raise NotImplementedError
