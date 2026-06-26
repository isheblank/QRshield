from dataclasses import dataclass
from typing import Any

from src import config
from src.merchant.merchant_db import MerchantDatabase, MerchantRecord


@dataclass
class MerchantVerificationResult:
    merchant_found: bool
    merchant_match: bool | None
    matched_record: MerchantRecord | None
    verification_message: str
    mismatch_score: float

    def to_dict(self) -> dict[str, Any]:
        return {
            "merchant_found": self.merchant_found,
            "merchant_match": self.merchant_match,
            "matched_record": self.matched_record.to_dict() if self.matched_record else None,
            "verification_message": self.verification_message,
            "mismatch_score": self.mismatch_score,
        }


def verify_merchant(
    upi_id: str | None,
    merchant_name: str | None,
    merchant_db: MerchantDatabase,
) -> MerchantVerificationResult:
    record = merchant_db.find_by_upi(upi_id)
    lookup_field = "UPI ID"

    if record is None and merchant_name:
        record = merchant_db.find_by_name(merchant_name)
        lookup_field = "merchant name"

    if record is None:
        return MerchantVerificationResult(
            merchant_found=False,
            merchant_match=None,
            matched_record=None,
            verification_message="Merchant not found in trusted database.",
            mismatch_score=config.MERCHANT_MISMATCH_UNKNOWN,
        )

    upi_match = upi_id is not None and record.upi_id.lower() == upi_id.strip().lower()
    name_match = (
        merchant_name is not None
        and record.merchant_name.lower() == merchant_name.strip().lower()
    )

    if upi_id and merchant_name:
        if upi_match and name_match:
            return MerchantVerificationResult(
                merchant_found=True,
                merchant_match=True,
                matched_record=record,
                verification_message="Merchant details match trusted record.",
                mismatch_score=config.MERCHANT_MISMATCH_MATCH,
            )
        return MerchantVerificationResult(
            merchant_found=True,
            merchant_match=False,
            matched_record=record,
            verification_message=(
                f"Decoded details do not fully match trusted merchant record ({lookup_field})."
            ),
            mismatch_score=config.MERCHANT_MISMATCH_CONFIRMED,
        )

    if upi_id:
        if upi_match:
            return MerchantVerificationResult(
                merchant_found=True,
                merchant_match=True,
                matched_record=record,
                verification_message="UPI ID matches trusted merchant record.",
                mismatch_score=config.MERCHANT_MISMATCH_MATCH,
            )
        return MerchantVerificationResult(
            merchant_found=True,
            merchant_match=False,
            matched_record=record,
            verification_message="UPI ID mismatch with expected merchant record.",
            mismatch_score=config.MERCHANT_MISMATCH_CONFIRMED,
        )

    if merchant_name and name_match:
        return MerchantVerificationResult(
            merchant_found=True,
            merchant_match=True,
            matched_record=record,
            verification_message="Merchant name matches trusted record.",
            mismatch_score=config.MERCHANT_MISMATCH_MATCH,
        )

    return MerchantVerificationResult(
        merchant_found=True,
        merchant_match=False,
        matched_record=record,
        verification_message="Partial merchant match with inconsistencies.",
        mismatch_score=config.MERCHANT_MISMATCH_CONFIRMED,
    )
