import random

from gymlib.loader import load_for

m = load_for(__file__)


def brute(books, width):
    """Try every way to cut the row of books into shelves."""
    n = len(books)
    if n == 0:
        return 0
    best = None
    for mask in range(1 << (n - 1)):  # bit i set: a new shelf starts after book i
        total, used, tallest, ok = 0, 0, 0, True
        for i, (thickness, height) in enumerate(books):
            used += thickness
            tallest = max(tallest, height)
            if used > width:
                ok = False
                break
            if i == n - 1 or mask >> i & 1:
                total += tallest
                used, tallest = 0, 0
        if ok and (best is None or total < best):
            best = total
    return best


def check(books, width):
    got = m.lowest_bookcase(list(books), width)
    want = brute(books, width)
    assert got == want, f"lowest_bookcase({books}, {width}) returned {got!r}, expected {want!r}"


def test_examples():
    check([(1, 3), (2, 4), (3, 2)], 6)
    check([(1, 3), (2, 4), (3, 2)], 5)
    check([(2, 1), (2, 7), (2, 7), (2, 1)], 4)


def test_no_books_and_one_book():
    assert m.lowest_bookcase([], 5) == 0, "no books: expected 0"
    check([(3, 8)], 3)
    check([(1, 8)], 9)


def test_everything_fits_on_one_shelf():
    check([(1, 2), (1, 9), (1, 4), (1, 1)], 10)
    check([(2, 5), (2, 5)], 4)


def test_one_book_per_shelf():
    check([(4, 2), (4, 6), (4, 1)], 4)
    check([(3, 2), (3, 6), (3, 1)], 5)


def test_filling_every_shelf_is_not_always_best():
    # greedy puts [1, 7] and [7, 1] on two shelves: 14. Better: [1], [7, 7], [1] = 9.
    check([(2, 1), (2, 7), (2, 7), (2, 1)], 4)
    check([(1, 2), (1, 9), (2, 9), (1, 2), (1, 3)], 3)


def test_the_limit_is_thickness_not_a_number_of_books():
    check([(1, 5), (1, 1), (1, 1), (3, 5), (1, 1)], 4)
    check([(4, 3), (1, 6), (1, 6), (1, 6), (1, 6), (4, 3)], 4)


def test_random_against_every_cut():
    rng = random.Random(6)
    for _ in range(300):
        width = rng.randint(2, 7)
        books = [(rng.randint(1, min(width, 4)), rng.randint(1, 9)) for _ in range(rng.randint(1, 9))]
        check(books, width)


def test_long_row_of_books():
    rng = random.Random(8)
    n = 2000
    books = [(rng.randint(1, 5), rng.randint(1, 30)) for _ in range(n)]
    got = m.lowest_bookcase(books, 5)
    # an independent table, written with slices: slow, but the shelves here hold at most five books
    cost = [0] * (n + 1)
    for i in range(1, n + 1):
        options = []
        for j in range(max(0, i - 5), i):
            if sum(t for t, _ in books[j:i]) <= 5:
                options.append(cost[j] + max(h for _, h in books[j:i]))
        cost[i] = min(options)
    assert got == cost[n], f"a row of {n} books and shelves of width 5: got {got!r}, expected {cost[n]}"
