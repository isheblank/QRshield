from dataclasses import dataclass
from typing import Any

import numpy as np

from src import config
from src.tamper.border_checks import run_border_check, run_corner_check
from src.tamper.contour_checks import run_contour_check
from src.tamper.shadow_checks import run_shadow_check


@dataclass
class TamperAnalysisResult:
    tamper_score: float
    tamper_detected: bool
    tamper_label: str
    reasons: list[str]
    component_scores: dict[str, float]

    def to_dict(self) -> dict[str, Any]:
        return {
            "tamper_score": self.tamper_score,
            "tamper_detected": self.tamper_detected,
            "tamper_label": self.tamper_label,
            "reasons": self.reasons,
            "component_scores": self.component_scores,
        }


def _label_from_score(score: float) -> str:
    if score >= config.TAMPER_THRESHOLD_HIGH:
        return "High"
    if score >= config.TAMPER_THRESHOLD_SUSPICIOUS:
        return "Suspicious"
    return "Low"


def analyze_tampering(
    margin_crop: np.ndarray | None,
    qr_bbox_in_margin: tuple[int, int, int, int] | None = None,
) -> TamperAnalysisResult:
    if margin_crop is None or margin_crop.size == 0:
        return TamperAnalysisResult(
            tamper_score=0.0,
            tamper_detected=False,
            tamper_label="Low",
            reasons=["Tampering analysis skipped: QR region unavailable."],
            component_scores={
                "contour": 0.0,
                "border": 0.0,
                "shadow": 0.0,
                "corner": 0.0,
            },
        )

    contour = run_contour_check(margin_crop)
    border = run_border_check(margin_crop, qr_bbox_in_margin)
    shadow = run_shadow_check(margin_crop)
    corner = run_corner_check(margin_crop)

    weights = config.TAMPER_WEIGHTS
    component_scores = {
        "contour": contour.score,
        "border": border.score,
        "shadow": shadow.score,
        "corner": corner.score,
    }
    tamper_score = (
        weights["contour"] * contour.score
        + weights["border"] * border.score
        + weights["shadow"] * shadow.score
        + weights["corner"] * corner.score
    )
    tamper_score = float(min(1.0, max(0.0, tamper_score)))

    reasons: list[str] = []
    for result in (contour, border, shadow, corner):
        reasons.extend(result.reasons)
    if not reasons:
        reasons = ["No visible overlay indicators detected"]

    label = _label_from_score(tamper_score)
    return TamperAnalysisResult(
        tamper_score=tamper_score,
        tamper_detected=tamper_score >= config.TAMPER_THRESHOLD_SUSPICIOUS,
        tamper_label=label,
        reasons=reasons,
        component_scores=component_scores,
    )
