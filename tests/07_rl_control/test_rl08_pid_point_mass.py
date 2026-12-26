import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)


def overshoot(xs, setpoint, x0=0.0):
    """Peak beyond the setpoint, as a fraction of the step size."""
    return (xs.max() - setpoint) / (setpoint - x0)


def test_proportional_integral_derivative_terms():
    assert m.PID(2.0, 0.0, 0.0, dt=0.1)(1.0, 0.25) == pytest.approx(1.5), "P: kp * (setpoint - measurement)"

    pid = m.PID(0.0, 1.0, 0.0, dt=0.1)
    got = [pid(1.0, 0.0) for _ in range(3)]
    assert got == pytest.approx([0.1, 0.2, 0.3]), f"I: sum of ki * e * dt, expected [0.1, 0.2, 0.3], got {got}"

    pid = m.PID(0.0, 0.0, 1.0, dt=0.1)
    got = [pid(0.0, 0.0), pid(0.0, 0.2), pid(0.0, 0.2)]
    assert got == pytest.approx([0.0, -2.0, 0.0]), (
        f"D: -kd * (y_t - y_(t-1)) / dt, 0 on the first call; expected [0, -2, 0], got {got}"
    )


def test_no_derivative_kick_on_setpoint_change():
    pid = m.PID(0.0, 0.0, 1.0, dt=0.1)
    got = [pid(0.0, 0.0), pid(5.0, 0.0)]
    assert got == pytest.approx([0.0, 0.0]), (
        f"a setpoint jump with a constant measurement must not produce a D spike, got {got}: "
        "differentiate the measurement, not the error"
    )


def test_output_limits():
    pid = m.PID(10.0, 0.0, 0.0, dt=0.1, output_limits=(-1.0, 2.0))
    assert pid(1.0, 0.0) == pytest.approx(2.0) and pid(-1.0, 0.0) == pytest.approx(-1.0), "clip to [low, high]"
    pid = m.PID(10.0, 0.0, 0.0, dt=0.1, output_limits=(None, 2.0))
    assert pid(-5.0, 0.0) == pytest.approx(-50.0), "a None limit means unbounded on that side"


def test_integrator_clamping_example():
    pid = m.PID(0.0, 1.0, 0.0, dt=1.0, output_limits=(-1, 1))
    out = [pid(5, 0), pid(5, 0), pid(-5, 0)]
    assert out == pytest.approx([1, 1, -1]), f"anti-windup: the integral is clamped to [-1, 1]; got {out}"
    pid = m.PID(0.0, 1.0, 0.0, dt=1.0, output_limits=(-1, 1), anti_windup=False)
    out = [pid(5, 0), pid(5, 0), pid(-5, 0)]
    assert out == pytest.approx([1, 1, 1]), f"without anti-windup the integral winds up to 10 then 5; got {out}"


def test_reset_clears_state():
    pid = m.PID(1.0, 1.0, 1.0, dt=0.1)
    first = pid(1.0, 0.3)
    pid(1.0, 0.5)
    pid(1.0, 0.9)
    pid.reset()
    assert pid(1.0, 0.3) == pytest.approx(first), "after reset() the controller must behave like a fresh one"


def test_closed_loop_reaches_setpoint_with_bounded_overshoot():
    xs, _ = m.simulate(m.PID(16.0, 2.0, 8.0, dt=0.01), setpoint=1.0, steps=3000)
    assert abs(xs[-1] - 1.0) < 1e-2, f"final position {xs[-1]:.4f}, expected 1.0"
    assert overshoot(xs, 1.0) < 0.10, f"overshoot {overshoot(xs, 1.0):.1%} (expected < 10% with these gains)"


def test_integral_action_removes_steady_state_error():
    # constant disturbance force -2: PD settles at e = d / kp = 0.5 below the setpoint, PID removes it
    xs_pd, _ = m.simulate(m.PID(4.0, 0.0, 4.0, dt=0.01), 1.0, steps=2000, disturbance=-2.0)
    xs_pid, _ = m.simulate(m.PID(4.0, 1.0, 4.0, dt=0.01), 1.0, steps=2000, disturbance=-2.0)
    assert xs_pd[-1] == pytest.approx(0.5, abs=1e-3), f"PD under disturbance -2 should settle at 0.5, got {xs_pd[-1]:.4f}"
    assert abs(xs_pid[-1] - 1.0) < 2e-3, f"PID should remove the steady-state error, final {xs_pid[-1]:.4f}"


def test_anti_windup_reduces_overshoot_under_saturation():
    kw = dict(kp=4.0, ki=1.0, kd=4.0, dt=0.01, output_limits=(-1.0, 1.0))
    xs_aw, us_aw = m.simulate(m.PID(**kw, anti_windup=True), setpoint=5.0, steps=3000)
    xs_raw, _ = m.simulate(m.PID(**kw, anti_windup=False), setpoint=5.0, steps=3000)
    assert np.all(np.abs(us_aw) <= 1.0 + 1e-12), "the output must respect the limits"
    ov_aw, ov_raw = overshoot(xs_aw, 5.0), overshoot(xs_raw, 5.0)
    assert ov_raw > 0.5, f"sanity: without anti-windup the overshoot should be large, got {ov_raw:.1%}"
    assert ov_aw < 0.25, f"with anti-windup the overshoot should stay small, got {ov_aw:.1%} (vs {ov_raw:.1%} without)"
    assert abs(xs_aw[-1] - 5.0) < 1e-2, f"final position {xs_aw[-1]:.4f}, expected 5.0"
