from dataclasses import dataclass
from typing import Any
from urllib.parse import parse_qs, urlparse


@dataclass
class ParsedQRPayload:
    raw_payload: str
    payload_type: str
    upi_id: str | None
    merchant_name: str | None
    extra_fields: dict[str, str]

    def to_dict(self) -> dict[str, Any]:
        return {
            "raw_payload": self.raw_payload,
            "payload_type": self.payload_type,
            "upi_id": self.upi_id,
            "merchant_name": self.merchant_name,
            "extra_fields": self.extra_fields,
        }


def _first_value(params: dict[str, list[str]], key: str) -> str | None:
    values = params.get(key)
    if not values:
        return None
    return values[0]


def parse_upi_payload(payload: str) -> ParsedQRPayload:
    payload = payload.strip()
    if not payload:
        return ParsedQRPayload(
            raw_payload="",
            payload_type="empty",
            upi_id=None,
            merchant_name=None,
            extra_fields={},
        )

    lower = payload.lower()
    if lower.startswith("upi://") or "pa=" in lower:
        parsed = urlparse(payload)
        params = parse_qs(parsed.query)
        extra = {k: v[0] for k, v in params.items() if v}
        return ParsedQRPayload(
            raw_payload=payload,
            payload_type="upi",
            upi_id=_first_value(params, "pa"),
            merchant_name=_first_value(params, "pn"),
            extra_fields=extra,
        )

    if "@" in payload and " " not in payload and len(payload) < 120:
        return ParsedQRPayload(
            raw_payload=payload,
            payload_type="upi_id",
            upi_id=payload,
            merchant_name=None,
            extra_fields={},
        )

    return ParsedQRPayload(
        raw_payload=payload,
        payload_type="generic",
        upi_id=None,
        merchant_name=None,
        extra_fields={},
    )


def extract_merchant_fields(payload: str) -> dict[str, str | None]:
    parsed = parse_upi_payload(payload)
    return {
        "upi_id": parsed.upi_id,
        "merchant_name": parsed.merchant_name,
        "payload_type": parsed.payload_type,
    }
