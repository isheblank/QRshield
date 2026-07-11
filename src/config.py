from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
MERCHANT_DB_PATH = DATA_DIR / "merchants.csv"
MERCHANT_DB_HASH_PATH = DATA_DIR / "merchant_db.hash"
TEST_IMAGES_DIR = DATA_DIR / "test_images"
SAMPLE_OUTPUTS_DIR = DATA_DIR / "sample_outputs"

MAX_PROCESSING_WIDTH = 1280
QR_MARGIN_RATIO = 0.15

TAMPER_WEIGHTS = {
    "contour": 0.35,
    "border": 0.25,
    "shadow": 0.25,
    "corner": 0.15,
}

TAMPER_THRESHOLD_HIGH = 0.70
TAMPER_THRESHOLD_SUSPICIOUS = 0.40

RISK_WEIGHTS = {
    "tamper": 0.65,
    "merchant": 0.35,
}

RISK_THRESHOLD_HIGH = 0.75
RISK_THRESHOLD_SUSPICIOUS = 0.45

MERCHANT_MISMATCH_UNKNOWN = 0.5
MERCHANT_MISMATCH_CONFIRMED = 1.0
MERCHANT_MISMATCH_MATCH = 0.0

APP_TITLE = "QRShield"
APP_TAGLINE = "Scan a merchant QR to check for possible overlay fraud before payment."
