import random
import time

from gymlib.loader import load_for

m = load_for(__file__)


def brute(work, turn):
    """The statement, word for word, on a plain list (slow: pop(0) shifts the line)."""
    line = [[job, minutes] for job, minutes in enumerate(work)]
    done = []
    while line:
        job, left = line.pop(0)
        if left <= turn:
            done.append(job)
        else:
            line.append([job, left - turn])
    return done


def check(work, turn):
    got = m.finish_order(list(work), turn)
    want = brute(work, turn)
    assert got == want, f"finish_order({work}, {turn}) returned {got!r}, expected {want!r}"


def test_examples():
    check([3, 1, 2], 2)
    check([4, 1, 6, 2], 2)
    check([5, 5], 5)
    check([7], 3)


def test_everything_fits_in_one_turn():
    # nobody goes back into the line, so the jobs finish in index order
    check([1, 2, 3], 3)
    check([2, 2, 2, 2], 10)


def test_a_job_may_need_many_turns():
    check([9, 1], 2)
    check([1, 9, 1], 1)
    check([10], 3)


def test_work_that_is_an_exact_multiple_of_the_turn():
    # a job with exactly `turn` minutes left finishes; it does not go round once more with 0 minutes
    check([4, 4], 2)
    check([6, 3, 9], 3)


def test_empty_and_single():
    check([], 3)
    check([1], 1)


def test_random_against_a_plain_list():
    rng = random.Random(8)
    for _ in range(300):
        work = [rng.randint(1, 9) for _ in range(rng.randint(0, 8))]
        check(work, rng.randint(1, 4))


def test_large_input_needs_a_cheap_front():
    rng = random.Random(9)
    n, turn = 200_000, 5
    work = [rng.randint(1, 3 * turn) for _ in range(n)]
    start = time.perf_counter()
    got = m.finish_order(list(work), turn)
    elapsed = time.perf_counter() - start
    # job i finishes in round ceil(work[i] / turn); within a round the jobs finish in index order
    want = sorted(range(n), key=lambda i: (-(-work[i] // turn), i))
    assert got == want, (
        f"wrong order for {n} jobs: the first jobs to finish should be {want[:5]}, got "
        f"{got[:5] if isinstance(got, list) else got!r}"
    )
    assert elapsed < 1.0, (
        f"finish_order took {elapsed:.2f} s for {n} jobs, expected well under a second: "
        "is the front job taken with pop(0) on a list? That shifts the whole line on every turn"
    )
