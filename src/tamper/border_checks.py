from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np

from src.tamper.preprocess import preprocess_qr_region


@dataclass
class CheckResult:
    score: float
    reasons: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {"score": self.score, "reasons": self.reasons}


def _largest_rectangle(edges: np.ndarray) -> tuple[float, tuple[int, int, int, int] | None]:
    contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not contours:
        return 0.0, None
    largest = max(contours, key=cv2.contourArea)
    x, y, w, h = cv2.boundingRect(largest)
    area = w * h
    image_area = edges.shape[0] * edges.shape[1]
    if area < image_area * 0.1:
        return 0.0, None
    return area / image_area, (x, y, x + w, y + h)


def run_border_check(
    margin_crop: np.ndarray,
    qr_bbox_in_margin: tuple[int, int, int, int] | None = None,
) -> CheckResult:
    if margin_crop is None or margin_crop.size == 0:
        return CheckResult(score=0.0, reasons=[])

    height, width = margin_crop.shape[:2]
    processed = preprocess_qr_region(margin_crop)
    _, outer_bbox = _largest_rectangle(processed["edges"])

    if outer_bbox is None:
        return CheckResult(score=0.0, reasons=[])

    ox1, oy1, ox2, oy2 = outer_bbox
    if qr_bbox_in_margin is None:
        qx1, qy1, qx2, qy2 = int(width * 0.2), int(height * 0.2), int(width * 0.8), int(height * 0.8)
    else:
        qx1, qy1, qx2, qy2 = qr_bbox_in_margin

    qr_cx = (qx1 + qx2) / 2
    qr_cy = (qy1 + qy2) / 2
    outer_cx = (ox1 + ox2) / 2
    outer_cy = (oy1 + oy2) / 2

    outer_w = max(1, ox2 - ox1)
    outer_h = max(1, oy2 - oy1)
    offset_x = abs(qr_cx - outer_cx) / outer_w
    offset_y = abs(qr_cy - outer_cy) / outer_h
    offset = max(offset_x, offset_y)

    score = 0.0
    reasons: list[str] = []
    if offset > 0.12:
        score = min(1.0, offset * 2.5)
        reasons.append("Border misalignment detected")

    left_gap = qx1 - ox1
    right_gap = ox2 - qx2
    top_gap = qy1 - oy1
    bottom_gap = oy2 - qy2
    gaps = [left_gap, right_gap, top_gap, bottom_gap]
    if max(gaps) - min(gaps) > min(outer_w, outer_h) * 0.12:
        score = max(score, 0.55)
        reasons.append("Asymmetric outer sticker boundary")

    return CheckResult(score=min(1.0, score), reasons=reasons)


def run_corner_check(margin_crop: np.ndarray) -> CheckResult:
    if margin_crop is None or margin_crop.size == 0:
        return CheckResult(score=0.0, reasons=[])

    gray = cv2.cvtColor(margin_crop, cv2.COLOR_BGR2GRAY) if len(margin_crop.shape) == 3 else margin_crop
    height, width = gray.shape[:2]
    zone_w = max(8, width // 8)
    zone_h = max(8, height // 8)

    corners = {
        "top-left": gray[0:zone_h, 0:zone_w],
        "top-right": gray[0:zone_h, width - zone_w : width],
        "bottom-left": gray[height - zone_h : height, 0:zone_w],
        "bottom-right": gray[height - zone_h : height, width - zone_w : width],
    }

    edge_scores = []
    for name, zone in corners.items():
        edges = cv2.Canny(zone, 40, 120)
        density = float(np.count_nonzero(edges)) / float(edges.size)
        edge_scores.append((name, density))

    densities = [score for _, score in edge_scores]
    avg_density = sum(densities) / len(densities)
    irregular_corners = [name for name, density in edge_scores if abs(density - avg_density) > 0.08]

    score = 0.0
    reasons: list[str] = []
    if len(irregular_corners) >= 2:
        score = min(1.0, 0.35 + 0.15 * len(irregular_corners))
        reasons.append("Corner irregularity detected")

    return CheckResult(score=score, reasons=reasons)
