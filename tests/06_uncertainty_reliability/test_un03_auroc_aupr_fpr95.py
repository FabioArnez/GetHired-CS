import numpy as np
import pytest

from gymlib.loader import load_for

m = load_for(__file__)

EX_SCORES = [0.9, 0.8, 0.7, 0.6, 0.55, 0.4]
EX_LABELS = [1, 1, 0, 1, 0, 0]


def mann_whitney(scores, labels):
    """P(score_pos > score_neg) + 1/2 P(tie), over all positive/negative pairs."""
    s, y = np.asarray(scores, float), np.asarray(labels).astype(bool)
    pos, neg = s[y][:, None], s[~y][None, :]
    return float(np.mean((pos > neg) + 0.5 * (pos == neg)))


def brute_ap(scores, labels):
    """Mean over positives of the precision at threshold = that positive's score (ties included)."""
    s, y = np.asarray(scores, float), np.asarray(labels).astype(bool)
    precisions = []
    for t in s[y]:
        admitted = s >= t
        precisions.append(y[admitted].sum() / admitted.sum())
    return float(np.mean(precisions))


def brute_fpr_at_tpr(scores, labels, level):
    s, y = np.asarray(scores, float), np.asarray(labels).astype(bool)
    best = 1.0
    for t in np.unique(s):
        tpr = np.mean(s[y] >= t)
        fpr = np.mean(s[~y] >= t)
        if tpr >= level:
            best = min(best, fpr)
    return best


def random_case(seed, n=300, ties=False, pos_rate=0.3):
    rng = np.random.default_rng(seed)
    labels = (rng.random(n) < pos_rate).astype(int)
    labels[:2] = [0, 1]
    scores = rng.normal(size=n) + 1.0 * labels
    if ties:
        scores = np.round(scores)  # a handful of distinct values: heavy ties
    return scores, labels


def test_docstring_examples():
    np.testing.assert_allclose(m.auroc(EX_SCORES, EX_LABELS), 8 / 9)
    np.testing.assert_allclose(m.average_precision(EX_SCORES, EX_LABELS), (1 + 1 + 0.75) / 3)
    np.testing.assert_allclose(m.fpr_at_tpr(EX_SCORES, EX_LABELS), 1 / 3)
    got = m.auroc([0.5, 0.5], [1, 0])
    assert got == pytest.approx(0.5), f"auroc([0.5, 0.5], [1, 0]) = {got}, a tie must count 1/2"


def test_roc_curve_structure():
    scores = np.array([0.3, 0.9, 0.3, 0.5, 0.9, 0.1])
    labels = np.array([1, 1, 0, 0, 0, 1])
    fpr, tpr, thr = m.roc_curve(scores, labels)
    assert thr[0] == np.inf, "the first threshold is +inf (nothing predicted positive)"
    np.testing.assert_array_equal(thr[1:], [0.9, 0.5, 0.3, 0.1])
    np.testing.assert_allclose(tpr, [0, 1 / 3, 1 / 3, 2 / 3, 1])
    np.testing.assert_allclose(fpr, [0, 1 / 3, 2 / 3, 1, 1])


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("ties", [False, True])
def test_auroc_equals_mann_whitney(seed, ties):
    scores, labels = random_case(seed, ties=ties)
    got, want = m.auroc(scores, labels), mann_whitney(scores, labels)
    np.testing.assert_allclose(got, want, rtol=1e-12, err_msg=f"ties={ties}: check your tie handling")


@pytest.mark.parametrize("seed", range(4))
@pytest.mark.parametrize("ties", [False, True])
def test_average_precision_and_fpr95_brute_force(seed, ties):
    scores, labels = random_case(seed + 10, ties=ties)
    np.testing.assert_allclose(m.average_precision(scores, labels), brute_ap(scores, labels), rtol=1e-12)
    for level in (0.5, 0.9, 0.95, 1.0):
        np.testing.assert_allclose(
            m.fpr_at_tpr(scores, labels, level), brute_fpr_at_tpr(scores, labels, level),
            err_msg=f"fpr_at_tpr at level {level}, ties={ties}",
        )


def test_perfect_inverted_constant():
    labels = np.array([0, 0, 0, 1, 1])
    perfect = np.array([0.1, 0.2, 0.3, 0.8, 0.9])
    assert m.auroc(perfect, labels) == pytest.approx(1.0)
    assert m.average_precision(perfect, labels) == pytest.approx(1.0)
    assert m.fpr_at_tpr(perfect, labels) == pytest.approx(0.0)
    assert m.auroc(-perfect, labels) == pytest.approx(0.0)
    const = np.full(5, 0.7)
    assert m.auroc(const, labels) == pytest.approx(0.5), "constant scores carry no information: 0.5"
    assert m.average_precision(const, labels) == pytest.approx(0.4), "constant scores: AP = prevalence"
    assert m.fpr_at_tpr(const, labels) == pytest.approx(1.0)


def test_random_scores_baselines():
    rng = np.random.default_rng(5)
    labels = (rng.random(20000) < 0.1).astype(int)
    scores = rng.random(20000)
    assert abs(m.auroc(scores, labels) - 0.5) < 0.02
    ap = m.average_precision(scores, labels)
    assert abs(ap - labels.mean()) < 0.02, f"random AP should be about the prevalence 0.1, got {ap:.3f}"


def test_in_versus_out_positive_convention():
    # 1000 in-distribution samples (confidence ~ N(1, 1)) and 100 OoD samples (~ N(0, 1)).
    rng = np.random.default_rng(6)
    conf = np.r_[rng.normal(1.0, 1.0, 1000), rng.normal(0.0, 1.0, 100)]
    is_id = np.r_[np.ones(1000), np.zeros(100)].astype(int)
    auroc_in, auroc_out = m.auroc(conf, is_id), m.auroc(-conf, 1 - is_id)
    np.testing.assert_allclose(auroc_in, auroc_out, err_msg="AUROC must not depend on which set is positive")
    aupr_in, aupr_out = m.average_precision(conf, is_id), m.average_precision(-conf, 1 - is_id)
    assert aupr_in > 0.9 and aupr_out < 0.5, f"AUPR-In {aupr_in:.3f} vs AUPR-Out {aupr_out:.3f}"


def test_invariant_to_monotone_transforms():
    scores, labels = random_case(7, ties=True)
    for f in (np.exp, lambda s: 3 * s + 1):
        np.testing.assert_allclose(m.auroc(f(scores), labels), m.auroc(scores, labels))
        np.testing.assert_allclose(m.average_precision(f(scores), labels), m.average_precision(scores, labels))


def test_needs_both_classes():
    with pytest.raises(ValueError):
        m.auroc([0.1, 0.2, 0.3], [1, 1, 1])
    with pytest.raises(ValueError):
        m.roc_curve([0.1, 0.2], [0, 0])
