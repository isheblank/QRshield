from dataclasses import dataclass
from typing import Any

from src import config
from src.merchant.verifier import MerchantVerificationResult
from src.qr.qr_detector import QRDetectionResult
from src.security.integrity_checker import IntegrityCheckResult
from src.tamper.tamper_analyzer import TamperAnalysisResult

INTEGRITY_FAILURE_RISK_SCORE = 0.95
INTEGRITY_FAILURE_VERDICT = "High Risk - Trusted Merchant Database Integrity Failed"
INTEGRITY_FAILURE_RECOMMENDATION = (
    "The trusted merchant database may have been tampered with. "
    "Merchant verification results cannot be trusted. "
    "Do not rely on this scan for payment decisions."
)


@dataclass
class RiskAssessment:
    risk_score: float
    verdict: str
    recommendation: str
    qr_found: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "risk_score": self.risk_score,
            "verdict": self.verdict,
            "recommendation": self.recommendation,
            "qr_found": self.qr_found,
        }


def _recommendation_for_verdict(verdict: str) -> str:
    if verdict.startswith("High Risk"):
        return "Do not proceed with payment. Verify merchant UPI ID manually with the shop owner."
    if verdict == "Suspicious":
        return "Proceed with caution. Ask the merchant to confirm the UPI ID before paying."
    return "QR appears safe based on prototype checks. Always verify payment details before paying."


def _apply_integrity_override(
    assessment: RiskAssessment,
    integrity_result: IntegrityCheckResult | None,
) -> RiskAssessment:
    if integrity_result is None or integrity_result.verified:
        return assessment

    return RiskAssessment(
        risk_score=max(assessment.risk_score, INTEGRITY_FAILURE_RISK_SCORE),
        verdict=INTEGRITY_FAILURE_VERDICT,
        recommendation=INTEGRITY_FAILURE_RECOMMENDATION,
        qr_found=assessment.qr_found,
    )


def assess_risk(
    qr_result: QRDetectionResult,
    tamper_result: TamperAnalysisResult,
    merchant_result: MerchantVerificationResult,
    integrity_result: IntegrityCheckResult | None = None,
) -> RiskAssessment:
    if not qr_result.qr_found:
        return _apply_integrity_override(
            RiskAssessment(
                risk_score=1.0,
                verdict="High Risk - QR Not Detected",
                recommendation="Unable to scan QR. Try again in better lighting or upload a clearer image.",
                qr_found=False,
            ),
            integrity_result,
        )

    tamper_score = tamper_result.tamper_score
    mismatch_score = merchant_result.mismatch_score
    risk_score = (
        config.RISK_WEIGHTS["tamper"] * tamper_score
        + config.RISK_WEIGHTS["merchant"] * mismatch_score
    )
    risk_score = float(min(1.0, max(0.0, risk_score)))

    merchant_mismatch = merchant_result.merchant_match is False
    high_tamper = tamper_score >= config.TAMPER_THRESHOLD_HIGH
    medium_tamper = tamper_score >= config.TAMPER_THRESHOLD_SUSPICIOUS

    if high_tamper or (medium_tamper and merchant_mismatch) or merchant_mismatch:
        verdict = "High Risk - Possible QR Hijack"
    elif medium_tamper or merchant_result.merchant_match is None or risk_score >= config.RISK_THRESHOLD_SUSPICIOUS:
        verdict = "Suspicious"
    else:
        verdict = "Safe"

    return _apply_integrity_override(
        RiskAssessment(
            risk_score=risk_score,
            verdict=verdict,
            recommendation=_recommendation_for_verdict(verdict),
            qr_found=True,
        ),
        integrity_result,
    )


def build_scan_report(
    qr_result: QRDetectionResult,
    parsed_fields: dict[str, str | None],
    tamper_result: TamperAnalysisResult,
    merchant_result: MerchantVerificationResult,
    risk_result: RiskAssessment,
    integrity_result: IntegrityCheckResult | None = None,
) -> dict[str, Any]:
    return {
        "qr_found": qr_result.qr_found,
        "decoded_payload": qr_result.decoded_payload,
        "merchant_name": parsed_fields.get("merchant_name"),
        "upi_id": parsed_fields.get("upi_id"),
        "payload_type": parsed_fields.get("payload_type"),
        "tamper_score": tamper_result.tamper_score,
        "tamper_label": tamper_result.tamper_label,
        "tamper_reasons": tamper_result.reasons,
        "component_scores": tamper_result.component_scores,
        "merchant_found": merchant_result.merchant_found,
        "merchant_match": merchant_result.merchant_match,
        "matched_record": merchant_result.matched_record.to_dict() if merchant_result.matched_record else None,
        "verification_message": merchant_result.verification_message,
        "risk_score": risk_result.risk_score,
        "verdict": risk_result.verdict,
        "recommendation": risk_result.recommendation,
        "db_integrity_verified": integrity_result.verified if integrity_result else None,
        "db_integrity_status": integrity_result.status.value if integrity_result else None,
        "db_integrity_message": integrity_result.message if integrity_result else None,
    }
