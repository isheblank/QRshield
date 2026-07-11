import sys
import time
from html import escape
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
from src.security.integrity_checker import verify_merchant_db_integrity
from src.tamper.tamper_analyzer import analyze_tampering
from src.ui.helpers import (
    inject_mobile_styles,
    render_app_header,
    render_db_integrity_card,
    render_flag_reasons,
    render_merchant_details,
    render_merchant_verification,
    render_no_qr_detected_panel,
    render_phone_layout,
    render_quick_status_cards,
    render_result_merchant_summary,
    render_risk_card,
    render_tamper_findings,
)
from src.utils.image_utils import load_image_from_upload, resize_for_processing


VALID_STATES = {
    "home",
    "scan_method",
    "camera",
    "gallery",
    "sample",
    "processing",
    "result",
    "security_report",
    "payment",
    "payment_success",
    "history",
    "settings",
}


st.set_page_config(page_title=config.APP_TITLE, page_icon=":shield:", layout="centered")
inject_mobile_styles()

merchant_db = load_merchant_db(config.MERCHANT_DB_PATH)
integrity_result = verify_merchant_db_integrity(
    config.MERCHANT_DB_PATH,
    config.MERCHANT_DB_HASH_PATH,
)


def init_state() -> None:
    defaults = {
        "app_state": "home",
        "total_scans": 0,
        "last_scan": "No scans yet",
        "selected_scan_mode": "none",
        "pending_image": None,
        "scan_result": None,
        "payment_pin": "",
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
    if st.session_state.app_state not in VALID_STATES:
        st.session_state.app_state = "home"


def reset_scan() -> None:
    st.session_state.selected_scan_mode = "none"
    st.session_state.pending_image = None
    st.session_state.scan_result = None
    st.session_state.payment_pin = ""


def navigate_home() -> None:
    reset_scan()
    st.session_state.app_state = "home"
    st.rerun()


def render_page_back_button(target_state: str) -> None:
    if st.button("← Back", use_container_width=True):
        st.session_state.app_state = target_state
        st.rerun()


def load_sample_images() -> list[Path]:
    sample_images = []
    for subfolder in ("clean", "tampered", "mixed"):
        folder = config.TEST_IMAGES_DIR / subfolder
        if folder.exists():
            sample_images.extend(sorted(folder.glob("*.png")))
            sample_images.extend(sorted(folder.glob("*.jpg")))
            sample_images.extend(sorted(folder.glob("*.jpeg")))
    return sample_images


def render_home() -> None:
    st.markdown('<div class="home-primary-action">', unsafe_allow_html=True)
    if st.button("Scan QR", type="primary", use_container_width=True):
        reset_scan()
        st.session_state.app_state = "scan_method"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)
    render_quick_status_cards(
        integrity_result,
        st.session_state.last_scan,
        st.session_state.total_scans,
    )


def render_scan_method() -> None:
    st.markdown(
        """
        <div class="scan-method-heading">
            <h2>Scan Merchant QR</h2>
            <div>Choose how you'd like to continue</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if st.button("Camera\nScan a QR using your camera", use_container_width=True):
        st.session_state.selected_scan_mode = "camera"
        st.session_state.app_state = "camera"
        st.rerun()
    if st.button("Gallery\nUpload a saved QR image", use_container_width=True):
        st.session_state.selected_scan_mode = "gallery"
        st.session_state.app_state = "gallery"
        st.rerun()
    if st.button("Demo Samples\nTest using built-in sample QR codes", use_container_width=True):
        st.session_state.selected_scan_mode = "sample"
        st.session_state.app_state = "sample"
        st.rerun()


def render_camera() -> None:
    camera_image = st.camera_input("Camera Preview")
    if st.button("Take Photo", type="primary", use_container_width=True):
        if camera_image is not None:
            st.session_state.pending_image = load_image_from_upload(camera_image)
            st.session_state.app_state = "processing"
            st.rerun()


def render_gallery() -> None:
    uploaded_file = st.file_uploader(
        "Choose from Gallery",
        type=["png", "jpg", "jpeg", "webp"],
        label_visibility="visible",
    )
    if st.button("Analyze", type="primary", use_container_width=True):
        if uploaded_file is not None:
            st.session_state.pending_image = load_image_from_upload(uploaded_file)
            st.session_state.app_state = "processing"
            st.rerun()


def render_sample() -> None:
    sample_images = load_sample_images()
    selected_sample = st.selectbox(
        "Sample selector",
        options=["None"] + [path.name for path in sample_images],
        label_visibility="visible",
    )
    if st.button("Analyze", type="primary", use_container_width=True):
        if selected_sample != "None":
            import cv2

            sample_path = next(path for path in sample_images if path.name == selected_sample)
            st.session_state.pending_image = cv2.imread(str(sample_path))
            st.session_state.app_state = "processing"
            st.rerun()


def run_scan_analysis(image):
    processed_image = resize_for_processing(image, config.MAX_PROCESSING_WIDTH)
    qr_result = detect_and_decode_qr(processed_image, margin_ratio=config.QR_MARGIN_RATIO)

    if not qr_result.qr_found:
        return {"qr_found": False, "qr_result": qr_result}

    tamper_result = analyze_tampering(qr_result.margin_crop)
    parsed_fields = extract_merchant_fields(qr_result.decoded_payload or "")
    merchant_result = verify_merchant(
        parsed_fields.get("upi_id"),
        parsed_fields.get("merchant_name"),
        merchant_db,
    )
    risk_result = assess_risk(
        qr_result,
        tamper_result,
        merchant_result,
    )
    report = build_scan_report(
        qr_result,
        parsed_fields,
        tamper_result,
        merchant_result,
        risk_result,
        integrity_result,
    )
    return {"qr_found": True, "report": report}


def is_high_risk(report: dict) -> bool:
    return str(report.get("verdict", "")).startswith("High Risk")


def payment_action_label(report: dict | None) -> str:
    if report is None:
        return "Proceed"
    if report.get("verdict") == "Safe":
        return "Proceed to Payment"
    return "Proceed Anyway"


@st.dialog("High Risk Confirmation")
def render_high_risk_confirmation(report: dict) -> None:
    st.warning(
        "This QR was marked High Risk. Review the detected issues before choosing to continue."
    )
    render_flag_reasons(report, integrity_result)
    if st.button("Proceed Anyway", type="primary", use_container_width=True):
        st.session_state.app_state = "payment"
        st.rerun()
    if st.button("Cancel", use_container_width=True):
        st.rerun()


def render_security_summary_card() -> None:
    st.markdown('<div class="security-summary-action">', unsafe_allow_html=True)
    if st.button(
        "🛡 Security Report    →",
        use_container_width=True,
    ):
        st.session_state.app_state = "security_report"
        st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def render_result_actions(report: dict | None = None) -> None:
    st.markdown('<div class="result-action-bar">', unsafe_allow_html=True)
    back_col, payment_col = st.columns([0.42, 0.58])
    with back_col:
        if st.button("← Back", use_container_width=True):
            navigate_home()
    with payment_col:
        if st.button(payment_action_label(report), type="primary", use_container_width=True):
            if report is not None and is_high_risk(report):
                render_high_risk_confirmation(report)
            elif report is None:
                reset_scan()
                st.session_state.app_state = "home"
                st.rerun()
            else:
                st.session_state.app_state = "payment"
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def render_payment_actions() -> None:
    st.markdown('<div class="result-action-bar">', unsafe_allow_html=True)
    cancel_col, confirm_col = st.columns([0.42, 0.58])
    with cancel_col:
        if st.button("Cancel", use_container_width=True):
            st.session_state.app_state = "result"
            st.rerun()
    with confirm_col:
        if st.button("Confirm Payment", type="primary", use_container_width=True):
            if is_valid_demo_pin(st.session_state.payment_pin):
                st.session_state.app_state = "payment_success"
                st.rerun()
            st.error("Enter a valid 4-digit or 6-digit PIN.")
    st.markdown("</div>", unsafe_allow_html=True)


def render_bottom_navigation(active: str) -> None:
    nav_items = [
        ("home", "Home"),
        ("history", "History"),
        ("settings", "Settings"),
    ]
    st.markdown('<div class="bottom-nav-actions">', unsafe_allow_html=True)
    columns = st.columns(3)
    for column, (state, label) in zip(columns, nav_items):
        with column:
            if st.button(label, disabled=active == state, use_container_width=True):
                st.session_state.app_state = state
                st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


def active_payment_report() -> dict | None:
    scan_result = st.session_state.scan_result
    if not scan_result or not scan_result.get("qr_found"):
        return None
    return scan_result.get("report")


def is_valid_demo_pin(pin: str) -> bool:
    return pin.isdigit() and len(pin) in {4, 6}


def render_payment() -> None:
    report = active_payment_report()
    if report is None:
        st.session_state.app_state = "home"
        st.rerun()

    merchant = escape(str(report.get("merchant_name") or "Not available"))
    upi_id = escape(str(report.get("upi_id") or "Not available"))
    amount = "INR 1.00"

    st.markdown(
        """
        <div class="scan-method-heading">
            <h2>Payment</h2>
            <div>Confirm demo payment details</div>
        </div>
        <div class="payment-demo-label">This is a demonstration. No real payment is processed.</div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
        <div class="result-identity-card">
            <div class="result-identity-title">Merchant Details</div>
            <div class="detail-line"><span class="detail-label">Merchant</span><span class="detail-value">{merchant}</span></div>
            <div class="detail-line"><span class="detail-label">UPI ID</span><span class="detail-value">{upi_id}</span></div>
        </div>
        <div class="mobile-card payment-amount">
            <div class="detail-label">Amount</div>
            <div class="payment-amount-value">{amount}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    pin = st.text_input(
        "Enter UPI PIN",
        value=st.session_state.payment_pin,
        type="password",
        max_chars=6,
        placeholder="4 or 6 digits",
    )
    st.session_state.payment_pin = pin

def render_payment_success() -> None:
    st.markdown(
        """
        <div class="payment-success-screen">
            <div>
                <div class="payment-success-icon">&#10004;</div>
                <div class="payment-success-title">Payment Successful</div>
                <div class="payment-success-subtitle">Demo Completed</div>
                <div class="muted">Returning to Home...</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    time.sleep(1.5)
    reset_scan()
    st.session_state.app_state = "home"
    st.rerun()


def render_processing() -> None:
    st.markdown('<div class="processing-screen">', unsafe_allow_html=True)
    st.markdown('<div class="processing-orb">&#9635;</div>', unsafe_allow_html=True)
    progress = st.progress(0)
    status = st.empty()
    messages = [
        "Detecting QR",
        "Parsing UPI",
        "Checking Merchant",
        "Checking Database",
        "Generating Report",
    ]
    for index, message in enumerate(messages, start=1):
        status.markdown(f"### {message}")
        progress.progress(index / len(messages))

    image = st.session_state.pending_image
    if image is None:
        st.session_state.app_state = "scan_method"
        st.rerun()

    st.session_state.scan_result = run_scan_analysis(image)
    st.session_state.total_scans += 1
    st.session_state.last_scan = "Just now"
    st.session_state.app_state = "result"
    st.markdown("</div>", unsafe_allow_html=True)
    st.rerun()


def render_result() -> None:
    scan_result = st.session_state.scan_result
    if scan_result is None:
        st.session_state.app_state = "home"
        st.rerun()

    if not scan_result.get("qr_found"):
        render_no_qr_detected_panel()
    else:
        report = scan_result["report"]
        render_risk_card(report["verdict"], report["risk_score"], report["recommendation"])
        render_result_merchant_summary(report)
        render_security_summary_card()

def render_security_report() -> None:
    scan_result = st.session_state.scan_result
    if not scan_result or not scan_result.get("qr_found"):
        st.session_state.app_state = "result"
        st.rerun()

    report = scan_result["report"]
    st.markdown(
        """
        <div class="scan-method-heading security-details-heading">
            <h2>Security Report</h2>
        </div>
        """,
        unsafe_allow_html=True,
    )

    render_merchant_details(report, disabled=not integrity_result.verified)
    render_tamper_findings(report)
    render_merchant_verification(report, disabled=not integrity_result.verified)
    render_db_integrity_card(
        integrity_result,
        title="Database Integrity",
        system_context=not integrity_result.verified,
    )
    render_flag_reasons(report, integrity_result)


def render_history() -> None:
    st.markdown(
        """
        <div class="scan-method-heading">
            <h2>History</h2>
            <div>Recent scan activity</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_quick_status_cards(
        integrity_result,
        st.session_state.last_scan,
        st.session_state.total_scans,
    )


def render_settings() -> None:
    st.markdown(
        """
        <div class="scan-method-heading">
            <h2>Settings</h2>
            <div>Application status</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    render_quick_status_cards(
        integrity_result,
        st.session_state.last_scan,
        st.session_state.total_scans,
    )


init_state()

state_renderers = {
    "home": render_home,
    "scan_method": render_scan_method,
    "camera": render_camera,
    "gallery": render_gallery,
    "sample": render_sample,
    "processing": render_processing,
    "result": render_result,
    "security_report": render_security_report,
    "payment": render_payment,
    "payment_success": render_payment_success,
    "history": render_history,
    "settings": render_settings,
}

current_state = st.session_state.app_state
bottom_action_renderers = {
    "scan_method": lambda: render_page_back_button("home"),
    "camera": lambda: render_page_back_button("scan_method"),
    "gallery": lambda: render_page_back_button("scan_method"),
    "sample": lambda: render_page_back_button("scan_method"),
    "result": lambda: render_result_actions(st.session_state.scan_result.get("report") if st.session_state.scan_result else None),
    "security_report": lambda: render_page_back_button("result"),
    "payment": render_payment_actions,
}
bottom_nav_renderer = (
    (lambda state=current_state: render_bottom_navigation(state))
    if current_state in {"home", "history", "settings"}
    else None
)
header_renderer = lambda: render_app_header()

render_phone_layout(
    state_renderers[current_state],
    header_renderer=header_renderer,
    bottom_action_renderer=bottom_action_renderers.get(current_state),
    bottom_nav_renderer=bottom_nav_renderer,
)

