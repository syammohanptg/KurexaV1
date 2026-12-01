"""
ui/app.py – Streamlit frontend
Run with:  streamlit run ui/app.py --server.port 8501
"""

import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

import streamlit as st
import requests
import json
import html
import math
from datetime import date, datetime

import config

API = config.API_BASE_URL

# ══════════════════════════════════════════════════════════════════════════════
#  PAGE CONFIG & GLOBAL CSS
# ══════════════════════════════════════════════════════════════════════════════
st.set_page_config(
    page_title="Kurexa",
    page_icon="🩺",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
/* ── Fonts ── */
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=DM+Serif+Display&display=swap');

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
}

/* ── Background ── */
.stApp {
    background: linear-gradient(135deg, #0f1117 0%, #1a1f2e 50%, #0f1117 100%);
    color: #e8eaf0;
}

/* ── Hide streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; }

/* ── Sidebar ── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #141824 0%, #1e2333 100%);
    border-right: 1px solid #2a3050;
    width: 280px !important;
}
section[data-testid="stSidebar"] * { color: #c8cfe0 !important; }
section[data-testid="stSidebar"] > div {
    padding-top: 0.25rem !important;
    padding-left: 1rem !important;
    padding-right: 1rem !important;
}
section[data-testid="stSidebar"] hr {
    margin: 0.65rem 0 !important;
    border-color: #2a3050 !important;
}

/* ── Professional app shell ── */
.block-container {
    max-width: 1500px;
    padding-top: 0.25rem !important;
    padding-bottom: 0.75rem !important;
    padding-left: 1.25rem !important;
    padding-right: 1.25rem !important;
}

/* ── Compact professional density ── */
[data-testid="stVerticalBlock"] {
    gap: 0.45rem;
}

section[data-testid="stMain"] [data-testid="stMarkdownContainer"] p {
    margin-bottom: 0.25rem;
}

[data-testid="stWidgetLabel"],
[data-testid="stWidgetLabel"] *,
[data-testid="stCheckbox"] label,
[data-testid="stCheckbox"] label *,
[data-testid="stCaptionContainer"],
[data-testid="stCaptionContainer"] *,
.stCaption,
.stCaption *,
[data-testid="stMarkdownContainer"] h3,
[data-testid="stMarkdownContainer"] h3 *,
[data-testid="stMarkdownContainer"] h4,
[data-testid="stMarkdownContainer"] h4 * {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
    font-weight: 600 !important;
}

.stTabs [data-baseweb="tab-list"] {
    min-height: 38px;
    padding: 2px;
}
.stTabs [data-baseweb="tab"] {
    height: 34px;
    padding: 6px 14px;
    font-size: 13px;
}

.stButton > button,
button[kind="secondary"] {
    background: #293449 !important;
    color: #DCE5F2 !important;
    border: 1px solid #39465D !important;
    border-radius: 10px !important;
    box-shadow: none !important;
    transition: all 0.2s ease;
}

.stButton > button:hover,
button[kind="secondary"]:hover {
    background: #35445E !important;
    color: #FFFFFF !important;
    border-color: #526783 !important;
    transform: none;
    box-shadow: none !important;
}

button[kind="primary"],
.stButton > button[kind="primary"] {
    background: #087F83 !important;
    color: #FFFFFF !important;
    border: 1px solid #10A5A0 !important;
    font-weight: 600 !important;
}

button[kind="primary"]:hover,
.stButton > button[kind="primary"]:hover {
    background: #0A918F !important;
    color: #FFFFFF !important;
    border-color: #10A5A0 !important;
}

.stButton > button:focus,
button[kind="secondary"]:focus {
    background: #087F83 !important;
    color: #FFFFFF !important;
    border-color: #10A5A0 !important;
    box-shadow: 0 0 0 1px #10A5A0 !important;
}

/* Sidebar navigation uses the same button palette and active teal state */
section[data-testid="stSidebar"] .stButton > button {
    background: #293449 !important;
    color: #DCE5F2 !important;
    border: 1px solid #39465D !important;
}

section[data-testid="stSidebar"] .stButton > button:hover {
    background: #35445E !important;
    color: #FFFFFF !important;
    border-color: #526783 !important;
}

/* ── Risk badges ── */
.badge {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 99px;
    font-size: 13px;
    font-weight: 600;
    letter-spacing: 0.5px;
}
.badge-low      { background: rgba(34,197,94,0.2);  color: #22c55e; border: 1px solid #22c55e; }
.badge-moderate { background: rgba(234,179,8,0.2);  color: #eab308; border: 1px solid #eab308; }
.badge-high     { background: rgba(239,68,68,0.2);  color: #ef4444; border: 1px solid #ef4444; }
.badge-mild     { background: rgba(34,197,94,0.15); color: #4ade80; }
.badge-moderate-sev { background: rgba(234,179,8,0.15); color: #fbbf24; }
.badge-severe   { background: rgba(239,68,68,0.15); color: #f87171; }

/* ── Progress bars ── */
.prob-bar {
    height: 8px;
    border-radius: 99px;
    background: #2a3050;
    margin: 6px 0 12px;
    overflow: hidden;
}
.prob-fill {
    height: 100%;
    border-radius: 99px;
    background: linear-gradient(90deg, #3b82f6, #8b5cf6);
}

/* ── Section headers ── */
.section-header {
    font-family: 'DM Serif Display', serif;
    font-size: 20px;
    color: #93c5fd;
    margin-bottom: 4px;
    display: flex;
    align-items: center;
    gap: 8px;
}

/* ── Hero ── */
.hero {
    text-align: center;
    padding: 32px 0 16px;
}
.hero h1 {
    font-family: 'DM Serif Display', serif;
    font-size: 42px;
    background: linear-gradient(135deg, #60a5fa, #c084fc, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    margin: 0;
}
.hero p {
    color: #94a3b8;
    font-size: 16px;
    margin-top: 8px;
}

/* ── Input area ── */
textarea {
    min-height: 112px !important;
    background: #1e2333 !important;
    border: 1px solid #3b4270 !important;
    color: #e8eaf0 !important;
    border-radius: 12px !important;
}

textarea::placeholder {
    color: #FFFFFF !important;
    -webkit-text-fill-color: #FFFFFF !important;
    opacity: 1 !important;
    font-weight: 600 !important;
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"] {
    background: #141824;
    border-radius: 12px;
    padding: 4px;
    gap: 4px;
}
.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    color: #94a3b8;
    font-weight: 500;
}
.stTabs [aria-selected="true"] {
    background: #2a3050 !important;
    color: #93c5fd !important;
}

/* ── History item ── */
.history-item {
    background: #1e2333;
    border: 1px solid #2a3050;
    border-radius: 12px;
    padding: 16px 20px;
    margin: 8px 0;
    cursor: pointer;
    transition: border-color 0.2s;
}
.history-item:hover { border-color: #3b82f6; }

/* ── Admin toggle ── */
.toggle-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 12px 0;
    border-bottom: 1px solid #2a3050;
}

/* ── Remedy category pill ── */
.cat-pill {
    display: inline-block;
    padding: 2px 10px;
    border-radius: 99px;
    font-size: 11px;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
    background: rgba(59,130,246,0.15);
    color: #60a5fa;
    margin-right: 6px;
}

.divider {
    margin: 6px 0 !important;
    height: 1px;
    background: #2a3050;
    color: #0068C9!important;
}

/* ── Profile card ── */
.profile-card {
    background: rgba(255, 255, 255, 0.05);
    border: 1px solid #2a3050;
    border-radius: 12px;
    padding: 16px;
    margin: 8px 0;
    text-align: center;
}
.profile-card div {
    margin: 4px 0;
}

/* ── Page headers ── */
.page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 6px 12px;
    margin: 0 0 5px 0;
    min-height: 48px;
    background: rgba(30,35,55,0.50);
    border: 1px solid #2a3050;
    border-radius: 10px;
}
.page-header h1 {
    font-size: 20px;
    margin: 0;
    color: #f8fafc;
}
.page-header p {
    color: #b6c2d6;
    font-size: 11px;
    margin: 2px 0 0;
}

.feature-strip {
    flex-wrap: nowrap;
    gap: 4px;
    margin-bottom: 8px;
}

.feature-strip .badge {
    padding: 3px 9px;
    font-size: 11px;
}

[data-testid="stExpander"] {
    background: rgba(30,35,55,0.62);
    border: 1px solid #2a3050;
    border-radius: 12px;
}

[data-testid="stExpander"] details summary {
    padding: 10px 14px;
}

div[data-testid="stForm"] {
    border: 1px solid #2a3050;
    background: rgba(30,35,55,0.60);
    border-radius: 14px;
    padding: 14px;
}

[data-testid="stMetric"] {
    min-height: 58px;
    padding: 7px 10px;
    background: rgba(30,35,55,0.72);
    border: 1px solid #2a3050;
    border-radius: 9px;
}

[data-testid="stMetricLabel"] {
    color: #b6c2d6;
    font-size: 11px;
}

[data-testid="stMetricValue"] {
    color: #f8fafc;
    font-size: 22px;
}

.user-table-header {
    display: grid;
    grid-template-columns: minmax(220px, 3.8fr) minmax(90px, 1.3fr) minmax(90px, 1.3fr) minmax(90px, 1.2fr);
    column-gap: 12px;
    align-items: center;
    padding: 7px 8px 6px;
    color: #ffffff;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 0.06em;
    border-bottom: 1px solid #33415f;
}

.directory-row-column {
    display: flex;
    align-items: center;
    min-height: 38px;
}

.directory-action-column {
    display: flex;
    justify-content: flex-end;
    align-items: center;
    min-height: 38px;
}

.directory-name {
    color: #ffffff;
    font-size: 13px;
    font-weight: 650;
    line-height: 1.15;
}

.directory-email {
    color: #cbd5e1;
    font-size: 11px;
    margin-top: 2px;
}

.directory-divider {
    height: 1px;
    margin: 3px 0;
    background: #2a3050;
}

.role-pill, .status-pill {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-height: 24px;
    padding: 3px 8px;
    border-radius: 999px;
    font-size: 10px;
    font-weight: 700;
    white-space: nowrap;
}

.role-admin {
    color: #fbbf24;
    background: rgba(245,158,11,0.12);
    border: 1px solid rgba(245,158,11,0.28);
}

.role-user {
    color: #93c5fd;
    background: rgba(59,130,246,0.12);
    border: 1px solid rgba(96,165,250,0.22);
}

.status-active {
    color: #4ade80;
    background: rgba(34,197,94,0.10);
    border: 1px solid rgba(34,197,94,0.22);
}

.status-disabled {
    color: #f87171;
    background: rgba(239,68,68,0.10);
    border: 1px solid rgba(239,68,68,0.22);
}

[data-testid="stHeading"] h4 {
    margin: 2px 0;
    font-size: 15px;
}

.active-nav-marker {
    display: block;
    width: 4px;
    height: 100%;
    background: #3b82f6;
    position: absolute;
    left: 0;
    top: 0;
    border-top-left-radius: 10px;
    border-bottom-left-radius: 10px;
}
</style>
""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  SESSION STATE HELPERS
# ══════════════════════════════════════════════════════════════════════════════
def init_session():
    for k, v in {
        "token": None, "is_admin": False, "full_name": "",
        "user_id": None, "page": "login", "result": None,
        "profile_completed": False, "patient_profile": None,
    }.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()


def api(method: str, path: str, **kwargs):
    headers = kwargs.pop("headers", {})
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    try:
        r = getattr(requests, method)(f"{API}{path}", headers=headers, timeout=90, **kwargs)
        return r
    except requests.exceptions.ConnectionError:
        st.error("⚠️  Cannot connect to the API. Make sure the FastAPI server is running.")
        return None
    except requests.exceptions.Timeout:
        st.error("⚠️ The API took too long to respond. Please verify FastAPI and try again.")
        return None
    except requests.exceptions.RequestException as exc:
        st.error(f"⚠️ Cannot connect to the API: {exc}")
        return None


# ══════════════════════════════════════════════════════════════════════════════
#  SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
with st.sidebar:
    st.markdown("""
    <div style='padding:8px 4px 4px 4px'>
        <div style='display:flex; align-items:center; gap:10px'>
            <span style='font-size:30px'>🩺</span>
            <div>
                <div style='font-family:"DM Serif Display",serif; font-size:21px; color:#93c5fd; line-height:1'>Kurexa</div>
                <div style='font-size:11px; color:#64748b; margin-top:4px'>Health Intelligence</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.divider()

    if st.session_state.token:
        role = "Administrator" if st.session_state.is_admin else "Patient"
        st.markdown(f"""
        <div class='profile-card'>
            <div style='font-size:13px; font-weight:600; color:#e8edf8'>👤 {st.session_state.full_name}</div>
            <div style='font-size:11px; color:#94a3b8; margin-top:3px'>● {role}</div>
        </div>
        """, unsafe_allow_html=True)

        if st.session_state.profile_completed:
            st.divider()
            nav_options = ["🔍 Symptom Check", "📋 My History"]
            if st.session_state.is_admin:
                nav_options.append("⚙️ Admin Panel")

            for opt in nav_options:
                key = opt.split()[-1].lower().replace("panel", "admin").replace("check", "check").replace("history", "history")
                is_active = st.session_state.page == key
                if is_active:
                    st.markdown("<span class='active-nav-marker'></span>", unsafe_allow_html=True)
                if st.button(opt, key=f"nav_{key}", type="primary" if is_active else "secondary"):
                    st.session_state.page = key
                    st.session_state.result = None
        else:
            st.caption("Complete the patient questionnaire to continue.")

        st.divider()
        if st.button("🚪 Logout"):
            for k in ["token", "is_admin", "full_name", "user_id", "result"]:
                st.session_state[k] = None
            st.session_state.profile_completed = False
            st.session_state.patient_profile = None
            st.session_state.intake_full_name = ""
            st.session_state.intake_age = ""
            st.session_state.intake_gender = ""
            st.session_state.intake_dob = None
            st.session_state.page = "login"
            st.rerun()
    else:
        st.markdown("*Please log in to continue.*")


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: LOGIN / REGISTER
# ══════════════════════════════════════════════════════════════════════════════
def render_login():
    st.markdown("""
    <div class='page-header'>
        <div>
            <h1>Welcome to Kurexa</h1>
            <p>Personalized symptom guidance and health insights</p>
        </div>
        <div style='font-size:30px'>🩺</div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.35, 1])
    with col2:
        tab_login, tab_reg = st.tabs(["🔑 Sign In", "📝 Register"])

        with tab_login:
            email = st.text_input("Email", key="l_email", placeholder="you@example.com")
            password = st.text_input("Password", type="password", key="l_pass")
            if st.button("Sign In", key="btn_login"):
                if email and password:
                    r = api("post", "/auth/login",
                            data={"username": email, "password": password})
                    if r and r.status_code == 200:
                        d = r.json()
                        st.session_state.token     = d["access_token"]
                        st.session_state.is_admin  = d["is_admin"]
                        st.session_state.full_name = d["full_name"]
                        st.session_state.user_id   = d["user_id"]
                        st.session_state.profile_completed = False
                        st.session_state.patient_profile = None
                        st.session_state.intake_full_name = d["full_name"]
                        st.session_state.intake_age = ""
                        st.session_state.intake_gender = ""
                        st.session_state.intake_dob = None
                        st.session_state.page      = "intake"
                        st.rerun()
                    else:
                        msg = r.json().get("detail", "Login failed") if r else "Connection error"
                        st.error(f"❌ {msg}")

        with tab_reg:
            st.markdown("<br>", unsafe_allow_html=True)
            r_name  = st.text_input("Full Name", key="r_name")
            r_email = st.text_input("Email", key="r_email")
            r_pass  = st.text_input("Password", type="password", key="r_pass")
            if st.button("Create Account", key="btn_reg"):
                if r_email and r_pass:
                    r = api("post", "/auth/register",
                            json={"email": r_email, "password": r_pass, "full_name": r_name})
                    if r and r.status_code == 201:
                        st.success("✅ Account created! Please sign in.")
                    else:
                        msg = r.json().get("detail", "Registration failed") if r else "Connection error"
                        st.error(f"❌ {msg}")

        st.markdown("""
        <div style='text-align:center; color:#475569; font-size:12px; margin-top:16px'>
            Default admin: admin@kurexa.com / Admin@123
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: PATIENT QUESTIONNAIRE
# ══════════════════════════════════════════════════════════════════════════════
def render_intake():
    st.markdown("""
    <div class='page-header'>
        <div>
            <h1>Before we begin</h1>
            <p>Please complete a few details before describing your symptoms</p>
        </div>
        <div style='font-size:28px'>📝</div>
    </div>
    """, unsafe_allow_html=True)
    st.caption("These details are kept only in this browser session; they are not saved to your account.")

    with st.form("patient_intake_form"):
        full_name = st.text_input("Full name", key="intake_full_name")
        age_text = st.text_input("Age", placeholder="Enter your age in years", key="intake_age")
        gender = st.text_input(
            "Gender",
            placeholder="Enter your gender, or write 'Prefer not to say'",
            key="intake_gender",
        )
        dob = st.date_input(
            "Date of birth",
            value=None,
            min_value=date(1900, 1, 1),
            max_value=date.today(),
            key="intake_dob",
        )
        submitted = st.form_submit_button("Continue to symptom check", type="primary")

    if not submitted:
        return

    errors = []
    if not full_name.strip():
        errors.append("Enter your full name.")
    try:
        age = int(age_text.strip())
        if not 0 <= age <= 120:
            errors.append("Enter an age between 0 and 120.")
    except ValueError:
        age = None
        errors.append("Enter your age as a whole number.")
    if not gender.strip():
        errors.append("Enter your gender or choose not to say.")
    if dob is None:
        errors.append("Enter your date of birth.")

    if errors:
        for error in errors:
            st.error(error)
        return

    st.session_state.full_name = full_name.strip()
    st.session_state.patient_profile = {
        "full_name": full_name.strip(),
        "age": age,
        "gender": gender.strip(),
        "date_of_birth": dob.isoformat(),
    }
    st.session_state.profile_completed = True
    st.session_state.page = "check"
    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  RESULT RENDERER
# ══════════════════════════════════════════════════════════════════════════════
def sev_badge(sev: str) -> str:
    s = (sev or "").lower()
    cls = {"mild": "badge-mild", "moderate": "badge-moderate-sev",
           "severe": "badge-severe"}.get(s, "badge-mild")
    return f'<span class="badge {cls}">{sev or "—"}</span>'


def risk_card(level: str, explanation: str):
    cfg = {
        "low":      ("🟢", "Low Risk", "card-accent-green",  "badge-low",      "#22c55e"),
        "moderate": ("🟡", "Moderate", "card-accent-yellow", "badge-moderate", "#eab308"),
        "high":     ("🔴", "High Risk","card-accent-red",    "badge-high",     "#ef4444"),
    }
    icon, label, card_cls, badge_cls, color = cfg.get(
        (level or "low").lower(), cfg["low"])
    st.markdown(f"""
    <div class='card {card_cls}'>
        <div class='section-header'>{icon} Risk & Urgency Indicator</div>
        <div style='margin-top:12px'>
            <span class='badge {badge_cls}'>{label}</span>
            <p style='color:#94a3b8; margin-top:12px; margin-bottom:0'>{explanation or ""}</p>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_condition_pie(conditions: list):
    palette = ["#A7C7E7", "#A8D5BA", "#F6D186", "#F2A7A0", "#C9B6E4"]
    chart_items = []
    for index, condition in enumerate(conditions):
        try:
            percentage = float(condition.get("probability", 0))
        except (TypeError, ValueError):
            continue
        if not math.isfinite(percentage) or not 0 < percentage <= 100:
            continue
        chart_items.append({
            "name": str(condition.get("name") or "Unknown"),
            "percentage": percentage,
            "label": f"{percentage:g}%",
            "color": palette[index % len(palette)],
        })

    if not chart_items:
        st.info("No valid condition percentages were returned for a chart.")
        return {}

    center_x, center_y, radius = 150, 135, 105
    total = sum(item["percentage"] for item in chart_items)
    svg_parts = [
        '<svg viewBox="0 0 300 270" role="img" aria-label="Possible conditions pie chart" '
        'style="display:block;width:100%;max-width:380px;height:auto;margin:auto">'
    ]

    if len(chart_items) == 1:
        item = chart_items[0]
        svg_parts.append(
            f'<circle cx="{center_x}" cy="{center_y}" r="{radius}" fill="{item["color"]}">'
            f'<title>{html.escape(item["name"])}: {item["label"]}</title></circle>'
        )
        svg_parts.append(
            f'<text x="{center_x}" y="{center_y}" text-anchor="middle" dominant-baseline="central" '
            f'fill="black" font-size="16" font-weight="700">{item["label"]}</text>'
        )
    else:
        start_angle = -math.pi / 2
        for item in chart_items:
            sweep = 2 * math.pi * item["percentage"] / total
            end_angle = start_angle + sweep
            start_x = center_x + radius * math.cos(start_angle)
            start_y = center_y + radius * math.sin(start_angle)
            end_x = center_x + radius * math.cos(end_angle)
            end_y = center_y + radius * math.sin(end_angle)
            large_arc = 1 if sweep > math.pi else 0
            svg_parts.append(
                f'<path d="M {center_x} {center_y} L {start_x:.3f} {start_y:.3f} '
                f'A {radius} {radius} 0 {large_arc} 1 {end_x:.3f} {end_y:.3f} Z" '
                f'fill="{item["color"]}">'
                f'<title>{html.escape(item["name"])}: {item["label"]}</title></path>'
            )
            mid_angle = start_angle + sweep / 2
            label_radius = radius * 0.58
            label_x = center_x + label_radius * math.cos(mid_angle)
            label_y = center_y + label_radius * math.sin(mid_angle)
            font_size = 12 if sweep < 0.7 else 15
            svg_parts.append(
                f'<text x="{label_x:.3f}" y="{label_y:.3f}" text-anchor="middle" '
                f'dominant-baseline="central" fill="black" font-size="{font_size}" '
                f'font-weight="700">{item["label"]}</text>'
            )
            start_angle = end_angle

    svg_parts.append("</svg>")
    st.markdown("".join(svg_parts), unsafe_allow_html=True)
    st.caption(
        "Each colored slice is labeled with that condition's reported estimate. "
        "Slice sizes are normalized for display; estimates may overlap and need not total 100%."
    )
    return [palette[index % len(palette)] for index in range(len(conditions))]


def render_result(data: dict):
    result   = data.get("result", {})
    features = data.get("features", [])

    # ── Risk indicator (top, full width) ────────────────────────────────────
    if "risk_indicator" in features and result.get("risk_level"):
        risk_card(result["risk_level"], result.get("risk_explanation", ""))

    # ── Conditions + Remedies side by side ───────────────────────────────────
    show_cond = "possible_conditions" in features and result.get("possible_conditions")
    show_rem  = "home_remedies" in features and result.get("home_remedies")

    if show_cond or show_rem:
        col_l, col_r = st.columns(2) if (show_cond and show_rem) else (st.columns(1)[0], None), None
        if show_cond and show_rem:
            col_l, col_r = st.columns(2)
        elif show_cond:
            col_l = st.columns(1)[0]; col_r = None
        else:
            col_r = st.columns(1)[0]; col_l = None

    if show_cond:
        with col_l:
            st.markdown("<div class='card card-accent-blue'>", unsafe_allow_html=True)
            st.markdown("<div class='section-header'>🧬 Possible Conditions</div>", unsafe_allow_html=True)
            condition_colors = render_condition_pie(result["possible_conditions"])
            for index, cond in enumerate(result["possible_conditions"]):
                prob = cond.get("probability", 0)
                condition_name = str(cond.get("name") or "Unknown")
                condition_color = condition_colors[index]
                st.markdown(f"""
                <div style='margin-top:14px'>
                    <div style='display:flex; justify-content:space-between; align-items:center'>
                        <b style='color:#e2e8f0'><span style='color:{condition_color}'>●</span> {html.escape(condition_name)}</b>
                        {sev_badge(cond.get('severity'))}
                    </div>
                    <div style='color:#94a3b8; font-size:13px; margin:4px 0'>{cond.get('description','')}</div>
                    <div style='display:flex; align-items:center; gap:10px'>
                        <div class='prob-bar' style='flex:1'>
                            <div class='prob-fill' style='width:{prob}%'></div>
                        </div>
                        <span style='font-size:13px; color:#60a5fa; font-weight:600; min-width:36px'>{prob}%</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    if show_rem:
        cat_colors = {
            "hydration": "#06b6d4", "diet": "#22c55e", "sleep": "#8b5cf6",
            "herbal": "#f59e0b", "exercise": "#ec4899",
        }
        with col_r:
            st.markdown("<div class='card card-accent-teal'>", unsafe_allow_html=True)
            st.markdown("<div class='section-header'>🌿 Home Remedies</div>", unsafe_allow_html=True)
            for rem in result["home_remedies"]:
                cat   = (rem.get("category") or "").lower()
                color = cat_colors.get(cat, "#60a5fa")
                st.markdown(f"""
                <div style='margin-top:12px; padding:12px; background:rgba(255,255,255,0.03);
                            border-radius:10px; border-left:3px solid {color}'>
                    <span class='cat-pill' style='background:rgba(99,102,241,0.15); color:{color}'>{cat}</span>
                    <span style='font-size:13px; color:#e2e8f0'>{rem.get('remedy','')}</span>
                    <div style='font-size:11px; color:#64748b; margin-top:4px'>
                        ⏱ Try for: {rem.get('duration','—')}
                    </div>
                </div>
                """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    # ── Doctor Recommendations ───────────────────────────────────────────────
    if "doctor_recommendations" in features and result.get("doctor_recommendations"):
        st.markdown("<div class='card card-accent-purple'>", unsafe_allow_html=True)
        st.markdown("<div class='section-header'>👨‍⚕️ Recommended Specialists</div>", unsafe_allow_html=True)
        for doc in result["doctor_recommendations"]:
            nearby = doc.get("nearby_doctors") or []
            st.markdown(f"""
            <div style='margin-top:14px'>
                <b style='color:#c4b5fd'>{doc.get('specialist_type','')}</b>
                <p style='color:#94a3b8; font-size:13px; margin:4px 0'>{doc.get('reason','')}</p>
            """, unsafe_allow_html=True)
            if nearby:
                st.markdown("<div style='margin-top:8px'>", unsafe_allow_html=True)
                for d in nearby:
                    st.markdown(f"""
                    <div style='font-size:12px; color:#94a3b8; padding:4px 0'>
                        📍 <b>{d.get('name','')}</b> — {d.get('address','')}
                        {"⭐ "+str(d.get('rating')) if d.get('rating') else ""}
                    </div>
                    """, unsafe_allow_html=True)
                st.markdown("</div>", unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: SYMPTOM CHECK
# ══════════════════════════════════════════════════════════════════════════════
def render_check():
    st.markdown("""
    <div class='page-header'>
        <div>
            <h1>Symptom Check</h1>
            <p>Describe your symptoms to receive an AI-assisted overview</p>
        </div>
        <div style='font-size:28px'>🔍</div>
    </div>
    """, unsafe_allow_html=True)

    # Fetch enabled features for preview
    feat_r = api("get", "/features")
    enabled = [f["key"] for f in (feat_r.json() if feat_r else [])] if feat_r and feat_r.ok else []
    if not enabled:
        st.warning("⚠️ No features are currently enabled. Contact the administrator.")
        return

    feat_labels = {
        "possible_conditions": "🧬 Conditions",
        "home_remedies": "🌿 Remedies",
        "doctor_recommendations": "👨‍⚕️ Doctors",
        "risk_indicator": "🚦 Risk Level",
        "history_tracking": "📋 History",
    }
    pills = " ".join([f'<span class="badge badge-low" style="margin:2px">{feat_labels.get(f,f)}</span>'
                      for f in enabled if f != "history_tracking"])
    st.markdown(f"<div class='feature-strip'><span style='color:#64748b;font-size:12px'>Enabled:</span>{pills}</div>", unsafe_allow_html=True)

    symptoms = st.text_area(
        "Describe your symptoms",
        height=140,
        placeholder="e.g. I have had a headache for 2 days, mild fever around 99°F, sore throat, and feeling tired...",
        key="symptoms_input",
    )
    duration_text = st.text_input(
        "How many days have you had these symptoms?",
        placeholder="Enter 0 if they started today (for example, 3)",
        key="symptom_duration_days",
    )
    no_previous_health_issues = st.checkbox(
        "i dont have previous health issues",
        key="no_previous_health_issues",
    )
    previous_health_issues = st.text_area(
        "Previous health issues",
        height=110,
        placeholder=(
            "Describe any relevant diagnoses, such as high blood pressure, "
            "diabetes, or heart conditions."
        ),
        key="previous_health_issues",
        disabled=no_previous_health_issues,
        max_chars=5000,
    )
    st.caption(
        "Your symptom details and health history are sent to the configured AI service "
        "and saved with this symptom check."
    )

    st.markdown("<div style='margin-top:2px'></div>", unsafe_allow_html=True)
    # Location payload fields are retained here for later integration:
    # "location_name": location_name,
    # "latitude": lat if lat != 0.0 else None,
    # "longitude": lng if lng != 0.0 else None,

    action_col = st.columns([1])[0]
    with action_col:
        if st.button("🔍 Analyze Symptoms", key="btn_analyze"):
            if not symptoms.strip():
                st.warning("Please describe your symptoms first.")
            else:
                try:
                    duration_days = int(duration_text.strip())
                    if not 0 <= duration_days <= 36500:
                        raise ValueError
                except ValueError:
                    st.warning("Enter symptom duration as a whole number from 0 to 36500 days.")
                else:
                    health_history = (
                        "None reported"
                        if no_previous_health_issues
                        else previous_health_issues.strip()
                    )
                    if not health_history:
                        st.warning("Describe previous health issues or select the no-issues option.")
                    else:
                        with st.spinner("🤖 Consulting AI health model..."):
                            payload = {
                                "symptoms": symptoms.strip(),
                                "symptom_duration_days": duration_days,
                                "previous_health_issues": health_history,
                            }
                            r = api("post", "/symptom-check", json=payload)
                            if r and r.status_code == 200:
                                st.session_state.result = r.json()
                                st.success("✅ Analysis complete!")
                            else:
                                msg = r.json().get("detail", "Analysis failed") if r else "Connection error"
                                st.error(f"❌ {msg}")

    if st.session_state.result:
        st.markdown("<div class='divider'></div>", unsafe_allow_html=True)
        st.markdown("### 📊 Analysis Results")
        render_result(st.session_state.result)


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: HISTORY
# ══════════════════════════════════════════════════════════════════════════════
def render_history():
    st.markdown("""
    <div class='page-header'>
        <div><h1>Health History</h1><p>Review previous symptom checks and risk summaries</p></div>
        <div style='font-size:28px'>📋</div>
    </div>
    """, unsafe_allow_html=True)

    r = api("get", "/history")
    if not r or not r.ok:
        st.error("Failed to load history.")
        return

    checks = r.json()
    if not checks:
        st.info("No symptom checks yet. Head to the Symptom Check page to get started.")
        return

    # Summary metrics
    total   = len(checks)
    highs   = sum(1 for c in checks if (c.get("risk_level") or "").lower() == "high")
    mods    = sum(1 for c in checks if (c.get("risk_level") or "").lower() == "moderate")
    col1, col2, col3 = st.columns(3)
    col1.metric("Total Checks", total)
    col2.metric("🔴 High Risk",  highs)
    col3.metric("🟡 Moderate",   mods)

    st.divider()

    for check in checks:
        risk = (check.get("risk_level") or "low").lower()
        risk_badge = {
            "low": "🟢 Low", "moderate": "🟡 Moderate", "high": "🔴 High"
        }.get(risk, "—")

        top_cond = check["conditions"][0]["name"] if check.get("conditions") else "—"
        date_str = check["created_at"][:10]
        time_str = check["created_at"][11:16]

        with st.expander(
            f"**{date_str} {time_str}** — {top_cond}  |  Risk: {risk_badge}"
        ):
            st.markdown(f"**Symptoms:** {check['symptoms']}")
            st.markdown(f"**Location:** {check.get('location','—')}")

            if check.get("conditions"):
                st.markdown("**Conditions identified:**")
                for cond in check["conditions"]:
                    sev = cond.get("severity", "")
                    st.markdown(
                        f"- **{cond['name']}** — {cond['probability']}% match  "
                        f"| Severity: {sev}"
                    )

            if st.button("View Full Details", key=f"detail_{check['id']}"):
                detail_r = api("get", f"/history/{check['id']}")
                if detail_r and detail_r.ok:
                    full = detail_r.json()
                    st.session_state.result = {
                        "features": ["possible_conditions","home_remedies",
                                     "doctor_recommendations","risk_indicator"],
                        "result": full.get("result", {}),
                    }
                    st.session_state.page = "check"
                    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
#  PAGE: ADMIN PANEL
# ══════════════════════════════════════════════════════════════════════════════
def render_admin():
    st.markdown("""
    <div class='page-header'>
        <div><h1>Administration</h1><p>Manage application features and user access</p></div>
    </div>
    """, unsafe_allow_html=True)

    tab_feat, tab_users = st.tabs(["🎛️ Feature Flags", "👥 User Management"])

    # ── Feature Flags ──────────────────────────────────────────────────────────
    with tab_feat:
        st.markdown("### Enable / Disable AI response features")
        st.caption("Only enabled features will be included in the GPT prompt and shown to users.")

        r = api("get", "/features")
        if not r or not r.ok:
            st.error("Failed to load features."); return

        features = r.json()
        for feat in features:
            col_label, col_toggle = st.columns([4, 1])
            with col_label:
                st.markdown(f"**{feat['label']}**  \n`{feat['key']}`")
            with col_toggle:
                new_val = st.toggle("", value=feat["enabled"], key=f"flag_{feat['key']}")
                if new_val != feat["enabled"]:
                    patch = api("patch", f"/admin/features/{feat['key']}",
                                json={"is_enabled": new_val})
                    if patch and patch.ok:
                        st.success(f"Updated {feat['key']}")
                        st.rerun()

    # ── User Management ────────────────────────────────────────────────────────
    with tab_users:
        st.markdown("#### Manage Users")

        ur = api("get", "/admin/users")
        if not ur or not ur.ok:
            st.error("Failed to load users.")
            return

        users = ur.json()
        active_count = sum(1 for u in users if u["is_active"])
        admin_count = sum(1 for u in users if u["is_admin"])

        metric1, metric2, metric3 = st.columns(3)
        metric1.metric("Total Users", len(users))
        metric2.metric("Active", active_count)
        metric3.metric("Administrators", admin_count)

        search_col, create_col = st.columns([4.5, 1.2])
        with search_col:
            search = st.text_input("Search", placeholder="Name or email", key="admin_user_search", label_visibility="collapsed")
        with create_col:
            open_create = st.button("＋ Create", use_container_width=True, key="open_create_user")

        if open_create:
            st.session_state["show_create_user"] = True

        if st.session_state.get("show_create_user", False):
            with st.container():
                c1, c2, c3 = st.columns([1.4, 1.8, 1.5])
                with c1:
                    nu_name = st.text_input("Full Name", key="nu_name")
                with c2:
                    nu_email = st.text_input("Email", key="nu_email")
                with c3:
                    nu_pass = st.text_input("Temporary Password", type="password", key="nu_pass")

                c4, c5, c6 = st.columns([1.5, 1, 3])
                with c4:
                    nu_admin = st.checkbox("Administrator", key="nu_admin")
                with c5:
                    if st.button("Create", use_container_width=True, key="btn_create_user"):
                        if nu_email and nu_pass:
                            cr = api("post", "/admin/users", json={
                                "email": nu_email,
                                "password": nu_pass,
                                "full_name": nu_name,
                                "is_admin": nu_admin,
                            })
                            if cr and cr.status_code == 201:
                                st.session_state["show_create_user"] = False
                                st.success("User created.")
                                st.rerun()
                            else:
                                msg = cr.json().get("detail", "Could not create user") if cr else "Connection error"
                                st.error(msg)
                        else:
                            st.warning("Email and password required.")
                with c6:
                    if st.button("Cancel", use_container_width=True, key="cancel_create_user"):
                        st.session_state["show_create_user"] = False
                        st.rerun()

        term = (search or "").strip().lower()
        filtered = [u for u in users if term in (u["email"] or "").lower()
                    or term in (u["full_name"] or "").lower()]

        st.markdown("""
        <div class='user-table-header'>
            <div>USER</div>
            <div>ROLE</div>
            <div>STATUS</div>
            <div style='text-align:right'>ACTION</div>
        </div>
        """, unsafe_allow_html=True)

        if not filtered:
            st.info("No users found.")
        else:
            for u in filtered:
                name = u["full_name"] or u["email"]
                role = "Administrator" if u["is_admin"] else "User"
                status = "Active" if u["is_active"] else "Disabled"
                role_class = "role-admin" if u["is_admin"] else "role-user"
                status_class = "status-active" if u["is_active"] else "status-disabled"

                col_name, col_role, col_status, col_action = st.columns([3.8, 1.3, 1.3, 1.2])
                with col_name:
                    st.markdown(
                        f"<div class='directory-name'>{name}</div><div class='directory-email'>{u['email']} · ID #{u['id']}</div>",
                        unsafe_allow_html=True,
                    )
                with col_role:
                    st.markdown(f"<div class='directory-row-column'><span class='{role_class} role-pill'>{role}</span></div>", unsafe_allow_html=True)
                with col_status:
                    st.markdown(f"<div class='directory-row-column'><span class='{status_class} status-pill'>● {status}</span></div>", unsafe_allow_html=True)
                with col_action:
                    action = "Disable" if u["is_active"] else "Enable"
                    if st.button(action, use_container_width=True, key=f"toggle_user_{u['id']}"):
                        tr = api("patch", f"/admin/users/{u['id']}/toggle")
                        if tr and tr.ok:
                            st.rerun()
                        else:
                            st.error("Status update failed.")
                st.markdown("<div class='directory-divider'></div>", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
#  ROUTER
# ══════════════════════════════════════════════════════════════════════════════
if not st.session_state.token:
    render_login()
elif not st.session_state.profile_completed:
    render_intake()
elif st.session_state.page == "check":
    render_check()
elif st.session_state.page == "history":
    render_history()
elif st.session_state.page == "admin" and st.session_state.is_admin:
    render_admin()
else:
    render_check()
