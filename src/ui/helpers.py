from html import escape
from collections.abc import Callable

import streamlit as st

from src.utils.draw_utils import bgr_to_rgb


ICONS = {
    "alert": "&#9888;",
    "bell": "&#128276;",
    "camera": "&#128247;",
    "database": "&#128451;",
    "history": "&#128338;",
    "home": "&#8962;",
    "merchant": "&#127970;",
    "menu": "&#9776;",
    "qr": "&#9635;",
    "risk": "&#128721;",
    "scan": "&#9635;",
    "settings": "&#9881;",
    "shield": "&#128737;",
    "spark": "&#10022;",
}


def inject_mobile_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --qr-bg: #050914;
            --qr-phone: #08111f;
            --qr-panel: #101b2e;
            --qr-panel-soft: #14223a;
            --qr-border: rgba(255, 255, 255, 0.10);
            --qr-muted: #9aa8bd;
            --qr-text: #f7fbff;
            --qr-green: #35d886;
            --qr-yellow: #f4c84b;
            --qr-red: #ff5368;
            --qr-blue: #62a8ff;
        }

        .stApp {
            background: #07090D;
            color: var(--qr-text);
        }

        .block-container {
            max-width: 430px;
            width: calc(100vw - 1.2rem);
            margin: 1rem auto 1.5rem;
            padding: 0.8rem 0.9rem 1rem;
            background: #0F1115;
            border: 1px solid rgba(255, 255, 255, 0.10);
            border-radius: 28px;
            box-shadow:
                0 24px 64px rgba(0, 0, 0, 0.52),
                0 0 0 1px rgba(255, 255, 255, 0.025);
            overflow: hidden;
            min-height: 850px;
        }

        header, [data-testid="stToolbar"], [data-testid="stDecoration"],
        #MainMenu, footer {
            visibility: hidden;
            height: 0;
        }

        .mobile-app {
            display: none;
        }

        .mobile-status-bar {
            flex: 0 0 auto;
            display: flex;
            align-items: center;
            justify-content: space-between;
            min-height: 1.65rem;
            padding: 0 0.25rem 0.25rem;
            color: rgba(247, 251, 255, 0.9);
            font-size: 0.74rem;
            font-weight: 800;
        }

        .mobile-header {
            flex: 0 0 auto;
        }

        .mobile-content {
            flex: 1 1 auto;
            min-height: 0;
            overflow-y: auto;
            overflow-x: hidden;
            padding: 0.75rem 0.1rem;
            scrollbar-width: thin;
            scrollbar-color: rgba(98, 168, 255, 0.36) transparent;
        }

        .mobile-bottom-action,
        .mobile-bottom-nav {
            flex: 0 0 auto;
        }

        .mobile-bottom-action {
            padding-top: 0.5rem;
        }

        .mobile-bottom-nav {
            padding-top: 0.45rem;
        }

        .mobile-bottom-action {
            padding-top: 0.5rem;
        }

        .mobile-bottom-nav {
            padding-top: 0.45rem;
        }

        .app-header {
            display: flex;
            align-items: center;
            justify-content: flex-start;
            gap: 0.65rem;
            margin: 0 0 0.45rem;
        }

        .simple-app-header {
            justify-content: flex-start;
            margin: 0.15rem 0 0.35rem;
        }

        .brand-lockup {
            display: flex;
            align-items: center;
            gap: 0.65rem;
            min-width: 0;
        }

        .brand-mark, .icon-button, .quick-icon, .card-icon {
            display: grid;
            place-items: center;
            background: rgba(255, 255, 255, 0.065);
            border: 1px solid var(--qr-border);
        }

        .brand-mark {
            width: 2.55rem;
            height: 2.55rem;
            border-radius: 0.8rem;
            color: #22d3ee;
            font-size: 1.25rem;
            background: linear-gradient(135deg, #0b8cff, #00d7ff);
            border-color: rgba(0, 215, 255, 0.34);
        }

        .brand-title {
            font-size: 1.35rem;
            line-height: 1;
            margin: 0;
            font-weight: 900;
            letter-spacing: 0;
        }

        .brand-subtitle {
            color: #8f9fb6;
            font-size: 0.9rem;
            margin-top: 0.24rem;
            font-weight: 600;
            white-space: nowrap;
        }

        .icon-button {
            width: 2.35rem;
            height: 2.35rem;
            border-radius: 50%;
            color: var(--qr-text);
            font-size: 1rem;
            flex: 0 0 auto;
        }

        .hero-card, .mobile-card, .risk-banner, .info-panel, .protect-card {
            border: 1px solid var(--qr-border);
            border-radius: 24px;
            box-shadow: 0 16px 34px rgba(0, 0, 0, 0.24);
        }

        .hero-card {
            padding: 1.65rem 1.15rem;
            margin-bottom: 1rem;
            background:
                linear-gradient(145deg, rgba(24, 34, 47, 0.96), rgba(13, 19, 29, 0.98));
        }

        .home-scan-card {
            margin: 1.2rem 0 1.05rem;
        }

        .hero-kicker {
            color: var(--qr-blue);
            font-size: 0.78rem;
            font-weight: 850;
            margin-bottom: 0.35rem;
        }

        .hero-title {
            font-size: 1.55rem;
            font-weight: 950;
            margin: 0 0 0.35rem;
            letter-spacing: 0;
        }

        .hero-copy {
            color: #d5deec;
            margin: 0 0 1rem;
            font-size: 0.94rem;
            line-height: 1.45;
        }

        .scan-pad {
            border-radius: 22px;
            padding: 0.1rem 1rem;
            text-align: center;
            background: transparent;
            border: 0;
            box-shadow: none;
        }

        .scan-icon {
            width: 4.1rem;
            height: 4.1rem;
            display: grid;
            place-items: center;
            margin: 0 auto 0.7rem;
            border-radius: 1.35rem;
            background: rgba(8, 27, 38, 0.86);
            border: 1px solid #018bff;
            box-shadow: 0 0 22px rgba(0, 214, 255, 0.22);
            font-size: 1.9rem;
            color: #17d8ff;
        }

        .scan-pad strong {
            display: block;
            font-size: 1.08rem;
            margin-bottom: 0.2rem;
        }

        .scan-pad div:last-child {
            color: rgba(255, 255, 255, 0.82);
            font-size: 0.86rem;
        }

        .section-title {
            font-size: 1rem;
            font-weight: 850;
            margin: 1.05rem 0 0.65rem;
        }

        div[data-testid="stFileUploader"] {
            background: rgba(18, 34, 58, 0.92);
            border: 1px dashed rgba(98, 168, 255, 0.48);
            border-radius: 22px;
            padding: 0.75rem;
            margin-bottom: 0.45rem;
        }

        div[data-testid="stFileUploader"] section {
            background: transparent;
            border: 0;
            padding: 0.2rem;
        }

        div[data-testid="stFileUploader"] small {
            color: var(--qr-muted);
        }

        .stButton > button {
            border: 0;
            border-radius: 20px;
            min-height: 3.15rem;
            font-weight: 850;
            color: var(--qr-text);
            background: rgba(28, 35, 48, 0.94);
            box-shadow: none;
            border: 1px solid rgba(255, 255, 255, 0.08);
        }

        .stButton > button:hover {
            color: var(--qr-text);
            border: 1px solid rgba(0, 214, 255, 0.24);
            transform: translateY(-1px);
        }

        .home-primary-action .stButton > button {
            min-height: 12.6rem;
            padding: 7.25rem 1rem 2.1rem;
            margin: 0 0 1.05rem;
            border-radius: 24px;
            background:
                linear-gradient(145deg, rgba(24, 34, 47, 0.96), rgba(13, 19, 29, 0.98));
            border: 1px solid var(--qr-border);
            box-shadow: 0 16px 34px rgba(0, 0, 0, 0.24);
            color: var(--qr-text);
            font-size: 1.08rem;
            position: relative;
        }

        .home-primary-action .stButton > button::before {
            content: "▦";
            position: absolute;
            left: 50%;
            top: 1.7rem;
            transform: translateX(-50%);
            width: 4.1rem;
            height: 4.1rem;
            display: grid;
            place-items: center;
            border-radius: 1.35rem;
            background: rgba(8, 27, 38, 0.86);
            border: 1px solid #018bff;
            box-shadow: 0 0 22px rgba(0, 214, 255, 0.22);
            color: #17d8ff;
            font-size: 1.9rem;
            line-height: 1;
        }

        .home-primary-action .stButton > button::after {
            content: "Scan before you pay";
            position: absolute;
            left: 0;
            right: 0;
            bottom: 1.35rem;
            color: rgba(255, 255, 255, 0.82);
            font-size: 0.86rem;
            font-weight: 600;
        }

        .security-summary-action {
            margin: 0.75rem 0 0.2rem;
        }

        .security-summary-action .stButton > button {
            justify-content: flex-start;
            min-height: 4.9rem;
            padding: 0.85rem 0.95rem;
            border-radius: 18px;
            background: rgba(15, 28, 48, 0.86);
            border: 1px solid var(--qr-border);
            color: #edf5ff;
            text-align: left;
            white-space: pre-line;
            line-height: 1.45;
        }

        .security-details-heading {
            margin: 0.15rem 0 0.8rem;
        }

        .quick-grid {
            display: grid;
            grid-template-columns: 1fr;
            gap: 0.65rem;
            margin-bottom: 1rem;
        }

        .quick-card {
            min-height: 4.5rem;
            border-radius: 20px;
            padding: 0.78rem 0.9rem;
            background: rgba(24, 31, 44, 0.94);
            border: 1px solid var(--qr-border);
            display: flex;
            gap: 0.62rem;
            align-items: center;
            justify-content: space-between;
        }

        .quick-icon {
            width: 2.15rem;
            height: 2.15rem;
            flex: 0 0 auto;
            border-radius: 0.82rem;
            font-size: 1.06rem;
        }

        .quick-label {
            color: #f7fbff;
            font-size: 0.86rem;
            font-weight: 850;
            margin-bottom: 0.18rem;
        }

        .quick-value {
            color: #8f9fb6;
            font-size: 0.74rem;
            font-weight: 600;
        }

        .status-pill {
            border-radius: 999px;
            padding: 0.32rem 0.54rem;
            font-size: 0.58rem;
            font-weight: 900;
            letter-spacing: 0;
            white-space: nowrap;
        }

        .status-pill.safe {
            color: #35d886;
            background: rgba(53, 216, 134, 0.14);
        }

        .status-pill.info {
            color: #62a8ff;
            background: rgba(98, 168, 255, 0.14);
        }

        .status-pill.warn, .status-pill.danger {
            color: #f4c84b;
            background: rgba(244, 200, 75, 0.14);
        }

        .safe { color: var(--qr-green); }
        .warn { color: var(--qr-yellow); }
        .danger { color: var(--qr-red); }
        .info { color: var(--qr-blue); }
        .muted { color: var(--qr-muted); }

        .protect-card {
            padding: 0.9rem;
            background: linear-gradient(135deg, rgba(24, 142, 91, 0.28), rgba(20, 82, 104, 0.24));
            border-color: rgba(53, 216, 134, 0.24);
            margin: 0.9rem 0;
        }

        .protect-title {
            font-weight: 850;
            margin-bottom: 0.25rem;
        }

        .mobile-preview img {
            border-radius: 22px;
            border: 1px solid var(--qr-border);
        }

        .screen-title {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin: 0.4rem 0 0.95rem;
        }

        .scan-method-top {
            display: flex;
            align-items: center;
            margin: 1.2rem 0 1rem;
        }

        .scan-method-brand {
            display: flex;
            align-items: center;
            gap: 0.65rem;
        }

        .scan-method-heading {
            margin: 0 0 1rem;
        }

        .scan-method-heading h2 {
            margin: 0 0 0.35rem;
            font-size: 1.55rem;
            line-height: 1.15;
            font-weight: 950;
        }

        .scan-method-heading div {
            color: #a9b6ca;
            font-size: 0.9rem;
        }

        .scan-method-heading ~ div[data-testid="stButton"] > button {
            min-height: 5.35rem;
            justify-content: flex-start;
            text-align: left;
            padding: 1rem 1.05rem;
            margin: 0.35rem 0;
            border-radius: 18px;
            background: #1c222e;
            border: 1px solid rgba(255, 255, 255, 0.08);
            color: var(--qr-text);
            white-space: pre-line;
            line-height: 1.55;
        }

        .processing-screen {
            min-height: 32rem;
            display: grid;
            align-content: center;
            gap: 1rem;
            text-align: center;
        }

        .processing-orb {
            width: 5rem;
            height: 5rem;
            display: grid;
            place-items: center;
            margin: 0 auto;
            border-radius: 1.5rem;
            background: rgba(8, 27, 38, 0.86);
            border: 1px solid #018bff;
            box-shadow: 0 0 22px rgba(0, 214, 255, 0.22);
            color: #17d8ff;
            font-size: 2rem;
        }

        .screen-title h2 {
            margin: 0;
            font-size: 1.16rem;
            text-align: center;
            flex: 1;
        }

        .risk-banner {
            padding: 1.3rem 1rem;
            text-align: center;
            margin-bottom: 0.75rem;
            background: linear-gradient(145deg, rgba(18, 30, 53, 0.96), rgba(8, 16, 30, 0.98));
        }

        .risk-banner.safe-risk {
            border-color: rgba(53, 216, 134, 0.38);
            background: linear-gradient(150deg, rgba(22, 120, 72, 0.30), rgba(8, 16, 30, 0.98));
        }

        .risk-banner.warn-risk {
            border-color: rgba(244, 200, 75, 0.40);
            background: linear-gradient(150deg, rgba(132, 96, 12, 0.30), rgba(8, 16, 30, 0.98));
        }

        .risk-banner.danger-risk {
            border-color: rgba(255, 83, 104, 0.42);
            background: linear-gradient(150deg, rgba(132, 22, 47, 0.40), rgba(8, 16, 30, 0.98));
        }

        .risk-icon {
            width: 4.25rem;
            height: 4.25rem;
            display: grid;
            place-items: center;
            margin: 0 auto 0.8rem;
            border-radius: 50%;
            font-size: 2rem;
            background: rgba(255, 255, 255, 0.10);
            border: 1px solid rgba(255, 255, 255, 0.11);
        }

        .risk-label {
            margin: 0;
            font-size: 1.75rem;
            font-weight: 950;
            letter-spacing: 0;
        }

        .risk-subtitle {
            color: #d8e2ef;
            margin: 0.25rem 0 0.7rem;
            font-weight: 750;
        }

        .risk-score {
            width: 5rem;
            height: 5rem;
            display: grid;
            place-items: center;
            margin: 0.2rem auto 0.7rem;
            border-radius: 50%;
            font-size: 1.3rem;
            font-weight: 950;
            border: 0.42rem solid currentColor;
        }

        .risk-note {
            color: #d9e2ef;
            font-size: 0.9rem;
            line-height: 1.45;
            margin: 0.5rem 0 0;
        }

        .mobile-card, .info-panel {
            padding: 0.95rem;
            margin: 0.65rem 0;
            background: linear-gradient(145deg, rgba(18, 30, 53, 0.96), rgba(10, 18, 33, 0.96));
        }

        .result-identity-card {
            padding: 0.88rem 0.95rem;
            margin: 0.65rem 0 0.78rem;
            border: 1px solid var(--qr-border);
            border-radius: 20px;
            background: rgba(24, 31, 44, 0.94);
        }

        .result-identity-title {
            color: var(--qr-muted);
            font-size: 0.76rem;
            font-weight: 800;
            margin-bottom: 0.5rem;
        }

        .card-row {
            display: flex;
            align-items: flex-start;
            gap: 0.78rem;
        }

        .card-icon {
            width: 2.55rem;
            height: 2.55rem;
            border-radius: 0.95rem;
            font-size: 1.18rem;
            flex: 0 0 auto;
        }

        .card-title {
            font-weight: 850;
            margin: 0 0 0.24rem;
            font-size: 0.98rem;
        }

        .card-status {
            font-weight: 850;
            margin-bottom: 0.3rem;
        }

        .card-body {
            color: #cbd6e6;
            font-size: 0.88rem;
            line-height: 1.45;
            overflow-wrap: anywhere;
        }

        .detail-line {
            display: flex;
            justify-content: space-between;
            gap: 0.8rem;
            padding: 0.34rem 0;
            border-bottom: 1px solid rgba(255, 255, 255, 0.06);
        }

        .detail-line:last-child {
            border-bottom: 0;
        }

        .detail-label {
            color: var(--qr-muted);
            flex: 0 0 auto;
        }

        .detail-value {
            text-align: right;
            color: #edf5ff;
        }

        .mobile-list {
            margin: 0.35rem 0 0;
            padding-left: 1.05rem;
            color: #d7e0ee;
        }

        .mobile-list li {
            margin: 0.28rem 0;
        }

        .payload-box {
            margin-top: 0.6rem;
            padding: 0.65rem;
            border-radius: 14px;
            background: rgba(0, 0, 0, 0.25);
            color: #dce8f8;
            font-size: 0.76rem;
            overflow-wrap: anywhere;
        }

        .info-panel {
            border-color: rgba(98, 168, 255, 0.34);
            background: linear-gradient(145deg, rgba(26, 71, 129, 0.34), rgba(10, 18, 33, 0.96));
        }

        .bottom-nav-actions {
            margin: 0 -0.1rem;
            padding: 0.52rem;
            border-radius: 24px;
            background: rgba(12, 24, 43, 0.94);
            border: 1px solid var(--qr-border);
            backdrop-filter: blur(14px);
        }

        .bottom-nav-actions .stButton > button {
            min-height: 2.75rem;
            border-radius: 18px;
            font-size: 0.72rem;
            padding: 0.35rem;
        }

        .bottom-nav-actions .stButton > button:disabled {
            color: var(--qr-green);
            opacity: 1;
        }

        .result-action-bar {
            z-index: 5;
            margin: 0 -0.1rem;
            padding: 0.55rem;
            border-radius: 24px;
            background: rgba(12, 24, 43, 0.96);
            border: 1px solid var(--qr-border);
            backdrop-filter: blur(14px);
        }

        .result-action-bar .stButton > button {
            min-height: 2.85rem;
            border-radius: 18px;
        }

        .result-action-bar div[data-testid="column"]:last-child .stButton > button {
            background: linear-gradient(135deg, #2f8cff, #16c7df);
            color: #031018;
        }

        .payment-demo-label {
            margin: 0.55rem 0 0.85rem;
            padding: 0.62rem 0.75rem;
            border-radius: 16px;
            color: #f4c84b;
            background: rgba(244, 200, 75, 0.12);
            border: 1px solid rgba(244, 200, 75, 0.24);
            font-size: 0.82rem;
            font-weight: 850;
            text-align: center;
        }

        .payment-amount {
            margin: 0.8rem 0;
            text-align: center;
        }

        .payment-amount-value {
            font-size: 2.15rem;
            font-weight: 950;
            line-height: 1.1;
        }

        .payment-success-screen {
            min-height: 38rem;
            display: grid;
            place-items: center;
            text-align: center;
        }

        .payment-success-icon {
            width: 5rem;
            height: 5rem;
            display: grid;
            place-items: center;
            margin: 0 auto 1rem;
            border-radius: 50%;
            color: #03100a;
            background: #35d886;
            font-size: 2.4rem;
            font-weight: 950;
        }

        .payment-success-title {
            font-size: 1.45rem;
            font-weight: 950;
            margin-bottom: 0.35rem;
        }

        .payment-success-subtitle {
            color: #d5deec;
            font-weight: 750;
            margin-bottom: 0.4rem;
        }

        .nav-item {
            text-align: center;
            color: #cbd6e6;
            font-size: 0.67rem;
        }

        .nav-icon {
            display: block;
            font-size: 1.15rem;
            margin-bottom: 0.12rem;
        }

        .nav-scan {
            width: 3.65rem;
            height: 3.65rem;
            display: grid;
            place-items: center;
            margin: -1.18rem auto 0.1rem;
            border-radius: 50%;
            background: linear-gradient(135deg, #35d886, #27b875);
            box-shadow: 0 12px 28px rgba(53, 216, 134, 0.28);
            color: #03100a;
            font-size: 1.35rem;
            font-weight: 900;
        }

        .stJson {
            border-radius: 18px;
            overflow: hidden;
        }

        @media (max-width: 420px) {
            .block-container {
                padding: 0.45rem 0.45rem 1.4rem;
            }

            .mobile-app {
                border-radius: 28px;
                padding: 0.8rem 0.72rem 0.95rem;
            }

            .quick-grid {
                gap: 0.5rem;
            }

            .quick-card {
                padding: 0.68rem;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_phone_layout(
    content_renderer: Callable[[], None],
    *,
    header_renderer: Callable[[], None] | None = None,
    bottom_action_renderer: Callable[[], None] | None = None,
    bottom_nav_renderer: Callable[[], None] | None = None,
) -> None:
    st.markdown(
        """
        <div class="mobile-status-bar">
            <span>9:41</span>
            <span>5G&nbsp;&nbsp;Wi-Fi&nbsp;&nbsp;&#9679;</span>
        </div>
        """,
        unsafe_allow_html=True,
    )
    if header_renderer is not None:
        st.markdown('<div class="mobile-header">', unsafe_allow_html=True)
        header_renderer()
        st.markdown("</div>", unsafe_allow_html=True)
    content_renderer()
    if bottom_action_renderer is not None:
        st.markdown('<div class="mobile-bottom-action">', unsafe_allow_html=True)
        bottom_action_renderer()
        st.markdown("</div>", unsafe_allow_html=True)
    if bottom_nav_renderer is not None:
        st.markdown('<div class="mobile-bottom-nav">', unsafe_allow_html=True)
        bottom_nav_renderer()
        st.markdown("</div>", unsafe_allow_html=True)


def render_app_header(show_chrome: bool = True) -> None:
    st.markdown(
        f"""
        <div class="app-header">
            <div class="brand-lockup">
                <div class="brand-mark">{ICONS["shield"]}</div>
                <div>
                    <h1 class="brand-title">QRShield</h1>
                    <div class="brand-subtitle">Secure Scan. Safe Payment.</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_home_hero() -> None:
    st.markdown(
        f"""
        <div class="hero-card home-scan-card">
            <div class="scan-pad">
                <div class="scan-icon">{ICONS["qr"]}</div>
                <strong>Scan QR</strong>
                <div>Scan before you pay</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_quick_status_cards(integrity_result, last_scan: str, total_scans: int) -> None:
    integrity_class = "safe" if integrity_result.verified else "danger"
    integrity_value = "Updated 2 mins ago" if integrity_result.verified else "Integrity check failed"
    integrity_pill = "SECURE" if integrity_result.verified else "ALERT"
    system_value = "Ready" if integrity_result.verified else "Attention"
    system_class = "safe" if integrity_result.verified else "warn"
    system_detail = "All monitoring systems active" if integrity_result.verified else "Security needs attention"
    last_scan_detail = escape(last_scan)
    last_scan_pill = "SAFE" if last_scan != "No scans yet" else "READY"

    st.markdown(
        f"""
        <div class="quick-grid">
            <div class="quick-card">
                <div class="card-row">
                    <div class="quick-icon {system_class}">{ICONS["spark"]}</div>
                    <div><div class="quick-label">Security Status</div><div class="quick-value">{system_detail}</div></div>
                </div>
                <div class="status-pill {system_class}">{system_value.upper()}</div>
            </div>
            <div class="quick-card">
                <div class="card-row">
                    <div class="quick-icon info">{ICONS["database"]}</div>
                    <div><div class="quick-label">Trusted Database</div><div class="quick-value">{integrity_value}</div></div>
                </div>
                <div class="status-pill {integrity_class}">{integrity_pill}</div>
            </div>
            <div class="quick-card">
                <div class="card-row">
                    <div class="quick-icon muted">{ICONS["history"]}</div>
                    <div><div class="quick-label">Last Scan</div><div class="quick-value">{last_scan_detail}</div></div>
                </div>
                <div class="status-pill safe">{last_scan_pill}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_result_header() -> None:
    st.markdown(
        """
        <div class="screen-title">
            <div class="icon-button">&#8592;</div>
            <h2>Scan Result</h2>
            <div class="icon-button">&#8599;</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _risk_variant(verdict: str) -> tuple[str, str, str, str]:
    if verdict.startswith("High Risk"):
        return "danger-risk", "danger", ICONS["risk"], "High Risk"
    if verdict == "Suspicious":
        return "warn-risk", "warn", ICONS["alert"], "Suspicious"
    return "safe-risk", "safe", ICONS["shield"], "Safe"


def render_risk_card(verdict: str, risk_score: float, recommendation: str) -> None:
    banner_class, text_class, icon, label = _risk_variant(verdict)
    subtitle = (
        "Fraud indicators detected"
        if label == "High Risk"
        else "Review before paying"
        if label == "Suspicious"
        else "Payment destination looks safe"
    )
    st.markdown(
        f"""
        <div class="risk-banner {banner_class}">
            <div class="risk-icon {text_class}">{icon}</div>
            <h2 class="risk-label {text_class}">{label}</h2>
            <div class="risk-subtitle">{subtitle}</div>
            <div class="risk-score {text_class}">{risk_score:.0%}</div>
            <p class="risk-note">{escape(recommendation)}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_no_qr_detected_panel() -> None:
    st.markdown(
        f"""
        <div class="info-panel">
            <div class="card-row">
                <div class="card-icon info">{ICONS["qr"]}</div>
                <div>
                    <div class="card-title">No QR Code Detected</div>
                    <div class="card-body">
                        No valid QR code could be detected in the uploaded image.<br><br>
                        Upload or capture a clearer merchant QR to run fraud checks.
                    </div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_result_merchant_summary(report: dict) -> None:
    merchant = escape(str(report.get("merchant_name") or "Not available"))
    upi_id = escape(str(report.get("upi_id") or "Not available"))
    st.markdown(
        f"""
        <div class="result-identity-card">
            <div class="result-identity-title">Payment Destination</div>
            <div class="detail-line"><span class="detail-label">Merchant</span><span class="detail-value">{merchant}</span></div>
            <div class="detail-line"><span class="detail-label">UPI ID</span><span class="detail-value">{upi_id}</span></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_mobile_status_card(
    icon: str,
    title: str,
    status: str,
    variant: str,
    body: str | None = None,
) -> None:
    body_html = f'<div class="card-body">{body}</div>' if body else ""
    html = (
        f'<div class="mobile-card"><div class="card-row">'
        f'<div class="card-icon {variant}">{icon}</div>'
        f'<div><div class="card-title">{escape(title)}</div>'
        f'<div class="card-status {variant}">{escape(status)}</div>'
        f"{body_html}</div></div></div>"
    )
    st.markdown(html, unsafe_allow_html=True)


def render_qr_detection(report: dict) -> None:
    found = bool(report.get("qr_found"))
    status = "QR Code Found" if found else "No QR detected"
    variant = "safe" if found else "danger"
    payload = report.get("decoded_payload")
    body = ""
    if payload:
        body = f'<div class="payload-box">{escape(payload)}</div>'
    render_mobile_status_card(ICONS["qr"], "QR Detection", status, variant, body)


def render_merchant_details(report: dict, disabled: bool = False) -> None:
    merchant = escape(str(report.get("merchant_name") or "Not available"))
    upi_id = escape(str(report.get("upi_id") or "Not available"))
    payload_type = escape(str(report.get("payload_type") or "unknown"))
    if disabled:
        status = "Verification Disabled"
        variant = "warn"
        verification = "Trusted merchant database integrity must be restored before merchant identity can be trusted."
    else:
        status = "Details Extracted"
        variant = "info"
        verification = escape(str(report.get("verification_message") or "Awaiting verification."))

    body = (
        f'<div class="detail-line"><span class="detail-label">Merchant</span><span class="detail-value">{merchant}</span></div>'
        f'<div class="detail-line"><span class="detail-label">UPI ID</span><span class="detail-value">{upi_id}</span></div>'
        f'<div class="detail-line"><span class="detail-label">Payload</span><span class="detail-value">{payload_type}</span></div>'
        f'<div class="payload-box">{verification}</div>'
    )
    render_mobile_status_card(ICONS["merchant"], "Merchant Information", status, variant, body)


def render_merchant_verification(report: dict, disabled: bool = False) -> None:
    if disabled:
        render_mobile_status_card(
            ICONS["shield"],
            "Merchant Verification",
            "Disabled",
            "warn",
            "Trusted records may have been modified, so merchant identity verification cannot be trusted.",
        )
        return

    merchant_match = report.get("merchant_match")
    if merchant_match is True:
        render_mobile_status_card(ICONS["shield"], "Merchant Verification", "Merchant Matched", "safe")
    elif merchant_match is False:
        render_mobile_status_card(ICONS["shield"], "Merchant Verification", "Merchant Not Matched", "danger")
    else:
        render_mobile_status_card(ICONS["shield"], "Merchant Verification", "No Trusted Match", "warn")


def render_tamper_findings(report: dict) -> None:
    tamper_score = report.get("tamper_score", 0)
    tamper_label = report.get("tamper_label", "Low")
    reasons = report.get("tamper_reasons") or []
    variant = "danger" if tamper_score >= 0.70 else "warn" if tamper_score >= 0.40 else "safe"
    status = f"{tamper_label} tamper signal"
    reason_html = "".join(f"<li>{escape(str(reason))}</li>" for reason in reasons)
    body = f"Tamper score: {tamper_score:.0%}"
    if reason_html:
        body += f'<ul class="mobile-list">{reason_html}</ul>'
    render_mobile_status_card(ICONS["alert"], "Tamper Analysis", status, variant, body)


def render_db_integrity_card(
    integrity_result,
    title: str = "System Integrity",
    system_context: bool = False,
) -> None:
    if integrity_result.verified:
        render_mobile_status_card(ICONS["database"], title, "Verified", "safe", escape(integrity_result.message))
        return

    if system_context:
        body = (
            "Trusted merchant database integrity verification failed.<br><br>"
            "Merchant verification has been disabled because trusted records may have been modified."
        )
    else:
        body = (
            "<strong>Security Alert</strong><br><br>"
            "The trusted merchant database integrity verification has failed.<br><br>"
            "Trusted merchant records may have been modified without authorization.<br><br>"
            "Merchant identity verification cannot be trusted until the database integrity has been restored."
        )
    render_mobile_status_card(ICONS["database"], title, "FAILED", "danger", body)


def render_flag_reasons(report: dict, integrity_result) -> None:
    reasons = []
    if report.get("merchant_match") is False:
        reasons.append("Merchant details do not match the trusted record.")
    elif report.get("merchant_match") is None:
        reasons.append("Merchant was not found in the trusted database.")

    if report.get("tamper_score", 0) >= 0.40:
        reasons.append("QR image shows visual tamper indicators.")

    reasons.extend(str(reason) for reason in report.get("tamper_reasons") or [])

    if not integrity_result.verified:
        reasons.append("Trusted merchant database integrity verification failed.")

    if not reasons:
        reasons.append("No major fraud indicators were found in this scan.")

    items = "".join(f"<li>{escape(reason)}</li>" for reason in reasons)
    st.markdown(
        f"""
        <div class="mobile-card">
            <div class="card-row">
                <div class="card-icon info">{ICONS["risk"]}</div>
                <div>
                    <div class="card-title">Why was this flagged?</div>
                    <ul class="mobile-list">{items}</ul>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_annotated_image(image, title: str = "Annotated Scan") -> None:
    st.markdown(f'<div class="section-title">{escape(title)}</div>', unsafe_allow_html=True)
    st.markdown('<div class="mobile-preview">', unsafe_allow_html=True)
    st.image(bgr_to_rgb(image), use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)
