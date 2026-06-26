from dataclasses import dataclass
from typing import Any

import cv2
import numpy as np


@dataclass
class CheckResult:
    score: float
    reasons: list[str]

    def to_dict(self) -> dict[str, Any]:
        return {"score": self.score, "reasons": self.reasons}


def _edge_band_stats(gray: np.ndarray, band: int = 6) -> dict[str, float]:
    height, width = gray.shape[:2]
    bands = {
        "top": gray[:band, :],
        "bottom": gray[height - band : height, :],
        "left": gray[:, :band],
        "right": gray[:, width - band : width],
    }
    stats = {}
    for side, region in bands.items():
        edges = cv2.Canny(region, 40, 120)
        stats[side] = float(np.count_nonzero(edges)) / float(region.size)
    return stats


def run_shadow_check(margin_crop: np.ndarray) -> CheckResult:
    if margin_crop is None or margin_crop.size == 0:
        return CheckResult(score=0.0, reasons=[])

    gray = cv2.cvtColor(margin_crop, cv2.COLOR_BGR2GRAY) if len(margin_crop.shape) == 3 else margin_crop
    stats = _edge_band_stats(gray)
    values = list(stats.values())
    spread = max(values) - min(values)
    max_side = max(stats, key=stats.get)

    score = 0.0
    reasons: list[str] = []
    if spread > 0.06:
        score = min(1.0, spread * 4.0)
        reasons.append(f"Possible sticker edge shadow found near {max_side} edge")

    laplacian = cv2.Laplacian(gray, cv2.CV_64F)
    contrast = float(np.std(laplacian))
    if contrast > 35:
        score = max(score, min(1.0, contrast / 80))
        if "sticker edge shadow" not in " ".join(reasons):
            reasons.append("High local contrast around QR boundary")

    return CheckResult(score=score, reasons=reasons)
