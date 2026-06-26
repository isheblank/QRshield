import streamlit as st

from src.utils.draw_utils import bgr_to_rgb


def render_risk_card(verdict: str, risk_score: float, recommendation: str) -> None:
    if verdict.startswith("High Risk"):
        st.error(f"**{verdict}** — Risk score: {risk_score:.0%}")
    elif verdict == "Suspicious":
        st.warning(f"**{verdict}** — Risk score: {risk_score:.0%}")
    else:
        st.success(f"**{verdict}** — Risk score: {risk_score:.0%}")
    st.info(recommendation)


def render_merchant_details(report: dict) -> None:
    st.markdown("**Merchant Details**")
    st.write(f"- Merchant: {report.get('merchant_name') or 'Not available'}")
    st.write(f"- UPI ID: {report.get('upi_id') or 'Not available'}")
    st.write(f"- Payload type: {report.get('payload_type') or 'unknown'}")
    st.write(f"- Verification: {report.get('verification_message')}")


def render_tamper_findings(report: dict) -> None:
    st.markdown("**Tamper Analysis**")
    st.write(f"- Tamper score: {report.get('tamper_score', 0):.0%}")
    st.write(f"- Tamper label: {report.get('tamper_label', 'Low')}")
    reasons = report.get("tamper_reasons") or []
    for reason in reasons:
        st.write(f"- {reason}")


def render_qr_detection(report: dict) -> None:
    st.markdown("**QR Detection**")
    st.write(f"- QR found: {'Yes' if report.get('qr_found') else 'No'}")
    payload = report.get("decoded_payload")
    if payload:
        st.code(payload, language="text")


def render_annotated_image(image, title: str = "Annotated Scan") -> None:
    st.markdown(f"**{title}**")
    st.image(bgr_to_rgb(image), use_container_width=True)
