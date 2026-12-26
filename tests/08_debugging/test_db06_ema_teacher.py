import torch
import torch.nn as nn

from gymlib.loader import load_for

m = load_for(__file__)


def net(seed=0):
    torch.manual_seed(seed)
    return nn.Sequential(nn.Linear(4, 8), nn.BatchNorm1d(8), nn.ReLU(), nn.Linear(8, 3))


def snapshot(module):
    return [t.detach().clone() for t in module.parameters()], [b.clone() for b in module.buffers()]


def test_make_teacher_is_a_frozen_eval_copy():
    student = net()
    teacher = m.make_teacher(student)
    assert teacher is not student and not teacher.training
    for (n, pt), ps in zip(teacher.named_parameters(), student.parameters()):
        assert not pt.requires_grad, f"teacher parameter {n} requires grad"
        torch.testing.assert_close(pt, ps.detach())


def test_ema_update_parameters():
    student, teacher = nn.Linear(3, 2), nn.Linear(3, 2)
    with torch.no_grad():
        for p in student.parameters():
            p.fill_(1.0)
        for p in teacher.parameters():
            p.fill_(-1.0)
    m.ema_update(teacher, student, momentum=0.9)
    for n, p in teacher.named_parameters():
        want = torch.full_like(p, 0.9 * -1.0 + 0.1 * 1.0)  # -0.8
        torch.testing.assert_close(p.detach(), want, msg=f"{n}: momentum 0.9 keeps 90% of the teacher")


def test_ema_update_extremes():
    for momentum in (1.0, 0.0):
        student, teacher = net(0), net(1)
        s_params, _ = snapshot(student)
        t_params, _ = snapshot(teacher)
        m.ema_update(teacher, student, momentum=momentum)
        want = t_params if momentum == 1.0 else s_params
        for p, w in zip(teacher.parameters(), want):
            torch.testing.assert_close(p.detach(), w, msg=f"momentum={momentum}")
        for p, w in zip(student.parameters(), s_params):
            torch.testing.assert_close(p.detach(), w, msg="ema_update must not modify the student")


def test_ema_update_batchnorm_buffers():
    student = net(0)
    teacher = m.make_teacher(student)
    student.train()
    for i in range(5):  # give the student non-trivial running statistics
        student(torch.randn(16, 4) * (i + 1) + 2.0)
    s_bn, t_bn = student[1], teacher[1]
    t_mean, t_var = t_bn.running_mean.clone(), t_bn.running_var.clone()
    m.ema_update(teacher, student, momentum=0.75)
    torch.testing.assert_close(t_bn.running_mean, 0.75 * t_mean + 0.25 * s_bn.running_mean,
                               msg="running_mean must follow the EMA rule")
    torch.testing.assert_close(t_bn.running_var, 0.75 * t_var + 0.25 * s_bn.running_var,
                               msg="running_var must follow the EMA rule")
    assert t_bn.num_batches_tracked.item() == s_bn.num_batches_tracked.item() == 5, "integer buffers are copied"


def test_train_step_teacher_follows_the_updated_student():
    student = net(0)
    teacher = m.make_teacher(student)
    with torch.no_grad():  # make the teacher differ from the student
        for p in teacher.parameters():
            p.add_(0.5 * torch.randn_like(p))
    opt = torch.optim.SGD(student.parameters(), lr=0.5)
    x1, x2 = torch.randn(16, 4), torch.randn(16, 4)
    old_teacher, _ = snapshot(teacher)
    old_student, _ = snapshot(student)
    loss = m.train_step(student, teacher, opt, x1, x2, momentum=0.9)
    assert isinstance(loss, float) and loss > 0
    new_student, _ = snapshot(student)
    assert any(not torch.equal(a, b) for a, b in zip(old_student, new_student)), "the student did not move"
    for (n, p), t0, s1 in zip(teacher.named_parameters(), old_teacher, new_student):
        torch.testing.assert_close(p.detach(), 0.9 * t0 + 0.1 * s1, atol=1e-6, rtol=1e-5,
                                   msg=f"teacher {n} must be 0.9 * old teacher + 0.1 * UPDATED student")


def test_teacher_never_receives_gradients():
    student = net(0)
    teacher = m.make_teacher(student)
    opt = torch.optim.SGD(student.parameters(), lr=0.1)
    for _ in range(3):
        m.train_step(student, teacher, opt, torch.randn(8, 4), torch.randn(8, 4), momentum=0.99)
    for n, p in teacher.named_parameters():
        assert p.grad is None and not p.requires_grad, f"teacher parameter {n} has a gradient"


def test_teacher_stays_behind_the_student():
    torch.manual_seed(0)
    student = net(0)
    teacher = m.make_teacher(student)
    opt = torch.optim.SGD(student.parameters(), lr=0.5)
    start, _ = snapshot(student)
    for _ in range(10):
        m.train_step(student, teacher, opt, torch.randn(16, 4), torch.randn(16, 4), momentum=0.99)
    moved_s = sum((p.detach() - s).norm() ** 2 for p, s in zip(student.parameters(), start)) ** 0.5
    moved_t = sum((p.detach() - s).norm() ** 2 for p, s in zip(teacher.parameters(), start)) ** 0.5
    assert moved_t < 0.2 * moved_s, (
        f"with momentum 0.99 the teacher should move much less than the student over 10 steps: "
        f"teacher moved {moved_t:.4f}, student {moved_s:.4f}"
    )
