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


def _approx_rectangles(contours: list, min_area_ratio: float, image_area: int) -> list[np.ndarray]:
    rectangles = []
    for contour in contours:
        area = cv2.contourArea(contour)
        if area < image_area * min_area_ratio:
            continue
        peri = cv2.arcLength(contour, True)
        approx = cv2.approxPolyDP(contour, 0.02 * peri, True)
        if len(approx) == 4 and cv2.isContourConvex(approx):
            rectangles.append(approx)
    return rectangles


def run_contour_check(margin_crop: np.ndarray) -> CheckResult:
    if margin_crop is None or margin_crop.size == 0:
        return CheckResult(score=0.0, reasons=[])

    processed = preprocess_qr_region(margin_crop)
    contours, _ = cv2.findContours(
        processed["edges"],
        cv2.RETR_LIST,
        cv2.CHAIN_APPROX_SIMPLE,
    )
    image_area = margin_crop.shape[0] * margin_crop.shape[1]
    rectangles = _approx_rectangles(contours, min_area_ratio=0.05, image_area=image_area)

    score = 0.0
    reasons: list[str] = []
    if len(rectangles) >= 2:
        score = min(1.0, 0.45 + 0.15 * (len(rectangles) - 2))
        reasons.append("Double boundary detected")
    elif len(rectangles) == 1:
        x, y, w, h = cv2.boundingRect(rectangles[0])
        fill_ratio = (w * h) / image_area
        if fill_ratio < 0.35:
            score = 0.35
            reasons.append("Outer rectangular boundary with unusual spacing")

    return CheckResult(score=score, reasons=reasons)
