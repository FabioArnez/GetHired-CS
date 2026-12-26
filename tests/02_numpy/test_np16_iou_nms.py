import numpy as np

from gymlib.loader import load_for

m = load_for(__file__)


def iou_one(p, q):
    """Brute-force IoU of two boxes."""
    iw = max(0.0, min(p[2], q[2]) - max(p[0], q[0]))
    ih = max(0.0, min(p[3], q[3]) - max(p[1], q[1]))
    inter = iw * ih
    union = (p[2] - p[0]) * (p[3] - p[1]) + (q[2] - q[0]) * (q[3] - q[1]) - inter
    return inter / union if union > 0 else 0.0


def brute_nms(boxes, scores, thr):
    order = sorted(range(len(boxes)), key=lambda i: (-scores[i], i))
    keep = []
    for i in order:
        if all(iou_one(boxes[i], boxes[k]) <= thr for k in keep):
            keep.append(i)
    return keep


def random_boxes(rng, n, span=20.0, max_size=8.0):
    xy = rng.uniform(0, span, size=(n, 2))
    wh = rng.uniform(0.5, max_size, size=(n, 2))
    return np.hstack([xy, xy + wh])


def test_docstring_examples():
    got = m.box_iou(np.array([[0, 0, 2, 2]]), np.array([[1, 1, 3, 3], [0, 0, 1, 1], [5, 5, 6, 6]]))
    np.testing.assert_allclose(got, [[1 / 7, 1 / 4, 0.0]], rtol=1e-12, atol=1e-15)
    boxes = np.array([[0, 0, 10, 10], [1, 1, 11, 11], [20, 20, 30, 30]])
    kept = m.nms(boxes, np.array([0.9, 0.8, 0.7]), 0.5)
    assert list(kept) == [0, 2], f"nms example: got {list(kept)}, expected [0, 2]"


def test_iou_matrix_matches_brute_force():
    rng = np.random.default_rng(0)
    a, b = random_boxes(rng, 7), random_boxes(rng, 5)
    got = m.box_iou(a, b)
    assert got.shape == (7, 5), f"box_iou shape {got.shape}, expected (7, 5)"
    want = np.array([[iou_one(p, q) for q in b] for p in a])
    np.testing.assert_allclose(got, want, rtol=1e-12, atol=1e-15)


def test_iou_properties():
    rng = np.random.default_rng(1)
    a = random_boxes(rng, 6)
    got = m.box_iou(a, a)
    np.testing.assert_allclose(got, got.T, err_msg="IoU must be symmetric")
    np.testing.assert_allclose(np.diag(got), 1.0, err_msg="IoU of a box with itself is 1")
    assert np.all((got >= 0) & (got <= 1 + 1e-12)), "IoU must lie in [0, 1]"


def test_disjoint_touching_and_degenerate_boxes():
    a = np.array([[0.0, 0.0, 1.0, 1.0]])
    b = np.array([
        [2.0, 2.0, 3.0, 3.0],  # disjoint in both axes (negative widths must not multiply to > 0)
        [1.0, 0.0, 2.0, 1.0],  # touching edge
        [0.5, 0.5, 0.5, 0.5],  # zero-area point inside a
    ])
    got = m.box_iou(a, b)
    np.testing.assert_allclose(got, [[0.0, 0.0, 0.0]], err_msg="disjoint/touching/zero-area boxes have IoU 0")
    pts = np.array([[1.0, 1.0, 1.0, 1.0], [1.0, 1.0, 1.0, 1.0]])
    got = m.box_iou(pts, pts)
    assert np.all(np.isfinite(got)), f"zero-area boxes gave {got}: union is 0, the IoU should be 0"
    np.testing.assert_allclose(got, 0.0)


def test_iou_empty_inputs():
    a = np.zeros((0, 4))
    b = random_boxes(np.random.default_rng(2), 3)
    assert m.box_iou(a, b).shape == (0, 3)
    assert m.box_iou(b, a).shape == (3, 0)


def test_nms_matches_brute_force():
    rng = np.random.default_rng(3)
    for trial in range(20):
        n = int(rng.integers(1, 40))
        boxes = random_boxes(rng, n, span=15.0)
        scores = rng.uniform(size=n)
        for thr in (0.1, 0.3, 0.5, 0.7):
            got = m.nms(boxes, scores, thr)
            want = brute_nms(boxes, scores, thr)
            assert list(got) == want, f"trial {trial}, n={n}, threshold {thr}: got {list(got)}, expected {want}"


def test_nms_returns_original_indices_in_score_order():
    boxes = np.array([[20, 20, 30, 30], [0, 0, 10, 10], [1, 1, 11, 11], [40, 40, 41, 41]], dtype=float)
    scores = np.array([0.5, 0.6, 0.95, 0.1])
    got = m.nms(boxes, scores, 0.5)
    assert list(got) == [2, 0, 3], f"got {list(got)}, expected [2, 0, 3] (original indices, by decreasing score)"
    assert np.issubdtype(np.asarray(got).dtype, np.integer), "nms must return an integer array"


def test_nms_edge_cases():
    got = m.nms(np.zeros((0, 4)), np.zeros(0), 0.5)
    assert len(got) == 0 and np.issubdtype(np.asarray(got).dtype, np.integer), "no boxes -> empty int array"
    assert list(m.nms(np.array([[0.0, 0, 1, 1]]), np.array([0.3]), 0.5)) == [0]
    same = np.tile([[0.0, 0.0, 2.0, 2.0]], (4, 1))
    assert list(m.nms(same, np.array([0.2, 0.7, 0.7, 0.1]), 0.5)) == [1], "identical boxes, tie on score: keep lowest index"
    assert list(m.nms(same, np.array([0.2, 0.7, 0.7, 0.1]), 1.0)) == [1, 2, 0, 3], "threshold 1.0 suppresses nothing"


def test_iou_exactly_at_threshold_is_kept():
    boxes = np.array([[0.0, 0.0, 2.0, 1.0], [0.0, 0.0, 1.0, 1.0]])  # IoU exactly 0.5
    got = m.nms(boxes, np.array([0.9, 0.8]), 0.5)
    assert list(got) == [0, 1], f"got {list(got)}: only IoU strictly greater than the threshold is suppressed"
    assert list(m.nms(boxes, np.array([0.9, 0.8]), 0.49)) == [0]
