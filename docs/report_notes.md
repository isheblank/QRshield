# QRShield Report Notes

## Architecture

User uploads QR image -> QR detection/decoding -> tamper heuristics -> merchant verification -> risk engine -> Streamlit result dashboard.

## Tamper checks

1. Contour / double rectangle detection
2. Border alignment and asymmetric gaps
3. Shadow / edge discontinuity around QR margin
4. Corner irregularity scoring

## Risk rules

- High Risk: strong tamper score, merchant mismatch, or both
- Suspicious: medium tamper score or unknown merchant
- Safe: low tamper score and merchant match

## Evaluation

Track QR decode success, tamper true/false positives, merchant match accuracy, and end-to-end verdict quality on your demo dataset in `data/test_images/`.
