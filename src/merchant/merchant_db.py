from dataclasses import dataclass
from pathlib import Path
from typing import Any

import pandas as pd


@dataclass
class MerchantRecord:
    merchant_code: str
    merchant_name: str
    upi_id: str
    city: str | None = None
    category: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "merchant_code": self.merchant_code,
            "merchant_name": self.merchant_name,
            "upi_id": self.upi_id,
            "city": self.city,
            "category": self.category,
        }


class MerchantDatabase:
    def __init__(self, records: list[MerchantRecord]):
        self.records = records

    @classmethod
    def from_csv(cls, path: Path) -> "MerchantDatabase":
        frame = pd.read_csv(path)
        records = [
            MerchantRecord(
                merchant_code=str(row["merchant_code"]),
                merchant_name=str(row["merchant_name"]),
                upi_id=str(row["upi_id"]),
                city=str(row.get("city", "")) or None,
                category=str(row.get("category", "")) or None,
            )
            for _, row in frame.iterrows()
        ]
        return cls(records)

    def find_by_upi(self, upi_id: str | None) -> MerchantRecord | None:
        if not upi_id:
            return None
        target = upi_id.strip().lower()
        for record in self.records:
            if record.upi_id.lower() == target:
                return record
        return None

    def find_by_name(self, merchant_name: str | None) -> MerchantRecord | None:
        if not merchant_name:
            return None
        target = merchant_name.strip().lower()
        for record in self.records:
            if record.merchant_name.lower() == target:
                return record
        return None

    def all_records(self) -> list[MerchantRecord]:
        return list(self.records)


def load_merchant_db(path: Path) -> MerchantDatabase:
    return MerchantDatabase.from_csv(path)
