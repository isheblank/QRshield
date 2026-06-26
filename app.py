import sys
from pathlib import Path

import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src import config
from src.merchant.merchant_db import load_merchant_db
from src.merchant.verifier import verify_merchant
from src.qr.qr_detector import detect_and_decode_qr
from src.qr.qr_parser import extract_merchant_fields
from src.risk.risk_engine import assess_risk, build_scan_report
from src.tamper.tamper_analyzer import analyze_tampering
from src.ui.helpers import (
    render_annotated_image,
    render_merchant_details,
    render_qr_detection,
    render_risk_card,
    render_tamper_findings,
)
from src.utils.draw_utils import draw_qr_box, draw_tamper_warning
from src.utils.image_utils import load_image_from_upload, resize_for_processing


st.set_page_config(page_title=config.APP_TITLE, page_icon="🛡️", layout="wide")

st.title(f"🛡️ {config.APP_TITLE}")
st.caption("Mock UPI scanner prototype for QR overlay fraud detection")
st.write(config.APP_TAGLINE)

merchant_db = load_merchant_db(config.MERCHANT_DB_PATH)

col_input, col_info = st.columns([2, 1])

with col_input:
    uploaded_file = st.file_uploader(
        "Upload merchant QR image",
        type=["png", "jpg", "jpeg", "webp"],
    )
    use_camera = st.checkbox("Use webcam capture", value=False)
    camera_image = st.camera_input("Capture QR with webcam") if use_camera else None

with col_info:
    st.markdown("**Trusted merchants (demo DB)**")
    for record in merchant_db.all_records():
        st.write(f"- {record.merchant_name} — `{record.upi_id}`")

sample_dir = config.TEST_IMAGES_DIR
sample_images = []
for subfolder in ("clean", "tampered", "mixed"):
    folder = sample_dir / subfolder
    if folder.exists():
        sample_images.extend(sorted(folder.glob("*.png")))
        sample_images.extend(sorted(folder.glob("*.jpg")))
        sample_images.extend(sorted(folder.glob("*.jpeg")))

selected_sample = None
if sample_images:
    selected_sample = st.selectbox(
        "Or choose a sample test image",
        options=["None"] + [path.name for path in sample_images],
    )

analyze_clicked = st.button("Analyze QR", type="primary", use_container_width=True)

image = None
if uploaded_file is not None:
    image = load_image_from_upload(uploaded_file)
elif camera_image is not None:
    image = load_image_from_upload(camera_image)
elif selected_sample and selected_sample != "None":
    sample_path = next(path for path in sample_images if path.name == selected_sample)
    import cv2

    image = cv2.imread(str(sample_path))

if image is not None:
    st.subheader("Scan Preview")
    st.image(image[:, :, ::-1], caption="Uploaded image", use_container_width=True)

if analyze_clicked:
    if image is None:
        st.error("Please upload, capture, or select a QR image first.")
    else:
        with st.spinner("Analyzing QR for tampering and merchant verification..."):
            processed_image = resize_for_processing(image, config.MAX_PROCESSING_WIDTH)
            qr_result = detect_and_decode_qr(processed_image, margin_ratio=config.QR_MARGIN_RATIO)

            tamper_result = analyze_tampering(qr_result.margin_crop)
            parsed_fields = extract_merchant_fields(qr_result.decoded_payload or "")
            merchant_result = verify_merchant(
                parsed_fields.get("upi_id"),
                parsed_fields.get("merchant_name"),
                merchant_db,
            )
            risk_result = assess_risk(qr_result, tamper_result, merchant_result)
            report = build_scan_report(
                qr_result,
                parsed_fields,
                tamper_result,
                merchant_result,
                risk_result,
            )

        st.subheader("Scan Result Dashboard")
        render_risk_card(report["verdict"], report["risk_score"], report["recommendation"])

        card1, card2, card3, card4 = st.columns(4)
        with card1:
            render_qr_detection(report)
        with card2:
            render_merchant_details(report)
        with card3:
            render_tamper_findings(report)
        with card4:
            st.markdown("**Risk Summary**")
            st.write(f"- Overall risk: {report['risk_score']:.0%}")
            st.write(f"- Merchant match: {report.get('merchant_match')}")
            st.write(f"- Tamper detected: {tamper_result.tamper_detected}")

        if qr_result.bbox is not None:
            annotated = draw_qr_box(processed_image, qr_result.bbox, label="Detected QR")
            if tamper_result.tamper_detected:
                annotated = draw_tamper_warning(
                    annotated,
                    qr_result.bbox,
                    label="Suspicious overlay indicators",
                )
            render_annotated_image(annotated, title="Annotated Output")

        with st.expander("Full structured report"):
            st.json(report)

st.divider()
st.caption(
    "QRShield is a proof-of-concept mock UPI scanner. It does not process real payments "
    "and does not guarantee fraud detection."
)
