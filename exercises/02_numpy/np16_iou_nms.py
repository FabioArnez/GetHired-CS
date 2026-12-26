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


def box_iou(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError


def nms(boxes: np.ndarray, scores: np.ndarray, iou_threshold: float) -> np.ndarray:
    # TODO: your code here
    raise NotImplementedError
