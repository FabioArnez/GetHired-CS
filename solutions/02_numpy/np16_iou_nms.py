"""np16 · IoU Matrix and Non-Maximum Suppression  (medium · 30 min)

Skills: pairwise broadcasting, clipping, greedy loop with a vectorised inner step    Similar: torchvision.ops.nms
Why it matters: every object detector ends with IoU + NMS, and it is a favourite "vectorise this"
question in perception and robotics interviews. It also underlies detection-level uncertainty and
OoD work: NMS decides which of the raw candidate boxes (and their scores) survive.

Problem
-------
A box is a row (x1, y1, x2, y2) with x1 <= x2 and y1 <= y2 (continuous coordinates: the area is
(x2 - x1) * (y2 - y1), no "+1").

  * box_iou(a, b) -> (N, M) float array
        a (N, 4), b (M, 4). Entry [i, j] is intersection / union of a[i] and b[j].
        If the union is 0 (two zero-area boxes) the IoU is 0. Empty inputs give an (N, M)
        array with a zero dimension.
  * nms(boxes, scores, iou_threshold) -> (K,) int64 array of kept indices
        Greedy non-maximum suppression: visit boxes by decreasing score (equal scores: lower
        index first). Keep the current box, then discard every remaining box whose IoU with it
        is strictly greater than iou_threshold. Return the kept indices (into the original
        arrays) in the order they were kept. No boxes -> empty int64 array.

Examples
--------
    box_iou(np.array([[0, 0, 2, 2]]), np.array([[1, 1, 3, 3], [0, 0, 1, 1], [5, 5, 6, 6]]))
        -> [[1/7, 1/4, 0]]
    boxes  = np.array([[0, 0, 10, 10], [1, 1, 11, 11], [20, 20, 30, 30]])
    scores = np.array([0.9, 0.8, 0.7])
    nms(boxes, scores, 0.5)  -> [0, 2]      (IoU(box0, box1) = 81 / 119 = 0.68 > 0.5)

Aim for
-------
box_iou with no Python loops (broadcast (N, 1) against (1, M)). nms: one Python loop over kept
boxes, each step vectorised over the remaining candidates. Worst case O(N^2).
"""

from __future__ import annotations

import numpy as np

# >>> HIDE
HINTS = [
    "Intersection corners: top-left = elementwise max of the two top-lefts, bottom-right = elementwise "
    "min of the two bottom-rights. Broadcast a[:, None, :2] against b[None, :, :2] to get (N, M, 2).",
    "Width and height of the intersection are (br - tl) clipped at 0 (disjoint boxes). "
    "union = area_a[:, None] + area_b[None, :] - inter. Use np.where(union > 0, inter / union, 0) "
    "or divide with a safe denominator.",
    "NMS: order = np.argsort(-scores, kind='stable'). While order is non-empty: i = order[0], keep it, "
    "compute IoU of box i with boxes[order[1:]], and set order = order[1:][iou <= threshold].",
]
# <<< HIDE


def box_iou(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    # >>> SOLUTION
    a = np.asarray(a, dtype=np.float64).reshape(-1, 4)
    b = np.asarray(b, dtype=np.float64).reshape(-1, 4)
    area_a = (a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1])  # (N,)
    area_b = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1])  # (M,)

    top_left = np.maximum(a[:, None, :2], b[None, :, :2])  # (N, M, 2)
    bottom_right = np.minimum(a[:, None, 2:], b[None, :, 2:])  # (N, M, 2)
    wh = np.clip(bottom_right - top_left, 0.0, None)  # disjoint boxes -> 0, not negative
    inter = wh[..., 0] * wh[..., 1]  # (N, M)

    union = area_a[:, None] + area_b[None, :] - inter
    # Two zero-area boxes: union = 0. Divide by 1 there (inter is 0 too), so the IoU is 0 and no warning.
    return inter / np.where(union > 0, union, 1.0)
    # <<< SOLUTION


def nms(boxes: np.ndarray, scores: np.ndarray, iou_threshold: float) -> np.ndarray:
    # >>> SOLUTION
    boxes = np.asarray(boxes, dtype=np.float64).reshape(-1, 4)
    order = np.argsort(-np.asarray(scores), kind="stable")  # stable: ties keep the lower index first
    keep: list[int] = []
    while order.size > 0:
        i = order[0]
        keep.append(int(i))
        rest = order[1:]
        if rest.size == 0:
            break
        ious = box_iou(boxes[i : i + 1], boxes[rest])[0]  # (len(rest),)
        order = rest[ious <= iou_threshold]  # strictly greater than the threshold is suppressed
    return np.array(keep, dtype=np.int64)
    # <<< SOLUTION


# >>> HIDE
# Notes
# -----
# * Cost: box_iou is O(N M) time and memory. Greedy NMS is O(N log N) for the sort plus O(N K) for
#   the loop (K kept boxes), O(N^2) in the worst case (nothing overlaps). An alternative is to
#   compute the full N x N IoU matrix once and walk it with a `suppressed` mask: simpler, but O(N^2)
#   memory, which hurts with thousands of anchors.
# * Pitfalls: forgetting to clip the intersection width/height at 0 (two negative widths multiply to
#   a positive "intersection"); returning positions in the sorted order instead of original indices;
#   an unstable sort making tie-breaking platform dependent; 0/0 for degenerate boxes; ">=" vs ">"
#   (torchvision suppresses IoU > threshold, so a box at exactly the threshold survives).
# * Detection pipelines run NMS per class. Trick for doing all classes in one call ("batched NMS"):
#   shift each box by class_id * (max_coordinate + 1) so boxes of different classes never overlap.
# Follow-ups
#   - "Soft-NMS?": instead of discarding, decay the scores of overlapping boxes, e.g.
#     s_j *= exp(-iou^2 / sigma), then re-sort. Helps with crowded scenes (occluded pedestrians).
#   - "Why is NMS a problem for uncertainty / OoD work?": it is a hard, non-differentiable filter:
#     the surviving box's score ignores the cluster of suppressed boxes, which carries useful
#     information about spatial and semantic uncertainty (sampling-based detectors often merge
#     clusters instead, e.g. weighted box fusion or averaging over MC-dropout samples).
#   - "GIoU / DIoU losses?": IoU has zero gradient for disjoint boxes; GIoU subtracts the fraction
#     of the smallest enclosing box not covered by the union, giving a signal even without overlap.
#   - "DETR?": set prediction with Hungarian matching removes the need for NMS altogether.
# Related: np15 (conv), np17 (attention).
# <<< HIDE
