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
from datetime import date, datetime, timedelta, timezone

import config

API = config.API_BASE_URL
IST = timezone(timedelta(hours=5, minutes=30))

INTAKE_BASIC_QUESTIONS = {
    "symptom_onset": (
        "When did the symptom start?",
        ["Today", "1–2 days ago", "3–7 days ago", "1–2 weeks ago", "More than 2 weeks ago"],
    ),
    "pain_description": (
        "How would you describe the pain (if applicable)?",
        ["Dull", "Sharp", "Throbbing", "Burning", "Cramping", "Not applicable"],
    ),
    "symptom_locations": (
        "Where do you experience the symptom?",
        ["Head", "Chest", "Abdomen", "Back", "Arms", "Legs", "Throat", "Whole body", "Other"],
    ),
    "triggers": (
        "Does anything trigger the symptom?",
        ["Physical activity", "Eating", "Sleeping", "Stress", "Weather changes", "No known trigger"],
    ),
    "relief_factors": (
        "Does anything make the symptom better?",
        ["Rest", "Drinking water", "Medication", "Eating", "Nothing helps", "Not applicable"],
    ),
    "symptom_trend": (
        "How is the symptom changing?",
        ["Improving", "Staying the same", "Getting worse"],
    ),
    "taking_medication": (
        "Are you currently taking any medication?",
        ["Yes", "No"],
    ),
}

SYMPTOM_CATEGORY_QUESTIONS = {
    "flu_like_symptoms": (
        "Flu-like symptoms",
        [
            "Mild fever (99°F–100.4°F / 37.2°C–38°C)",
            "High fever (above 100.4°F / 38°C)",
            "Chills and shivering",
            "Extreme fatigue or weakness",
            "Dehydration, excessive thirst, or dry mouth",
            "Body aches and muscle pain",
            "Night sweats",
            "Unexplained weight loss",
            "Loss of appetite",
            "None of the above",
        ],
    ),
    "respiratory_ent_symptoms": (
        "Respiratory & ENT (ear, nose, and throat)",
        [
            "Dry cough",
            "Wet or productive cough (with phlegm)",
            "Sore or scratchy throat",
            "Runny or stuffy nose, or sneezing",
            "Shortness of breath or difficulty breathing",
            "Wheezing",
            "Loss of taste or smell",
            "Earache or ear discharge",
            "Hoarse voice",
            "None of the above",
        ],
    ),
    "digestive_symptoms": (
        "Digestive & gastrointestinal",
        [
            "Nausea",
            "Vomiting",
            "Diarrhea or loose stools",
            "Constipation",
            "Abdominal pain or stomach cramps",
            "Bloating or gas",
            "Heartburn or acid reflux",
            "Difficulty swallowing",
            "Blood in stool or dark stools",
            "None of the above",
        ],
    ),
    "neurological_symptoms": (
        "Neurological & head",
        [
            "Mild to moderate headache",
            "Severe or throbbing headache (migraine)",
            "Dizziness or lightheadedness",
            "Vertigo (room-spinning sensation)",
            "Numbness or tingling in limbs",
            "Memory loss or confusion",
            "Blurred or double vision",
            "Sensitivity to light or sound",
            "Difficulty sleeping (insomnia)",
            "None of the above",
        ],
    ),
    "cardiovascular_symptoms": (
        "Cardiovascular & chest",
        [
            "Chest pain or tightness",
            "Heart palpitations (racing or fluttering heart)",
            "Swelling in legs, ankles, or feet",
            "Fainting or near-fainting spells",
            "Cold hands and feet",
            "None of the above",
        ],
    ),
    "musculoskeletal_symptoms": (
        "Musculoskeletal (joints & bones)",
        [
            "Lower back pain",
            "Neck or shoulder stiffness",
            "Joint pain (knees, wrists, hips, etc.)",
            "Swollen or red joints",
            "Muscle cramps or spasms",
            "Limited range of motion",
            "None of the above",
        ],
    ),
    "skin_allergy_symptoms": (
        "Skin, hair & allergies",
        [
            "Itchy skin or hives",
            "Redness or skin rash",
            "Dry, flaky, or peeling skin",
            "Swelling of lips, face, or eyes",
            "New or changing mole or skin spot",
            "Boils, blisters, or pus-filled bumps",
            "Excessive hair fall",
            "None of the above",
        ],
    ),
    "urinary_reproductive_symptoms": (
        "Urinary & reproductive",
        [
            "Pain or burning during urination",
            "Frequent urination",
            "Blood in urine",
            "Lower pelvic or groin pain",
            "Dark urine or infrequent urination",
            "Irregular or painful menstruation",
            "Unusual discharge",
            "None of the above",
        ],
    ),
    "mental_health_symptoms": (
        "Mental health & mood",
        [
            "Persistent sadness or low mood",
            "Excessive worry or anxiety",
            "Panic attacks",
            "Sudden mood swings",
            "Lack of motivation or focus",
            "Chronic stress or burnout",
            "None of the above",
        ],
    ),
}

INTAKE_TEXT_QUESTIONS = {
    "allergies": "Do you have any known allergies?",
    "medical_conditions": "Do you have any existing medical conditions?",
    "symptom_description": "Describe your symptoms",
}


def default_symptom_answers():
    multi_select_questions = {"symptom_locations", "triggers", "relief_factors"}
    answers = {
        key: [] if key in multi_select_questions else ""
        for key in INTAKE_BASIC_QUESTIONS
    }
    answers.update({key: [] for key in SYMPTOM_CATEGORY_QUESTIONS})
    answers.update({key: "" for key in INTAKE_TEXT_QUESTIONS})
    return answers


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
        "symptom_step": 1,
    }.items():
        if k not in st.session_state:
            st.session_state[k] = v
    symptom_answers = default_symptom_answers()
    saved_answers = st.session_state.get("symptom_answers")
    if isinstance(saved_answers, dict):
        symptom_answers.update(saved_answers)
    multi_select_questions = (
        {"symptom_locations", "triggers", "relief_factors"}
        | set(SYMPTOM_CATEGORY_QUESTIONS)
    )
    for key in multi_select_questions:
        if not isinstance(symptom_answers.get(key), list):
            symptom_answers[key] = []
    st.session_state.symptom_answers = symptom_answers

init_session()


def api(method: str, path: str, **kwargs):
    headers = kwargs.pop("headers", {})
    timeout = kwargs.pop("timeout", (5, 90))
    read_timeout = timeout[1] if isinstance(timeout, tuple) else timeout
    if st.session_state.token:
        headers["Authorization"] = f"Bearer {st.session_state.token}"
    try:
        r = getattr(requests, method)(
            f"{API}{path}", headers=headers, timeout=timeout, **kwargs
        )
        return r
    except requests.exceptions.ConnectionError as exc:
        st.error(f"⚠️ Cannot connect to the API at {API}{path}: {exc}")
        return None
    except requests.exceptions.Timeout:
        st.error(
            f"⚠️ The API request to {API}{path} timed out after {read_timeout} seconds. "
            "Please try again."
        )
        return None
    except requests.exceptions.RequestException as exc:
        st.error(f"⚠️ The API request to {API}{path} failed: {exc}")
        return None


def save_step_one_answers():
    answers = dict(st.session_state.symptom_answers)
    for key in INTAKE_BASIC_QUESTIONS:
        answers[key] = st.session_state.get(f"symptom_step1_{key}", "")
    for key in SYMPTOM_CATEGORY_QUESTIONS:
        answers[key] = list(st.session_state.get(f"symptom_step1_{key}", []))
    st.session_state.symptom_answers = answers


def save_step_two_answers():
    answers = dict(st.session_state.symptom_answers)
    for key in INTAKE_TEXT_QUESTIONS:
        answers[key] = st.session_state.get(f"symptom_step2_{key}", "").strip()
    st.session_state.symptom_answers = answers


def format_questionnaire_answer(value):
    if isinstance(value, list):
        return ", ".join(str(item) for item in value) or "Not provided"
    return str(value) if value else "Not provided"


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
            st.caption("Complete your Personal Information to continue.")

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
            st.session_state.symptom_answers = default_symptom_answers()
            st.session_state.symptom_step = 1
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
                        st.session_state.intake_age = (
                            str(d["age"]) if d.get("age") is not None else ""
                        )
                        st.session_state.intake_gender = d.get("gender") or ""
                        st.session_state.intake_dob = (
                            date.fromisoformat(d["date_of_birth"])
                            if d.get("date_of_birth") else None
                        )
                        st.session_state.symptom_answers = default_symptom_answers()
                        st.session_state.symptom_step = 1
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
            <h1>Personal Information</h1>
            <p>Keep your account details up to date before starting a symptom check</p>
        </div>
        <div style='font-size:28px'>📝</div>
    </div>
    """, unsafe_allow_html=True)
    st.caption("Your information is saved to your account and will be prefilled next time you sign in.")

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

    profile_response = api(
        "patch",
        "/users/me",
        json={
            "full_name": full_name.strip(),
            "age": age,
            "gender": gender.strip(),
            "date_of_birth": dob.isoformat(),
        },
    )
    if not profile_response or not profile_response.ok:
        message = (
            profile_response.json().get("detail", "Could not save your profile.")
            if profile_response else "Could not connect to save your profile."
        )
        st.error(f"Could not save your personal information: {message}")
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
    st.session_state.symptom_step = 1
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
            <p>Answer a few questions to help us understand how you are feeling</p>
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

    st.markdown("### Symptom details")
    st.caption("Choose an option where applicable and select all that apply for multi-select questions.")
    if "symptom_step" not in st.session_state:
        st.session_state.symptom_step = 1

    if st.session_state.symptom_step == 1:
        st.caption("Step 1 of 2 — Symptom questions")
        with st.form("symptom_questionnaire_form"):
            basic_columns = st.columns(2)
            basic_keys = list(INTAKE_BASIC_QUESTIONS)
            for column_index, column in enumerate(basic_columns):
                with column:
                    for key in basic_keys[column_index::2]:
                        label, options = INTAKE_BASIC_QUESTIONS[key]
                        if key in {"symptom_locations", "triggers", "relief_factors"}:
                            st.multiselect(
                                label,
                                options,
                                default=st.session_state.symptom_answers.get(key, []),
                                key=f"symptom_step1_{key}",
                            )
                        else:
                            choices = [""] + options
                            selected = st.session_state.symptom_answers.get(key, "")
                            st.selectbox(
                                label,
                                choices,
                                index=choices.index(selected) if selected in choices else 0,
                                format_func=lambda value: value or "Select an option",
                                key=f"symptom_step1_{key}",
                            )

            st.markdown("### Other symptom areas")
            category_columns = st.columns(2)
            category_items = list(SYMPTOM_CATEGORY_QUESTIONS.items())
            for column_index, column in enumerate(category_columns):
                with column:
                    for key, (label, options) in category_items[column_index::2]:
                        st.multiselect(
                            label,
                            options,
                            default=st.session_state.symptom_answers.get(key, []),
                            key=f"symptom_step1_{key}",
                        )

            next_step = st.form_submit_button(
                "Continue to additional details →",
                type="primary",
            )

        if next_step:
            save_step_one_answers()
            st.session_state.symptom_step = 2
            st.rerun()

    else:
        st.markdown("### Additional details")
        st.caption("Step 2 of 2 — These fields are optional. Answers are saved with your health history and sent to the configured analysis service.")
        with st.form("symptom_additional_details_form"):
            allergy_column, condition_column = st.columns(2)
            with allergy_column:
                st.text_area(
                    INTAKE_TEXT_QUESTIONS["allergies"],
                    height=90,
                    value=st.session_state.symptom_answers["allergies"],
                    key="symptom_step2_allergies",
                    max_chars=2000,
                )
            with condition_column:
                st.text_area(
                    INTAKE_TEXT_QUESTIONS["medical_conditions"],
                    height=90,
                    value=st.session_state.symptom_answers["medical_conditions"],
                    key="symptom_step2_medical_conditions",
                    max_chars=5000,
                )
            st.text_area(
                INTAKE_TEXT_QUESTIONS["symptom_description"],
                height=130,
                value=st.session_state.symptom_answers["symptom_description"],
                key="symptom_step2_symptom_description",
                max_chars=10000,
            )
            previous_column, submit_column = st.columns([1, 2])
            with previous_column:
                previous_step = st.form_submit_button("← Back to questions")
            with submit_column:
                analyze = st.form_submit_button(
                    "🔍 Analyze Symptoms",
                    type="primary",
                )

        if previous_step:
            save_step_two_answers()
            st.session_state.symptom_step = 1
            st.rerun()

        if analyze:
            save_step_two_answers()
            questionnaire = dict(st.session_state.symptom_answers)

            exclusive_options = {
                "triggers": {"No known trigger"},
                "relief_factors": {"Nothing helps", "Not applicable"},
                **{
                    key: {"None of the above"}
                    for key in SYMPTOM_CATEGORY_QUESTIONS
                },
            }
            for key, exclusive in exclusive_options.items():
                selected = questionnaire.get(key, [])
                if exclusive.intersection(selected):
                    questionnaire[key] = [
                        option for option in selected if option in exclusive
                    ]
            st.session_state.symptom_answers = questionnaire

            has_symptom_details = bool(
                questionnaire["symptom_description"]
                or any(questionnaire[key] for key in INTAKE_BASIC_QUESTIONS)
                or any(questionnaire[key] for key in SYMPTOM_CATEGORY_QUESTIONS)
            )
            if not has_symptom_details:
                st.warning("Please answer at least one symptom question or describe your symptoms.")
            else:
                with st.spinner("🤖 Consulting health model..."):
                    payload = {
                        "symptoms": questionnaire["symptom_description"],
                        "previous_health_issues": questionnaire["medical_conditions"] or None,
                        "questionnaire": questionnaire,
                    }
                    r = api("post", "/symptom-check", json=payload, timeout=(5, 180))
                    if r is not None:
                        if r.status_code == 200:
                            st.session_state.result = r.json()
                            st.success("✅ Analysis complete!")
                        else:
                            try:
                                msg = r.json().get("detail", "Analysis failed")
                            except ValueError:
                                msg = r.text[:500] or "The API returned an unreadable error response."
                            st.error(f"❌ Analysis request failed ({r.status_code}): {msg}")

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
        risk = (check.get("risk_level") or "").lower()
        risk_badge = {
            "low": "🟢 Low", "moderate": "🟡 Moderate", "high": "🔴 High"
        }.get(risk, "Not analyzed")

        top_cond = check["conditions"][0]["name"] if check.get("conditions") else "—"
        created_at = datetime.fromisoformat(check["created_at"])
        if created_at.tzinfo is None:
            created_at = created_at.replace(tzinfo=IST)
        else:
            created_at = created_at.astimezone(IST)
        date_str = created_at.strftime("%Y-%m-%d")
        time_str = created_at.strftime("%H:%M IST")

        with st.expander(
            f"**{date_str} {time_str}** — {top_cond}  |  Risk: {risk_badge}"
        ):
            st.markdown(f"**Symptoms:** {check['symptoms']}")
            st.markdown(f"**Location:** {check.get('location','—')}")
            intake_data = check.get("intake_data") or {}
            st.markdown("**Questionnaire responses**")
            if intake_data:
                for key, (label, _) in INTAKE_BASIC_QUESTIONS.items():
                    st.write(
                        f"**{label}** {format_questionnaire_answer(intake_data.get(key))}"
                    )
                for key, (label, _) in SYMPTOM_CATEGORY_QUESTIONS.items():
                    st.write(
                        f"**{label}** {format_questionnaire_answer(intake_data.get(key))}"
                    )
                for key, label in INTAKE_TEXT_QUESTIONS.items():
                    st.write(
                        f"**{label}** {format_questionnaire_answer(intake_data.get(key))}"
                    )
            else:
                st.caption("Questionnaire responses are unavailable for this older record.")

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
        st.markdown("### Enable / Disable response features")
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
