"""Generate sample QR images for QRShield demo testing."""

from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import qrcode


ROOT = Path(__file__).resolve().parent.parent
MERCHANTS_CSV = ROOT / "data" / "merchants.csv"
CLEAN_DIR = ROOT / "data" / "test_images" / "clean"
TAMPERED_DIR = ROOT / "data" / "test_images" / "tampered"


def _make_upi_payload(name: str, upi_id: str) -> str:
    safe_name = name.replace(" ", "%20")
    return f"upi://pay?pa={upi_id}&pn={safe_name}&cu=INR"


def _qr_to_image(payload: str, size: int = 320) -> np.ndarray:
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(payload)
    qr.make(fit=True)
    pil_img = qr.make_image(fill_color="black", back_color="white").convert("RGB")
    arr = np.array(pil_img)
    arr = cv2.cvtColor(arr, cv2.COLOR_RGB2BGR)
    return cv2.resize(arr, (size, size), interpolation=cv2.INTER_AREA)


def _paste_overlay(base: np.ndarray, overlay: np.ndarray, offset: tuple[int, int]) -> np.ndarray:
    output = base.copy()
    x, y = offset
    h, w = overlay.shape[:2]
    output[y : y + h, x : x + w] = overlay
    cv2.rectangle(output, (x - 4, y - 4), (x + w + 4, y + h + 4), (30, 30, 30), 2)
    return output


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)
    TAMPERED_DIR.mkdir(parents=True, exist_ok=True)

    merchants = pd.read_csv(MERCHANTS_CSV)
    fraud_payload = "upi://pay?pa=fraudster@upi&pn=FakeStore&cu=INR"
    fraud_qr = _qr_to_image(fraud_payload, size=180)

    for _, row in merchants.iterrows():
        code = row["merchant_code"]
        name = row["merchant_name"]
        upi_id = row["upi_id"]
        payload = _make_upi_payload(name, upi_id)
        clean = _qr_to_image(payload, size=320)
        canvas = np.full((480, 480, 3), 245, dtype=np.uint8)
        canvas[80:400, 80:400] = clean
        clean_path = CLEAN_DIR / f"{code}_clean.jpg"
        cv2.imwrite(str(clean_path), canvas)

        tampered = _paste_overlay(canvas, fraud_qr, offset=(150, 150))
        tampered_path = TAMPERED_DIR / f"{code}_tampered.jpg"
        cv2.imwrite(str(tampered_path), tampered)
        print(f"Created {clean_path.name} and {tampered_path.name}")


if __name__ == "__main__":
    main()
