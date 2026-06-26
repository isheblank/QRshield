# QRShield

Mock UPI scanner prototype that detects possible QR overlay tampering and verifies merchant details against a trusted local database.

## Features

- Streamlit-based mock Scan & Pay UI
- QR detection and decoding (pyzbar + OpenCV fallback)
- Heuristic tamper analysis (contour, border, shadow, corner checks)
- Merchant verification from `data/merchants.csv`
- Final risk verdict: Safe / Suspicious / High Risk

## Setup

```bash
cd C:\QRshield
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

### Windows note (pyzbar)

pyzbar requires the ZBar library. If QR decoding fails after install, download the ZBar DLL bundle for Windows and ensure it is on your PATH, or install via:

```bash
pip install pyzbar[scripts]
```

## Generate sample QR images

```bash
python scripts/generate_sample_qrs.py
```

This creates test QR images in `data/test_images/clean/` and `data/test_images/tampered/`.

## Run the app

```bash
streamlit run app.py
```

## Project structure

```
app.py                 # Streamlit entry point
data/                  # Merchant DB and test images
src/qr/                # QR detection and UPI parsing
src/tamper/            # Tamper analysis pipeline
src/merchant/          # Merchant DB and verification
src/risk/              # Risk scoring engine
src/ui/                # Streamlit UI helpers
src/utils/             # Image and logging utilities
```

## Demo workflow

1. Upload a merchant QR image (or use a generated sample).
2. Click **Analyze QR**.
3. Review tamper findings, merchant match status, and final verdict.

## Disclaimer

This is an academic cybersecurity prototype. It does not connect to real UPI or banking systems and should not be used for actual payment decisions.
