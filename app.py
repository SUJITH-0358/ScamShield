import json
import re
from datetime import datetime
from pathlib import Path
from urllib.parse import urlparse

import streamlit as st
from google import genai


# =========================================================
# PAGE CONFIGURATION
# =========================================================
st.set_page_config(
    page_title="ScamShield | AI Scam Detection",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

APP_DIR = Path(__file__).resolve().parent
HISTORY_FILE = APP_DIR / "analysis_history.json"

# High-quality remote photographs. Internet access is needed to display them.
IMAGES = {
    "overview": "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?auto=format&fit=crop&w=1800&q=85",
    "analyze": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1800&q=85",
    "history": "https://images.unsplash.com/photo-1550751827-4bd374c3f58b?auto=format&fit=crop&w=1800&q=85",
    "safety": "https://images.unsplash.com/photo-1516321318423-f06f85e504b3?auto=format&fit=crop&w=1800&q=85",
}


# =========================================================
# PREMIUM DESIGN SYSTEM
# =========================================================
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
        --bg: #080e19;
        --surface: #101a2a;
        --surface-2: #142238;
        --line: rgba(164, 190, 225, .14);
        --text: #edf4ff;
        --muted: #9aabc2;
        --blue: #69aaff;
        --cyan: #62d7e8;
        --purple: #9d8cff;
        --green: #55d6a3;
        --amber: #f4bd67;
        --red: #ff7185;
    }

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        color: var(--text);
        background:
            radial-gradient(ellipse at 10% 0%, rgba(47, 104, 183, .16), transparent 34%),
            radial-gradient(ellipse at 92% 12%, rgba(111, 79, 190, .12), transparent 30%),
            linear-gradient(145deg, #080e19 0%, #0a1423 52%, #0b1220 100%);
    }
    [data-testid="stHeader"] { background: rgba(8, 14, 25, .78); }
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0d1929 0%, #0a1321 100%);
        border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] * { color: #eaf2ff; }
    [data-testid="stMainBlockContainer"] {
        max-width: 100% !important;
        padding: 1.35rem clamp(1rem, 2vw, 2.1rem) 3.2rem !important;
    }
    h1, h2, h3, h4 {
        color: #f4f7ff !important;
        font-family: 'Manrope', sans-serif !important;
        letter-spacing: -.55px;
    }
    p, label, .stMarkdown { color: #d2deee; }
    [data-testid="stCaptionContainer"] { color: #8fa3bd; }
    hr { border-color: var(--line) !important; }

    .brand-row {
        display:flex; align-items:center; gap:12px;
        padding: 8px 3px 18px;
    }
    .brand-icon {
        width:48px; height:48px; border-radius:15px;
        display:flex; align-items:center; justify-content:center;
        font-size:23px; color:#fff;
        background:linear-gradient(135deg,#2f8df7,#7562e8);
        box-shadow:0 9px 26px rgba(62,126,240,.28);
    }
    .brand-name { color:#fff; font:800 27px 'Manrope',sans-serif; letter-spacing:-.7px; }
    .brand-sub { color:#a9bdd8; font-size:12px; letter-spacing:1.25px; text-transform:uppercase; }
    .sidebar-status {
        display:inline-flex; align-items:center; gap:8px;
        border:1px solid rgba(85,214,163,.24); border-radius:30px;
        background:rgba(85,214,163,.08); color:#83e7bf;
        padding:8px 12px; font-size:12px; font-weight:800; letter-spacing:1px;
    }
    /* Sidebar-only typography and project information cards */
    [data-testid="stSidebar"] [data-testid="stRadio"] label,
    [data-testid="stSidebar"] [data-testid="stRadio"] p {
        font-size:15px !important; font-weight:650 !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size:14px;
    }
    .sidebar-info-heading {
        color:#f0f6ff; font:800 14px 'Manrope',sans-serif;
        letter-spacing:.7px; text-transform:uppercase; margin:2px 0 10px;
    }
    .sidebar-tip {
        display:flex; align-items:center; gap:10px; padding:9px;
        margin:8px 0; border:1px solid rgba(150,185,225,.14);
        border-radius:13px; background:rgba(24,43,67,.62);
    }
    .sidebar-tip img {
        width:43px; height:43px; flex:0 0 43px; object-fit:cover;
        border-radius:10px; border:1px solid rgba(130,180,235,.22);
    }
    .sidebar-tip-title { color:#edf5ff; font-size:13px; font-weight:800; margin-bottom:2px; }
    .sidebar-tip-copy { color:#a9bbd2; font-size:11px; line-height:1.4; }
    .sidebar-footnote { color:#a9bbd2; font-size:12px; line-height:1.55; margin-top:10px; }
    .eyebrow {
        color:#75caff; font-size:10px; font-weight:800;
        letter-spacing:2px; text-transform:uppercase; margin: 5px 0 8px;
    }
    .page-title {
        color:#f5f8ff; font:800 clamp(27px,3vw,39px) 'Manrope',sans-serif;
        letter-spacing:-1.1px; margin:0 0 7px;
    }
    .page-subtitle { color:#a8b8ce; font-size:14px; line-height:1.7; max-width:760px; }

    .visual-hero {
        position:relative; overflow:hidden; min-height:245px;
        border:1px solid rgba(160,190,230,.22); border-radius:24px;
        margin-bottom:25px; display:flex; align-items:center;
        background:
          linear-gradient(90deg, rgba(6,14,27,.96) 0%, rgba(8,18,34,.83) 48%, rgba(8,18,34,.25) 100%),
          linear-gradient(0deg, rgba(5,12,24,.20), rgba(5,12,24,.20)),
          var(--hero-image);
        background-position:center; background-size:cover;
        box-shadow:0 18px 50px rgba(0,0,0,.22);
    }
    .visual-hero:after {
        content:""; position:absolute; width:310px; height:310px;
        right:6%; top:-105px; border:1px solid rgba(255,255,255,.15);
        border-radius:50%; box-shadow:0 0 0 28px rgba(255,255,255,.025), 0 0 0 58px rgba(255,255,255,.018);
    }
    .hero-content { position:relative; z-index:1; padding:38px 42px; max-width:760px; }
    .hero-kicker { color:#8cdbff; font-size:10px; font-weight:800; letter-spacing:2.2px; text-transform:uppercase; }
    .hero-heading { color:#fff; font:800 clamp(30px,4vw,47px) 'Manrope',sans-serif; line-height:1.12; letter-spacing:-1.4px; margin:12px 0 10px; }
    .hero-description { color:#d2deef; font-size:14px; line-height:1.75; max-width:630px; }

    .metric-card {
        position:relative; overflow:hidden; min-height:158px; padding:20px 21px;
        border-radius:19px; border:1px solid var(--accent-border);
        border-left:4px solid var(--accent);
        background:linear-gradient(145deg,var(--accent-soft),rgba(13,25,42,.98) 72%);
        box-shadow:0 14px 32px rgba(0,0,0,.20);
        transition:transform .18s ease, box-shadow .18s ease;
    }
    .metric-card:hover { transform:translateY(-3px); box-shadow:0 18px 38px rgba(0,0,0,.27); }
    .metric-card:after {
        content:""; position:absolute; width:135px; height:135px; right:-45px; top:-55px;
        border-radius:50%; background:var(--accent); opacity:.20; filter:blur(18px);
    }
    .metric-top { display:flex; align-items:center; justify-content:space-between; gap:10px; position:relative; z-index:1; }
    .metric-label { color:#c0cde0; font-size:10px; font-weight:800; letter-spacing:1.4px; }
    .metric-icon {
        width:48px; height:48px; flex:0 0 48px; display:flex; align-items:center;
        justify-content:center; border-radius:15px; color:var(--accent);
        background:var(--accent-soft); border:1px solid var(--accent-border);
        box-shadow:0 5px 18px rgba(0,0,0,.18);
    }
    .metric-icon svg { width:27px; height:27px; display:block; }
    .metric-value { color:#f6f9ff; font:800 38px 'Manrope',sans-serif; margin-top:5px; position:relative; z-index:1; }
    .metric-note { color:#a2b3ca; font-size:11px; margin-top:1px; position:relative; z-index:1; }

    .panel {
        border:1px solid var(--line); border-radius:19px; padding:22px;
        background:linear-gradient(145deg,rgba(18,33,53,.95),rgba(12,24,40,.96));
        box-shadow:0 12px 32px rgba(0,0,0,.13);
    }
    .panel-title { color:#f0f5ff; font:700 17px 'Manrope',sans-serif; margin-bottom:7px; }
    .panel-copy { color:#9aadc5; font-size:13px; line-height:1.7; }
    .mini-tag {
        display:inline-block; padding:5px 9px; border-radius:30px;
        background:rgba(91,157,255,.10); border:1px solid rgba(91,157,255,.2);
        color:#a9d1ff; font-size:10px; font-weight:800; letter-spacing:.7px;
    }
    .powered {
        border:1px solid rgba(93,157,255,.22); border-radius:13px;
        padding:12px 14px; background:rgba(40,91,151,.10);
        color:#b9d8ff; font-size:12px;
    }
    .stButton > button {
        border:0 !important; border-radius:12px !important; min-height:46px;
        color:#fff !important; font-weight:800 !important;
        background:linear-gradient(100deg,#287fe9,#6859dc) !important;
        box-shadow:0 9px 24px rgba(55,104,220,.23);
        transition:transform .18s ease, filter .18s ease;
    }
    .stButton > button:hover { transform:translateY(-2px); filter:brightness(1.1); }
    [data-testid="stDownloadButton"] button,
    .stDownloadButton > button {
        border:1px solid rgba(105,170,255,.42) !important;
        border-radius:12px !important; min-height:46px;
        color:#fff !important; font-weight:800 !important;
        background:linear-gradient(100deg,#287fe9,#6859dc) !important;
        box-shadow:0 9px 24px rgba(55,104,220,.23) !important;
    }
    [data-testid="stDownloadButton"] button:hover,
    .stDownloadButton > button:hover { filter:brightness(1.12); transform:translateY(-2px); }
    .stTextArea textarea {
        background:#0b1727 !important; color:#edf5ff !important;
        border:1px solid rgba(128,169,220,.25) !important;
        border-radius:13px !important; line-height:1.65 !important;
    }
    .stTextArea textarea:focus {
        border-color:#65adff !important;
        box-shadow:0 0 0 1px #65adff !important;
    }
    div[data-testid="stMetric"] {
        background:rgba(19,36,58,.9); border:1px solid var(--line);
        border-radius:15px; padding:15px 17px;
    }
    div[data-testid="stMetricLabel"] { color:#a9bdd6 !important; }
    div[data-testid="stMetricValue"] { color:#f3f8ff !important; font-family:'Manrope',sans-serif; }
    [data-testid="stExpander"] {
        background:rgba(15,29,48,.78); border:1px solid var(--line); border-radius:13px;
    }
    .stAlert { border-radius:13px; }
    .risk-card {border-radius:18px;padding:20px 22px;margin:10px 0 16px;border:1px solid var(--risk-border);background:linear-gradient(120deg,var(--risk-bg),rgba(12,24,40,.96));box-shadow:0 12px 30px rgba(0,0,0,.16);}
    .risk-card-title {font:800 22px 'Manrope',sans-serif;color:var(--risk-color);display:flex;align-items:center;gap:10px;}
    .risk-card-copy {color:#d2deee;font-size:13px;line-height:1.65;margin-top:7px;}
    .risk-chip {display:inline-block;border-radius:30px;padding:6px 11px;margin:3px;font-size:11px;font-weight:800;border:1px solid var(--risk-border);color:var(--risk-color);background:var(--risk-bg);}
    .sample-box {border:1px solid var(--line);border-radius:16px;padding:15px;background:rgba(18,33,53,.8);min-height:88px;}
    .sample-title {font-weight:800;color:#f2f6ff;font-size:14px;margin-bottom:5px;}
    .sample-copy {font-size:12px;color:#9aadc5;line-height:1.55;}
    .tip-card {
        border:1px solid var(--line); border-radius:16px; padding:18px 20px;
        margin-bottom:12px; background:linear-gradient(145deg,rgba(20,38,61,.95),rgba(12,25,42,.96));
    }
    .tip-title { color:#f2f6ff; font:700 15px 'Manrope',sans-serif; margin-bottom:5px; }
    .tip-text { color:#a6b7cc; font-size:13px; line-height:1.65; }
    .footer-line { color:#8195af; font-size:11px; }
    /* Readability upgrade: larger text throughout every ScamShield page */
    [data-testid="stAppViewContainer"] p,
    [data-testid="stAppViewContainer"] li,
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] {
        font-size: 16px;
        line-height: 1.7;
    }
    [data-testid="stCaptionContainer"] { font-size: 13px !important; line-height: 1.55 !important; }
    .eyebrow, .hero-kicker { font-size: 12px !important; }
    .page-subtitle, .hero-description { font-size: 16px !important; line-height: 1.8 !important; }
    .panel-title { font-size: 20px !important; }
    .panel-copy { font-size: 15px !important; line-height: 1.8 !important; }
    .sample-title { font-size: 16px !important; }
    .sample-copy, .tip-text, .risk-card-copy { font-size: 15px !important; line-height: 1.75 !important; }
    .tip-title { font-size: 18px !important; }
    .risk-chip { font-size: 13px !important; }
    .metric-label { font-size: 12px !important; }
    .metric-note { font-size: 13px !important; }
    .stTextArea textarea { font-size: 16px !important; }
    .stButton > button, [data-testid="stDownloadButton"] button { font-size: 15px !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label,
    [data-testid="stSidebar"] [data-testid="stRadio"] p {
        font-size: 17px !important; font-weight: 700 !important; line-height: 1.6 !important;
    }
    [data-testid="stSidebar"] [data-testid="stRadio"] > label:first-child {
        font-size: 15px !important; letter-spacing: .8px;
    }
    .brand-name { font-size: 30px !important; }
    .brand-sub { font-size: 13px !important; }
    .sidebar-status { font-size: 13px !important; }
    .sidebar-info-heading { font-size: 16px !important; margin-top: 8px; }
    .sidebar-tip { padding: 11px; gap: 12px; margin: 10px 0; }
    .sidebar-tip img { width: 56px; height: 56px; flex-basis: 56px; }
    .sidebar-tip-title { font-size: 15px !important; }
    .sidebar-tip-copy { font-size: 13px !important; line-height: 1.55 !important; }
    .sidebar-footnote { font-size: 14px !important; line-height: 1.65 !important; }
    .powered { font-size: 14px !important; padding: 14px 15px; }
    .sidebar-spotlight {
        overflow:hidden; border:1px solid rgba(105,170,255,.24);
        border-radius:15px; margin-top:14px; background:rgba(16,35,57,.78);
    }
    .sidebar-spotlight img { width:100%; height:105px; object-fit:cover; display:block; opacity:.88; }
    .sidebar-spotlight-copy { padding:11px 12px 13px; color:#c5d7ed; font-size:13px; line-height:1.6; }
    .visual-support {
        overflow:hidden; border-radius:17px; border:1px solid rgba(140,180,230,.2);
        background:rgba(17,34,55,.8); margin:12px 0;
    }
    .visual-support img { width:100%; display:block; object-fit:cover; max-height:220px; }
    .visual-support-caption { padding:12px 14px; color:#c5d7ed; font-size:14px; line-height:1.65; }

    /* =====================================================
       GLOBAL READABILITY UPGRADE — ALL FOUR PROJECT PAGES
       Keep headings, cards and controls comfortably readable.
       ===================================================== */
    html { font-size: 17px !important; }
    body, .stApp, [data-testid="stAppViewContainer"] {
        font-size: 17px !important;
    }
    [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] li,
    [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] blockquote,
    [data-testid="stAppViewContainer"] .stMarkdown p,
    [data-testid="stAppViewContainer"] .stMarkdown li {
        font-size: 17px !important;
        line-height: 1.75 !important;
    }
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"] p,
    [data-testid="stAppViewContainer"] [data-testid="stRadio"] label,
    [data-testid="stAppViewContainer"] [data-testid="stCheckbox"] label {
        font-size: 16px !important;
        line-height: 1.6 !important;
    }
    [data-testid="stCaptionContainer"] {
        font-size: 15px !important;
        line-height: 1.65 !important;
    }
    .eyebrow, .hero-kicker { font-size: 13px !important; }
    .page-title { font-size: clamp(32px, 3.2vw, 43px) !important; }
    .page-subtitle, .hero-description {
        font-size: 18px !important;
        line-height: 1.8 !important;
    }
    .hero-heading { font-size: clamp(34px, 4vw, 51px) !important; }
    .panel-title { font-size: 22px !important; }
    .panel-copy { font-size: 17px !important; line-height: 1.8 !important; }
    .mini-tag { font-size: 12px !important; }
    .metric-label { font-size: 14px !important; }
    .metric-note { font-size: 15px !important; line-height: 1.5 !important; }
    .sample-title { font-size: 18px !important; }
    .sample-copy, .tip-text, .risk-card-copy {
        font-size: 16px !important;
        line-height: 1.8 !important;
    }
    .tip-title { font-size: 19px !important; }
    .risk-card-title { font-size: 24px !important; }
    .risk-chip { font-size: 14px !important; }
    .stTextArea textarea, .stTextInput input, .stNumberInput input {
        font-size: 18px !important;
        line-height: 1.7 !important;
    }
    .stButton > button,
    [data-testid="stDownloadButton"] button,
    .stDownloadButton > button {
        font-size: 17px !important;
        min-height: 50px !important;
    }
    div[data-testid="stMetricLabel"] { font-size: 15px !important; }
    div[data-testid="stMetricValue"] { font-size: 30px !important; }
    [data-testid="stExpander"] summary,
    [data-testid="stAlert"] p { font-size: 16px !important; line-height: 1.7 !important; }
    .footer-line { font-size: 13px !important; }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size: 15px !important;
        line-height: 1.7 !important;
    }
    .sidebar-tip-title { font-size: 16px !important; }
    .sidebar-tip-copy { font-size: 14px !important; line-height: 1.65 !important; }
    .sidebar-spotlight-copy { font-size: 15px !important; line-height: 1.7 !important; }
    .visual-support-caption { font-size: 16px !important; line-height: 1.75 !important; }

    /* FINAL FONT BOOST — slightly larger, comfortable reading on every page */
    [data-testid="stAppViewContainer"] .stMarkdown,
    [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] p,
    [data-testid="stAppViewContainer"] [data-testid="stMarkdownContainer"] li {
        font-size: 18px !important;
        line-height: 1.8 !important;
    }
    [data-testid="stAppViewContainer"] label,
    [data-testid="stAppViewContainer"] [data-testid="stWidgetLabel"] p,
    [data-testid="stAppViewContainer"] [data-testid="stRadio"] label,
    [data-testid="stAppViewContainer"] [data-testid="stCheckbox"] label {
        font-size: 17px !important;
        line-height: 1.65 !important;
    }
    [data-testid="stCaptionContainer"] {
        font-size: 16px !important;
        line-height: 1.7 !important;
    }
    .eyebrow, .hero-kicker { font-size: 14px !important; }
    .page-title { font-size: clamp(35px, 3.4vw, 46px) !important; }
    .page-subtitle, .hero-description {
        font-size: 19px !important;
        line-height: 1.85 !important;
    }
    .hero-heading { font-size: clamp(36px, 4.2vw, 53px) !important; }
    .panel-title { font-size: 23px !important; }
    .panel-copy { font-size: 18px !important; line-height: 1.85 !important; }
    .mini-tag { font-size: 13px !important; }
    .metric-label { font-size: 15px !important; }
    .metric-note { font-size: 16px !important; line-height: 1.6 !important; }
    .metric-value { font-size: 41px !important; }
    .sample-title { font-size: 19px !important; }
    .sample-copy, .tip-text, .risk-card-copy {
        font-size: 17px !important;
        line-height: 1.85 !important;
    }
    .tip-title { font-size: 20px !important; }
    .risk-card-title { font-size: 26px !important; }
    .risk-chip { font-size: 15px !important; }
    .risk-card { padding: 22px 24px; }
    .stTextArea textarea, .stTextInput input, .stNumberInput input {
        font-size: 19px !important;
        line-height: 1.75 !important;
    }
    .stButton > button,
    [data-testid="stDownloadButton"] button,
    .stDownloadButton > button {
        font-size: 18px !important;
        min-height: 52px !important;
    }
    div[data-testid="stMetricLabel"] { font-size: 16px !important; }
    div[data-testid="stMetricValue"] { font-size: 32px !important; }
    [data-testid="stExpander"] summary,
    [data-testid="stAlert"] p { font-size: 17px !important; line-height: 1.8 !important; }
    .footer-line { font-size: 14px !important; }
    [data-testid="stSidebar"] [data-testid="stRadio"] label,
    [data-testid="stSidebar"] [data-testid="stRadio"] p {
        font-size: 18px !important;
        line-height: 1.7 !important;
    }
    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        font-size: 16px !important;
        line-height: 1.8 !important;
    }
    .sidebar-info-heading { font-size: 17px !important; }
    .sidebar-tip-title { font-size: 17px !important; }
    .sidebar-tip-copy, .sidebar-spotlight-copy {
        font-size: 15px !important;
        line-height: 1.75 !important;
    }
    .sidebar-footnote { font-size: 15px !important; line-height: 1.75 !important; }
    .powered { font-size: 15px !important; }
    .visual-support-caption { font-size: 17px !important; line-height: 1.8 !important; }

    @media (max-width: 850px) {
        .visual-hero { min-height:220px; }
        .hero-content { padding:27px 23px; }
        .hero-description { max-width:95%; }
        .visual-hero:after { right:-100px; opacity:.5; }
    }
    footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================================================
# HISTORY STORAGE
# =========================================================
def load_history():
    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            data = json.load(file)
            return data if isinstance(data, list) else []
    except (FileNotFoundError, json.JSONDecodeError, OSError):
        return []


def save_history(history):
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4, ensure_ascii=False)


if "analysis_history" not in st.session_state:
    st.session_state.analysis_history = load_history()

if "latest_analysis" not in st.session_state:
    st.session_state.latest_analysis = None


def start_new_scan():
    """Clear both the previous result and the message input."""
    st.session_state.latest_analysis = None
    st.session_state.message_input = ""


# =========================================================
# RULE-BASED SCAM DETECTION (ORIGINAL PROJECT LOGIC)
# =========================================================
def analyze_message(message):
    text = message.lower()
    score = 0
    indicators = []

    job_scam_words = [
        "registration fee", "registration fees", "processing fee",
        "security deposit", "pay ₹999", "pay 999", "training fee",
        "job application fee",
    ]
    if any(word in text for word in job_scam_words):
        score += 35
        indicators.append("Possible job scam involving an upfront payment")

    bank_words = [
        "bank account", "kyc", "update kyc", "account will be blocked",
        "account will be suspended", "verify your account", "click this link",
    ]
    if any(word in text for word in bank_words):
        score += 25
        indicators.append("Possible bank or KYC fraud language")

    urgent_words = [
        "immediately", "urgent", "act now", "within 24 hours",
        "limited time", "account blocked", "verify now",
    ]
    if any(word in text for word in urgent_words):
        score += 15
        indicators.append("Urgent or pressure-based language")

    sensitive_words = [
        "otp", "password", "pin", "bank details", "cvv",
        "credit card details", "atm pin",
    ]
    if any(word in text for word in sensitive_words):
        score += 25
        indicators.append("Possible request for sensitive information")

    money_words = [
        "send money", "transfer money", "pay now", "processing fee",
        "payment required", "deposit money",
    ]
    if any(word in text for word in money_words):
        score += 20
        indicators.append("Possible suspicious payment request")

    prize_words = [
        "you won", "winner", "lottery", "prize money",
        "claim your reward", "free gift", "lucky draw",
        "won a prize", "claim your prize",
    ]
    if any(word in text for word in prize_words):
        score += 15
        indicators.append("Prize or lottery-related language")

    urls = re.findall(r"https?://[^\s]+|www\.[^\s]+", text)
    if urls:
        score += 5
        indicators.append("Message contains a link; verify its destination")

    shortened_domains = ["bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly"]
    for link in urls:
        clean_link = link.rstrip(".,!?;:)")
        if clean_link.startswith("www."):
            clean_link = "http://" + clean_link
        parsed = urlparse(clean_link)
        domain = parsed.hostname or ""

        if domain in shortened_domains:
            score += 15
            indicators.append("Shortened URL detected: " + domain)

        ip_pattern = r"^(?:\d{1,3}\.){3}\d{1,3}$"
        if re.match(ip_pattern, domain):
            score += 20
            indicators.append("Website uses an IP address instead of a normal domain")

        if "xn--" in domain:
            score += 20
            indicators.append("Internationalized or encoded domain detected")

    score = min(score, 100)

    if score >= 60:
        risk = "HIGH RISK"
    elif score >= 30:
        risk = "SUSPICIOUS"
    else:
        risk = "LOW RISK INDICATORS"

    indicators = list(dict.fromkeys(indicators))
    if not indicators:
        indicators.append("No predefined suspicious patterns were detected.")

    return score, risk, indicators, urls


# =========================================================
# GOOGLE GEMINI ANALYSIS
# =========================================================
def get_gemini_analysis(message):
    client = genai.Client(api_key=st.secrets["GEMINI_API_KEY"])
    prompt = f"""
You are ScamShield, a cybersecurity assistant.
Analyze this message:
{message}

Use these headings:
1. SCAM CATEGORY
2. AI EXPLANATION
3. WARNING SIGNS
4. SAFETY RECOMMENDATIONS (three practical recommendations)
5. FINAL VERDICT

Use simple English. Never claim a message is definitely fraudulent
without sufficient evidence. Do not treat absence of keywords as proof
that a message is safe.
"""
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt,
    )
    return response.text or "Gemini did not return a text response."


# =========================================================
# REUSABLE PAGE COMPONENTS
# =========================================================
def show_hero(page_key, kicker, title, description):
    image_url = IMAGES[page_key]
    st.markdown(
        f"""
        <div class="visual-hero" style="--hero-image:url('{image_url}')">
          <div class="hero-content">
            <div class="hero-kicker">{kicker}</div>
            <div class="hero-heading">{title}</div>
            <div class="hero-description">{description}</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def show_page_heading(eyebrow, title, subtitle):
    st.markdown(
        f"""
        <div class="eyebrow">{eyebrow}</div>
        <div class="page-title">{title}</div>
        <div class="page-subtitle">{subtitle}</div>
        """,
        unsafe_allow_html=True,
    )


def show_metrics():
    history = st.session_state.analysis_history
    total = len(history)
    high = sum(1 for item in history if item.get("risk") == "HIGH RISK")
    suspicious = sum(1 for item in history if item.get("risk") == "SUSPICIOUS")
    low = sum(1 for item in history if item.get("risk") == "LOW RISK INDICATORS")

    # Small inline SVG illustrations keep the risk cards crisp and load instantly.
    icons = {
        "total": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M7 9h10M7 13h6M7 17h3"/></svg>',
        "high": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 21 19H3L12 3Z"/><path d="M12 9v4M12 16h.01"/></svg>',
        "suspicious": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7v6M12 16h.01"/></svg>',
        "low": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 19 6v5c0 4.5-3 8-7 10-4-2-7-5.5-7-10V6l7-3Z"/><path d="m8.5 12 2.2 2.2 4.8-5"/></svg>',
    }
    cards = [
        ("TOTAL SCANS", total, "All saved message scans", "#69aaff", "rgba(105,170,255,.13)", "rgba(105,170,255,.38)", icons["total"]),
        ("HIGH RISK", high, "Strong warning indicators", "#ff7185", "rgba(255,113,133,.14)", "rgba(255,113,133,.42)", icons["high"]),
        ("SUSPICIOUS", suspicious, "Requires careful review", "#f4bd67", "rgba(244,189,103,.14)", "rgba(244,189,103,.42)", icons["suspicious"]),
        ("LOW RISK", low, "No strong patterns detected", "#55d6a3", "rgba(85,214,163,.14)", "rgba(85,214,163,.42)", icons["low"]),
    ]
    columns = st.columns(4, gap="medium")
    for column, (label, value, note, accent, soft, border, icon_svg) in zip(columns, cards):
        with column:
            st.markdown(
                f"""
                <div class="metric-card" style="--accent:{accent};--accent-soft:{soft};--accent-border:{border}">
                  <div class="metric-top">
                    <div class="metric-label">{label}</div>
                    <div class="metric-icon">{icon_svg}</div>
                  </div>
                  <div class="metric-value">{value}</div>
                  <div class="metric-note">{note}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


def show_footer():
    st.markdown("---")
    left, right = st.columns([3, 2])
    with left:
        st.markdown('<div class="footer-line">🛡️ ScamShield · AI-Powered Scam Detection System</div>', unsafe_allow_html=True)
    with right:
        st.markdown('<div class="footer-line">Google Gemini AI · B.Tech Final Year Project</div>', unsafe_allow_html=True)
    st.caption(
        "Prototype only: risk scores are heuristic indicators, not verified fraud probabilities. "
        "Always verify unexpected requests through official channels."
    )


def risk_details(risk):
    if risk == "HIGH RISK":
        return ("🚨", "HIGH RISK", "#ff647c", "rgba(255,75,100,.13)", "rgba(255,100,124,.42)", "Strong warning indicators were detected. Do not share sensitive information, open suspicious links or make payments.")
    if risk == "SUSPICIOUS":
        return ("⚠️", "SUSPICIOUS", "#ffc15e", "rgba(255,184,72,.12)", "rgba(255,193,94,.4)", "Some warning signs were detected. Pause and verify the sender, links and request through an official channel.")
    return ("🛡️", "LOW RISK INDICATORS", "#51dfa5", "rgba(55,211,150,.12)", "rgba(81,223,165,.4)", "No strong predefined patterns were detected. This does not prove the message is safe; stay alert and verify unexpected requests.")


def risk_message(risk):
    icon, title, color, bg, border, explanation = risk_details(risk)
    html = '<div class="risk-card" style="--risk-color:{};--risk-bg:{};--risk-border:{}"><div class="risk-card-title">{} {}</div><div class="risk-card-copy">{}</div></div>'.format(color, bg, border, icon, title, explanation)
    st.markdown(html, unsafe_allow_html=True)


def risk_chip(risk):
    icon, title, color, bg, border, _ = risk_details(risk)
    return '<span class="risk-chip" style="--risk-color:{};--risk-bg:{};--risk-border:{}">{} {}</span>'.format(color, bg, border, icon, title)


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================
with st.sidebar:
    st.markdown(
        """
        <div class="brand-row">
          <div class="brand-icon">🛡️</div>
          <div>
            <div class="brand-name">ScamShield</div>
            <div class="brand-sub">AI Security Platform</div>
          </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown('<div class="sidebar-status">● SYSTEM READY</div>', unsafe_allow_html=True)
    st.markdown("---")
    if "page_nav" not in st.session_state:
        st.session_state.page_nav = "Overview"
    page = st.radio(
        "WORKSPACE",
        ["Overview", "Analyze Message", "Analysis History", "Safety Center"],
        label_visibility="visible",
        key="page_nav",
    )
    st.markdown("---")
    st.markdown(
        """
        <div class="powered">
          <b style="font-size:14px">✦ Google Gemini AI</b><br>
          <span style="color:#a9c5e6;font-size:12px">Generative AI message analysis</span>
        </div>
        <div style="height:13px"></div>
        <div class="sidebar-info-heading">Your digital safety</div>
        <div class="sidebar-tip">
          <img src="https://images.unsplash.com/photo-1563013544-824ae1b704d3?auto=format&fit=crop&w=160&q=80" alt="Digital security lock">
          <div><div class="sidebar-tip-title">Scam detection</div>
          <div class="sidebar-tip-copy">Spot suspicious messages and warning signs.</div></div>
        </div>
        <div class="sidebar-tip">
          <img src="https://images.unsplash.com/photo-1510511459019-5dda7724fd87?auto=format&fit=crop&w=160&q=80" alt="Secure digital device">
          <div><div class="sidebar-tip-title">Privacy protection</div>
          <div class="sidebar-tip-copy">Never share OTPs, PINs or passwords.</div></div>
        </div>
        <div class="sidebar-tip">
          <img src="https://images.unsplash.com/photo-1558494949-ef010cbdcc31?auto=format&fit=crop&w=160&q=80" alt="Secure network connections">
          <div><div class="sidebar-tip-title">Link safety</div>
          <div class="sidebar-tip-copy">Check unexpected links before opening.</div></div>
        </div>
        <div class="sidebar-footnote">Remember: pause, verify the sender and use official channels before taking action.</div>
        <div class="sidebar-spotlight">
          <img src="https://images.unsplash.com/photo-1550751827-4bd374c3f58b?auto=format&fit=crop&w=700&q=80" alt="Cybersecurity network protection">
          <div class="sidebar-spotlight-copy"><b>Think before you click.</b><br>ScamShield helps you inspect messages, understand warning signs and make safer online decisions.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.write("")
    st.caption("Stay alert. Stay protected.")
    st.caption("ScamShield · Academic prototype")


# =========================================================
# OVERVIEW PAGE
# =========================================================
if page == "Overview":
    show_hero(
        "overview",
        "SECURITY INTELLIGENCE · DETECT · PREVENT",
        "See threats clearly. Stay one step ahead.",
        "A unified workspace to review suspicious messages, understand warning signs and make safer digital decisions.",
    )
    show_page_heading(
        "SECURITY OVERVIEW",
        "Your security dashboard",
        "A clear view of your ScamShield analysis activity and detected message risks.",
    )
    st.write("")
    show_metrics()

    st.write("")
    st.write("")
    left, right = st.columns([1.15, 1])
    with left:
        st.markdown(
            """
            <div class="panel">
              <div class="mini-tag">PLATFORM CAPABILITIES</div>
              <div class="panel-title" style="margin-top:12px">A smarter way to inspect suspicious messages</div>
              <div class="panel-copy">ScamShield combines local rule-based indicators with Gemini-generated explanations. Review the evidence, understand possible warning signs and verify unexpected requests independently.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.write("")
        st.markdown("**Protection toolkit**")
        a, b = st.columns(2)
        with a:
            st.markdown('<div class="panel"><div class="panel-title">🤖 Gemini AI analysis</div><div class="panel-copy">Plain-English explanations and practical safety recommendations.</div></div>', unsafe_allow_html=True)
        with b:
            st.markdown('<div class="panel"><div class="panel-title">🎯 Risk indicators</div><div class="panel-copy">Rule-based warning signals and a heuristic score.</div></div>', unsafe_allow_html=True)

        st.write("")
        st.markdown("**How ScamShield works**")
        workflow_a, workflow_b, workflow_c = st.columns(3)
        with workflow_a:
            st.markdown('<div class="panel"><div class="panel-title">01 · Inspect</div><div class="panel-copy">Paste a message from SMS, email or chat into the scanner.</div></div>', unsafe_allow_html=True)
        with workflow_b:
            st.markdown('<div class="panel"><div class="panel-title">02 · Detect</div><div class="panel-copy">Local rules look for urgency, payment requests, sensitive-data requests and suspicious links.</div></div>', unsafe_allow_html=True)
        with workflow_c:
            st.markdown('<div class="panel"><div class="panel-title">03 · Understand</div><div class="panel-copy">Gemini explains possible warning signs and suggests safer next steps.</div></div>', unsafe_allow_html=True)

        st.write("")
        st.markdown("**Warning signs to watch**")
        signal_a, signal_b = st.columns(2)
        with signal_a:
            st.markdown('<div class="sample-box"><div class="sample-title">🔑 Requests for private details</div><div class="sample-copy">Unexpected requests for OTPs, PINs, passwords or card details deserve extra caution.</div></div>', unsafe_allow_html=True)
        with signal_b:
            st.markdown('<div class="sample-box"><div class="sample-title">⏱️ Pressure and urgent payments</div><div class="sample-copy">Threats, prize claims and demands for upfront fees are reasons to pause and verify.</div></div>', unsafe_allow_html=True)
    with right:
        st.image(IMAGES["overview"], use_container_width=True)
        st.caption("Cybersecurity operations · illustrative imagery")

    if st.session_state.analysis_history:
        st.write("")
        st.markdown("**Recent scan activity**")
        recent = list(reversed(st.session_state.analysis_history[-5:]))
        for item in recent:
            with st.container(border=True):
                c1, c2, c3 = st.columns([3, 1, 1.5])
                msg = item.get("message", "")
                c1.write(msg[:105] + ("…" if len(msg) > 105 else ""))
                c2.markdown(risk_chip(item.get("risk", "LOW RISK INDICATORS")), unsafe_allow_html=True)
                c3.caption(item.get("date", ""))


# =========================================================
# MESSAGE ANALYSIS PAGE
# =========================================================
elif page == "Analyze Message":
    show_hero(
        "analyze",
        "AI-ASSISTED MESSAGE INSPECTION",
        "Analyze before you act.",
        "Inspect suspicious SMS, WhatsApp messages and emails for common warning signs, links and requests for sensitive information.",
    )
    show_page_heading(
        "MESSAGE SCANNER",
        "Analyze a suspicious message",
        "Paste the message below. ScamShield will run local checks and request an AI explanation from Gemini.",
    )
    st.write("")
    st.markdown("**Try a sample message**")
    sample_a, sample_b, sample_c = st.columns(3)
    samples = {
        "low": "Hello! Your monthly bank statement is ready. You can view it in your official banking app.",
        "suspicious": "Your bank account needs KYC update. Click this link to verify your account within 24 hours: https://example.com/verify",
        "high": "Congratulations! You won a prize. Pay ₹999 processing fee now and share your OTP to claim your reward.",
    }
    with sample_a:
        st.markdown('<div class="sample-box"><div class="sample-title">🛡️ Low-risk example</div><div class="sample-copy">A routine account notification.</div></div>', unsafe_allow_html=True)
        if st.button("Use low-risk sample", key="use_low_sample", use_container_width=True):
            st.session_state.message_input = samples["low"]; st.rerun()
    with sample_b:
        st.markdown('<div class="sample-box"><div class="sample-title">⚠️ Suspicious example</div><div class="sample-copy">An unexpected KYC link with urgency.</div></div>', unsafe_allow_html=True)
        if st.button("Use suspicious sample", key="use_suspicious_sample", use_container_width=True):
            st.session_state.message_input = samples["suspicious"]; st.rerun()
    with sample_c:
        st.markdown('<div class="sample-box"><div class="sample-title">🚨 High-risk example</div><div class="sample-copy">A prize claim asking for money and OTP.</div></div>', unsafe_allow_html=True)
        if st.button("Use high-risk sample", key="use_high_sample", use_container_width=True):
            st.session_state.message_input = samples["high"]; st.rerun()

    st.write("")
    input_col, image_col = st.columns([1.45, 0.75], gap="large")
    with input_col:
        with st.container(border=True):
            st.markdown("**Message to inspect**")
            message = st.text_area(
                "Message content",
                height=250,
                placeholder="Example: Your bank account will be blocked today. Click this link to update your KYC...",
                label_visibility="collapsed",
                key="message_input",
            )
            st.caption("Privacy reminder: do not paste real passwords, OTPs, PINs or other private information.")
            analyze_clicked = st.button("🔍  Run security analysis", use_container_width=True)
    with image_col:
        st.markdown(
            """
            <div class="panel">
              <div class="mini-tag">SECURITY CHECKLIST</div>
              <div class="panel-title" style="margin-top:10px">What ScamShield checks</div>
              <div class="panel-copy">Urgent language, payment requests, sensitive information requests, suspicious links and common scam phrases.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        st.markdown(
            f"""
            <div class="visual-support">
              <img src="{IMAGES['analyze']}" alt="Cybersecurity analyst reviewing digital information">
              <div class="visual-support-caption"><b>Pause. Inspect. Verify.</b><br>Never share OTPs, PINs or passwords in response to an unexpected message.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    if analyze_clicked:
        if not message.strip():
            st.warning("Please enter a message before starting the analysis.")
        else:
            score, risk, indicators, urls = analyze_message(message)
            history_item = {
                "message": message,
                "score": score,
                "risk": risk,
                "indicators": indicators,
                "date": datetime.now().strftime("%d-%m-%Y %H:%M:%S"),
            }
            st.session_state.analysis_history.append(history_item)
            save_history(st.session_state.analysis_history)

            ai_result = None
            with st.spinner("ScamShield is checking the message and asking Gemini AI for an explanation..."):
                try:
                    ai_result = get_gemini_analysis(message)
                except Exception as error:
                    st.error("Gemini AI could not complete the analysis. Your rule-based result has still been saved.")
                    st.caption("Check your internet connection and confirm GEMINI_API_KEY is set in .streamlit/secrets.toml. Your local risk scan is still available.")

            st.session_state.latest_analysis = {
                "message": message,
                "score": score,
                "risk": risk,
                "indicators": indicators,
                "urls": urls,
                "ai_result": ai_result,
                "date": history_item["date"],
            }

    result = st.session_state.latest_analysis
    if result:
        st.markdown("---")
        show_page_heading("SCAN REPORT", "Analysis result", f"Completed {result.get('date', '')}")
        st.write("")
        score_col, risk_col = st.columns([1, 2])
        with score_col:
            st.metric("HEURISTIC RISK SCORE", f'{result["score"]}/100')
            st.progress(result["score"] / 100)
            st.caption("This is an indicator score, not a verified probability of fraud.")
        with risk_col:
            risk_message(result["risk"])

        indicator_col, link_col = st.columns([1.2, 1])
        with indicator_col:
            with st.container(border=True):
                st.markdown("**Detected warning indicators**")
                for indicator in result["indicators"]:
                    st.write("• " + indicator)
        with link_col:
            with st.container(border=True):
                st.markdown("**Links found in the message**")
                if result["urls"]:
                    for link in result["urls"]:
                        st.code(link)
                else:
                    st.caption("No URL detected by the scanner.")

        if result["ai_result"]:
            st.write("")
            with st.container(border=True):
                st.markdown("**🤖 Gemini AI intelligence**")
                st.markdown('<div class="powered">✦ AI-generated explanation · review alongside the detected indicators</div>', unsafe_allow_html=True)
                st.markdown(result["ai_result"])
        else:
            st.info("The rule-based result is available. Gemini AI explanation was unavailable for this scan.")

        st.write("")
        if result["score"] >= 60:
            st.error("Safety recommendation: Do not share sensitive information or make payments. Verify through official channels.")
        elif result["score"] >= 30:
            st.warning("Safety recommendation: Be careful. Verify the sender and any links before taking action.")
        else:
            st.info("Safety recommendation: No strong predefined warning patterns were detected. This does not guarantee the message is safe.")

        st.write("")
        reset_col, download_col = st.columns(2)
        with reset_col:
            st.button(
                "🧹  Start a new scan",
                use_container_width=True,
                on_click=start_new_scan,
            )
        with download_col:
            report_text = "ScamShield report\nRisk: {}\nScore: {}/100\nDate: {}\nIndicators: {}".format(result["risk"], result["score"], result.get("date", ""), "; ".join(result.get("indicators", [])))
            st.download_button("⬇️  Download scan summary", data=report_text, file_name="scamshield_scan_report.txt", mime="text/plain", use_container_width=True)


# =========================================================
# ANALYSIS HISTORY PAGE
# =========================================================
elif page == "Analysis History":
    show_hero(
        "history",
        "AUDIT TRAIL · SCAN RECORDS",
        "Every scan. One clear record.",
        "Review previous message checks, compare risk indicators and keep track of your analysis activity.",
    )
    show_page_heading(
        "ANALYSIS RECORDS",
        "Analysis history",
        "Your saved scans are stored locally in analysis_history.json in the project folder.",
    )
    history = st.session_state.analysis_history
    st.write("")
    st.metric("SAVED ANALYSIS RECORDS", len(history))
    st.markdown(
        f"""
        <div class="visual-support">
          <img src="{IMAGES['history']}" alt="Cybersecurity monitoring and digital records">
          <div class="visual-support-caption"><b>Your security audit trail</b><br>Each saved scan helps you review message patterns, risk indicators and previous analysis results.</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if history:
        table_data = []
        for item in reversed(history):
            table_data.append({
                "Date": item.get("date", "No date"),
                "Risk": item.get("risk", "Unknown"),
                "Score": f'{item.get("score", 0)}/100',
                "Message preview": item.get("message", "")[:95],
            })
        st.dataframe(table_data, use_container_width=True, hide_index=True)
        export_rows = ["Date: {} | Risk: {} | Score: {}/100\nMessage: {}\nIndicators: {}".format(x.get("date", ""), x.get("risk", ""), x.get("score", 0), x.get("message", ""), ", ".join(x.get("indicators", []))) for x in reversed(history)]
        st.download_button("⬇️  Export all history", data="\n\n---\n\n".join(export_rows), file_name="scamshield_analysis_history.txt", mime="text/plain")

        st.write("")
        st.markdown("**Detailed scan records**")
        for index, item in enumerate(reversed(history)):
            with st.expander(f'{item.get("risk", "Unknown")}  ·  {item.get("date", "No date")}'):
                st.markdown("**Analyzed message**")
                st.write(item.get("message", ""))
                st.write(f'**Heuristic risk score:** {item.get("score", 0)}/100')
                st.markdown("**Detected indicators**")
                for indicator in item.get("indicators", []):
                    st.write("• " + indicator)

        st.markdown("---")
        confirm_clear = st.checkbox("I understand that clearing history permanently removes the saved scan records.")
        if st.button("🗑️  Clear analysis history", disabled=not confirm_clear):
            st.session_state.analysis_history = []
            save_history([])
            st.session_state.latest_analysis = None
            st.success("Analysis history cleared.")
            st.rerun()
    else:
        st.info("No analysis history yet. Visit Analyze Message to run your first scan.")
        st.caption("Your scan records will appear here after the first analysis.")



# =========================================================
# SAFETY CENTER PAGE
# =========================================================
elif page == "Safety Center":
    show_hero(
        "safety",
        "DIGITAL WELLBEING · PRACTICAL GUIDANCE",
        "Build safer digital habits.",
        "Simple, practical steps can help you recognize suspicious requests and protect your personal information online.",
    )
    show_page_heading(
        "SECURITY KNOWLEDGE",
        "Online safety center",
        "Use these reminders whenever you receive an unexpected message, link, call or payment request.",
    )
    st.write("")
    left, right = st.columns([1.15, 0.85], gap="large")
    with left:
        tips = [
            ("🔐", "Protect your OTP and PIN", "Never share one-time passwords, ATM PINs, CVV numbers or passwords with anyone."),
            ("🔗", "Check links before opening", "Avoid unexpected links. Visit a bank or service by typing its official address yourself."),
            ("💸", "Never pay to receive a job", "Be cautious of recruitment messages demanding registration, training or security fees."),
            ("⏳", "Pause when a message creates panic", "Scammers often use urgent deadlines or threats to make people act without checking."),
            ("☎️", "Verify through official channels", "Contact the organisation using a phone number or website you independently know is genuine."),
            ("🧠", "Treat AI results as guidance", "ScamShield is a prototype. A low score does not prove that a message is safe."),
        ]
        for icon, title, description in tips:
            st.markdown(
                f"""
                <div class="tip-card">
                  <div style="font-size:22px;margin-bottom:8px">{icon}</div>
                  <div class="tip-title">{title}</div>
                  <div class="tip-text">{description}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
    with right:
        st.image(IMAGES["safety"], use_container_width=True)
        st.markdown(
            """
            <div class="panel">
              <div class="mini-tag">REMEMBER</div>
              <div class="panel-title" style="margin-top:12px">Stop · Check · Verify</div>
              <div class="panel-copy">If a message asks for money, credentials or urgent action, pause. Contact the organization using independently verified contact details.</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.write("")
    st.markdown("### Understand the three risk levels")
    risk_cols = st.columns(3)
    guides = [("🛡️ LOW RISK", "#51dfa5", "No strong known warning patterns. Still verify unexpected requests."), ("⚠️ SUSPICIOUS", "#ffc15e", "Some warning signs. Pause, inspect links and verify the sender."), ("🚨 HIGH RISK", "#ff647c", "Strong warning signs. Do not pay or share credentials; contact the real organization.")]
    for col, (heading, color, copy) in zip(risk_cols, guides):
        with col:
            html = '<div class="risk-card" style="--risk-color:{};--risk-bg:rgba(30,40,60,.8);--risk-border:{}"><div class="risk-card-title">{}</div><div class="risk-card-copy">{}</div></div>'.format(color, color, heading, copy)
            st.markdown(html, unsafe_allow_html=True)
    st.caption("Secure systems depend on awareness, verification and careful decisions.")
    st.markdown('<div class="powered">✦ ScamShield combines rule-based checks with Gemini AI-generated explanations. Always use independent verification for important decisions.</div>', unsafe_allow_html=True)


# =========================================================
# FOOTER
# =========================================================
show_footer()
