"""SHA-256 integrity verification for the trusted merchant database."""

from __future__ import annotations

import hashlib
from dataclasses import dataclass
from enum import Enum
from pathlib import Path
from typing import Any


class IntegrityStatus(str, Enum):
    VERIFIED = "VERIFIED"
    FAILED = "FAILED"


@dataclass
class IntegrityCheckResult:
    status: IntegrityStatus
    verified: bool
    message: str
    calculated_hash: str | None = None
    expected_hash: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "verified": self.verified,
            "message": self.message,
            "calculated_hash": self.calculated_hash,
            "expected_hash": self.expected_hash,
        }


def compute_file_sha256(path: Path) -> str:
    """Return the lowercase hex SHA-256 digest of a file's contents."""
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(8192), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_trusted_hash(hash_path: Path) -> str | None:
    """Read the trusted hash from disk, or return None if unavailable."""
    if not hash_path.is_file():
        return None
    content = hash_path.read_text(encoding="utf-8").strip()
    return content or None


def verify_merchant_db_integrity(
    csv_path: Path,
    hash_path: Path,
) -> IntegrityCheckResult:
    """
    Compare the merchant CSV SHA-256 digest against the trusted hash file.

    Returns VERIFIED when digests match, FAILED otherwise.
    """
    if not csv_path.is_file():
        return IntegrityCheckResult(
            status=IntegrityStatus.FAILED,
            verified=False,
            message="Merchant database file not found.",
        )

    expected_hash = load_trusted_hash(hash_path)
    if expected_hash is None:
        return IntegrityCheckResult(
            status=IntegrityStatus.FAILED,
            verified=False,
            message="Trusted hash file not found. Database integrity cannot be verified.",
        )

    calculated_hash = compute_file_sha256(csv_path)
    if calculated_hash == expected_hash.strip().lower():
        return IntegrityCheckResult(
            status=IntegrityStatus.VERIFIED,
            verified=True,
            message="Merchant database integrity verified.",
            calculated_hash=calculated_hash,
            expected_hash=expected_hash,
        )

    return IntegrityCheckResult(
        status=IntegrityStatus.FAILED,
        verified=False,
        message="Merchant database hash mismatch. Possible tampering detected.",
        calculated_hash=calculated_hash,
        expected_hash=expected_hash,
    )
