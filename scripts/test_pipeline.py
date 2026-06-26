import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import cv2

from src import config
from src.merchant.merchant_db import load_merchant_db
from src.merchant.verifier import verify_merchant
from src.qr.qr_detector import detect_and_decode_qr
from src.qr.qr_parser import extract_merchant_fields
from src.risk.risk_engine import assess_risk, build_scan_report
from src.tamper.tamper_analyzer import analyze_tampering


def run_case(label: str, path: str) -> None:
    img = cv2.imread(path)
    qr = detect_and_decode_qr(img)
    tamper = analyze_tampering(qr.margin_crop)
    fields = extract_merchant_fields(qr.decoded_payload or "")
    merchant = verify_merchant(fields.get("upi_id"), fields.get("merchant_name"), db)
    risk = assess_risk(qr, tamper, merchant)
    report = build_scan_report(qr, fields, tamper, merchant, risk)
    print(
        label,
        "->",
        report["verdict"],
        f"tamper={report['tamper_score']:.2f}",
        f"upi={report['upi_id']}",
    )


if __name__ == "__main__":
    db = load_merchant_db(config.MERCHANT_DB_PATH)
    run_case("clean", "data/test_images/clean/M001_clean.jpg")
    run_case("tampered", "data/test_images/tampered/M001_tampered.jpg")
