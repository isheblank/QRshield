# QRShield

QRShield is a prototype QR payment scanner that analyzes uploaded QR images for possible tampering and checks whether the merchant matches a trusted local database.

## What it does

- Provides a simple Streamlit-based mock scan-and-pay interface
- Detects and decodes QR codes from images
- Runs heuristic tamper analysis to flag suspicious overlays or edits
- Verifies merchant details against local merchant data
- Produces a final risk verdict: Safe, Suspicious, or High Risk

## Requirements

- Python 3.10+
- Windows users may need the ZBar library for pyzbar to work correctly

## Setup

```bash
cd C:\QRshield
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

If QR decoding fails on Windows, install the ZBar DLL bundle and make sure it is available on your PATH.

## Run the app

```bash
streamlit run app.py
```

## Optional: generate sample QR images

```bash
python scripts/generate_sample_qrs.py
```

This creates local sample images for testing. These files are not tracked in the repository by default.

## Project structure

- app.py: Streamlit entry point
- data/: merchant database and local test assets
- src/qr/: QR detection and parsing logic
- src/tamper/: tamper analysis pipeline
- src/merchant/: merchant verification logic
- src/risk/: risk scoring engine
- src/ui/: Streamlit UI helpers
- src/utils/: image and logging utilities

## Usage

1. Launch the app with Streamlit.
2. Upload a QR image or use a generated sample.
3. Click Analyze QR to review tamper findings and merchant verification results.

## Disclaimer

This project is an academic cybersecurity prototype. It does not connect to real UPI or banking systems and should not be used for real payment decisions.
