"""
GriefSync — Main Application & Guided Agent Workspace
=======================================================
🕊️  "You don't have to navigate this alone"

An intelligent bereavement assistance platform helping Indian families navigate
documents, banking, insurance, government schemes, funeral support, and grief support.
Features LLM Function Calling, Multi-Language (English / தமிழ் / हिंदी), SQLite Session Persistence,
and Family Context Memory.
"""

import os
import json
import streamlit as st
from dotenv import load_dotenv
from groq import Groq

from agents import AGENTS, agent_keys, agent_labels, get_agent
from tools import (
    generate_bank_claim_pdf,
    generate_insurance_claim_pdf,
    generate_document_intimation_pdf,
    generate_grief_support_pdf,
    generate_checklist_pdf,
    validate_bank_form_inputs,
    TOOLS_SCHEMA,
    execute_tool_call,
)
from database import save_session, load_session, generate_session_code

# ──────────────────────────────────────────────────────────
# Environment & API client
# ──────────────────────────────────────────────────────────
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
MODEL = "llama-3.1-8b-instant"

# ──────────────────────────────────────────────────────────
# Page configuration
# ──────────────────────────────────────────────────────────
st.set_page_config(
    page_title="GriefSync — Compassionate Bereavement Guidance",
    page_icon="🕊️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ══════════════════════════════════════════════════════════
# DESIGN SYSTEM — Premium Brand Identity
# ══════════════════════════════════════════════════════════
st.markdown(
    """
<style>
/* ── Typography ── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&display=swap');

/* ══════════════════════════════════════════════════════════
   DESIGN TOKENS
   ══════════════════════════════════════════════════════════ */
:root {
    /* Typography */
    --gs-font: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;

    /* Brand Colors */
    --gs-blue: #2563EB;
    --gs-blue-hover: #1D4ED8;
    --gs-blue-light: #EFF6FF;
    --gs-blue-50: #DBEAFE;
    --gs-teal: #0D9488;
    --gs-teal-light: #F0FDFA;
    --gs-emerald: #059669;
    --gs-emerald-light: #ECFDF5;

    /* Surfaces */
    --gs-bg: #F9FAFB;
    --gs-surface: #FFFFFF;
    --gs-surface-raised: #FFFFFF;
    --gs-surface-overlay: rgba(255, 255, 255, 0.80);
    --gs-surface-subtle: #F3F4F6;

    /* Text */
    --gs-text-primary: #111827;
    --gs-text-secondary: #4B5563;
    --gs-text-tertiary: #9CA3AF;
    --gs-text-inverse: #FFFFFF;

    /* Borders */
    --gs-border: #E5E7EB;
    --gs-border-hover: #D1D5DB;
    --gs-border-focus: #2563EB;

    /* Feedback */
    --gs-success: #16A34A;
    --gs-warning: #D97706;
    --gs-error: #DC2626;

    /* Shadows */
    --gs-shadow-xs: 0 1px 2px rgba(0,0,0,0.04);
    --gs-shadow-sm: 0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04);
    --gs-shadow-md: 0 4px 6px -1px rgba(0,0,0,0.06), 0 2px 4px -2px rgba(0,0,0,0.04);
    --gs-shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.06), 0 4px 6px -4px rgba(0,0,0,0.04);
    --gs-shadow-xl: 0 20px 25px -5px rgba(0,0,0,0.06), 0 8px 10px -6px rgba(0,0,0,0.04);
    --gs-shadow-focus: 0 0 0 3px rgba(37, 99, 235, 0.15);

    /* Radii */
    --gs-radius-sm: 8px;
    --gs-radius-md: 12px;
    --gs-radius-lg: 16px;
    --gs-radius-xl: 20px;
    --gs-radius-2xl: 24px;
    --gs-radius-full: 9999px;

    /* Transitions */
    --gs-ease: cubic-bezier(0.4, 0, 0.2, 1);
    --gs-duration: 200ms;
}

/* ══════════════════════════════════════════════════════════
   GLOBAL RESET
   ══════════════════════════════════════════════════════════ */
html, body, [class*="css"] {
    font-family: var(--gs-font) !important;
    color: var(--gs-text-primary);
    background-color: var(--gs-bg) !important;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
}

/* ── Streamlit Chrome Overrides ── */
header[data-testid="stHeader"] {
    background: transparent !important;
    z-index: 1000 !important;
    height: 3rem !important;
}

.stDeployButton, [data-testid="stAppDeployButton"],
div[data-testid="stDecoration"], footer,
#MainMenu { display: none !important; }

/* Sidebar toggle button */
[data-testid="stSidebarCollapseButton"],
button[data-testid="stBaseButton-headerNoPadding"],
[data-testid="stHeader"] button {
    background: var(--gs-surface) !important;
    border: 1px solid var(--gs-border) !important;
    border-radius: var(--gs-radius-sm) !important;
    color: var(--gs-text-secondary) !important;
    box-shadow: var(--gs-shadow-xs) !important;
    transition: all var(--gs-duration) var(--gs-ease) !important;
    width: 32px !important;
    height: 32px !important;
    margin-top: 0.6rem !important;
    margin-left: 0.6rem !important;
}

[data-testid="stSidebarCollapseButton"]:hover,
button[data-testid="stBaseButton-headerNoPadding"]:hover,
[data-testid="stHeader"] button:hover {
    border-color: var(--gs-blue) !important;
    color: var(--gs-blue) !important;
    box-shadow: var(--gs-shadow-focus) !important;
}

.main .block-container {
    max-width: 1200px;
    padding: 1rem 2rem 4rem;
}

/* ══════════════════════════════════════════════════════════
   SIDEBAR
   ══════════════════════════════════════════════════════════ */
section[data-testid="stSidebar"] {
    background: var(--gs-surface) !important;
    border-right: 1px solid var(--gs-border) !important;
    box-shadow: none !important;
}

section[data-testid="stSidebar"] .block-container {
    padding: 1.5rem 1.25rem;
}

/* ── Guide Selector Radio ── */
div[data-testid="stRadio"] > div {
    display: flex !important;
    flex-direction: column !important;
    gap: 4px !important;
    padding: 0 !important;
}

div[data-testid="stRadio"] label {
    background: transparent !important;
    border: 1px solid transparent !important;
    border-radius: var(--gs-radius-sm) !important;
    padding: 0.6rem 0.75rem !important;
    transition: all var(--gs-duration) var(--gs-ease) !important;
    cursor: pointer !important;
    box-shadow: none !important;
}

div[data-testid="stRadio"] label:hover {
    background: var(--gs-surface-subtle) !important;
    border-color: transparent !important;
}

div[data-testid="stRadio"] label[data-checked="true"],
div[data-testid="stRadio"] label:has(input:checked) {
    background: var(--gs-blue-light) !important;
    border-color: var(--gs-blue) !important;
    box-shadow: none !important;
}

div[data-testid="stRadio"] label p {
    font-family: var(--gs-font) !important;
    font-size: 0.875rem !important;
    font-weight: 500 !important;
    color: var(--gs-text-primary) !important;
}

div[data-testid="stRadio"] label[data-checked="true"] p,
div[data-testid="stRadio"] label:has(input:checked) p {
    color: var(--gs-blue) !important;
    font-weight: 600 !important;
}

/* ══════════════════════════════════════════════════════════
   TOP TOOLBAR
   ══════════════════════════════════════════════════════════ */
.gs-toolbar {
    display: flex;
    align-items: center;
    justify-content: space-between;
    background: var(--gs-surface-overlay);
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    border: 1px solid var(--gs-border);
    border-radius: var(--gs-radius-lg);
    padding: 0.625rem 1.25rem;
    margin-bottom: 0.5rem;
    box-shadow: var(--gs-shadow-sm);
}

.gs-toolbar-brand {
    display: flex;
    align-items: center;
    gap: 0.625rem;
}

.gs-logo {
    width: 32px;
    height: 32px;
    background: var(--gs-blue);
    border-radius: var(--gs-radius-sm);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1rem;
    color: white;
    box-shadow: 0 0 0 3px rgba(37, 99, 235, 0.12);
}

.gs-wordmark {
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--gs-text-primary);
    letter-spacing: -0.025em;
}

.gs-toolbar-status {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    font-size: 0.75rem;
    font-weight: 500;
    color: var(--gs-text-tertiary);
    background: var(--gs-surface-subtle);
    padding: 4px 10px;
    border-radius: var(--gs-radius-full);
}

.gs-dot {
    width: 6px;
    height: 6px;
    background: var(--gs-success);
    border-radius: 50%;
    animation: gs-pulse 2.5s ease-in-out infinite;
}

@keyframes gs-pulse {
    0%, 100% { opacity: 0.6; transform: scale(0.9); }
    50% { opacity: 1; transform: scale(1.1); }
}

/* ── Portal Bar ── */
.gs-portals {
    display: flex;
    align-items: center;
    gap: 1rem;
    padding: 0.5rem 1rem;
    background: var(--gs-surface);
    border: 1px solid var(--gs-border);
    border-radius: var(--gs-radius-md);
    margin-bottom: 1.5rem;
    overflow-x: auto;
}

.gs-portals-label {
    font-size: 0.6875rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    color: var(--gs-text-tertiary);
    white-space: nowrap;
}

.gs-portals a {
    font-size: 0.8125rem;
    font-weight: 500;
    color: var(--gs-blue);
    text-decoration: none;
    white-space: nowrap;
    transition: color var(--gs-duration) var(--gs-ease);
}

.gs-portals a:hover {
    color: var(--gs-blue-hover);
    text-decoration: underline;
}

.gs-portals-sep {
    color: var(--gs-border);
    font-size: 0.5rem;
}

/* ══════════════════════════════════════════════════════════
   HERO
   ══════════════════════════════════════════════════════════ */
.gs-hero {
    background: var(--gs-surface);
    border: 1px solid var(--gs-border);
    border-radius: var(--gs-radius-xl);
    padding: 2.5rem 3rem;
    margin-bottom: 1.5rem;
    position: relative;
    overflow: hidden;
    box-shadow: var(--gs-shadow-sm);
    animation: gs-fadeIn 0.4s var(--gs-ease);
}

.gs-hero::after {
    content: '';
    position: absolute;
    top: -40%;
    right: -15%;
    width: 420px;
    height: 420px;
    background: radial-gradient(circle, rgba(37, 99, 235, 0.04) 0%, transparent 70%);
    pointer-events: none;
}

.gs-hero-badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    background: var(--gs-blue-light);
    color: var(--gs-blue);
    font-size: 0.6875rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    padding: 5px 12px;
    border-radius: var(--gs-radius-full);
    margin-bottom: 1rem;
    border: 1px solid var(--gs-blue-50);
}

.gs-hero h1 {
    font-size: 2rem;
    font-weight: 800;
    color: var(--gs-text-primary);
    letter-spacing: -0.035em;
    line-height: 1.2;
    margin: 0 0 0.75rem;
    max-width: 700px;
}

.gs-hero p {
    font-size: 1rem;
    color: var(--gs-text-secondary);
    line-height: 1.7;
    margin: 0 0 1.75rem;
    max-width: 640px;
    font-weight: 400;
}

.gs-hero-stats {
    display: flex;
    gap: 2rem;
    padding-top: 1.25rem;
    border-top: 1px solid var(--gs-border);
}

.gs-stat {
    font-size: 0.875rem;
    font-weight: 500;
    color: var(--gs-text-secondary);
    display: flex;
    align-items: center;
    gap: 6px;
}

.gs-stat strong {
    color: var(--gs-text-primary);
    font-weight: 700;
}

/* ══════════════════════════════════════════════════════════
   FEATURE CARDS
   ══════════════════════════════════════════════════════════ */
.gs-cards {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 1rem;
    margin-bottom: 1.5rem;
}

.gs-card {
    background: var(--gs-surface);
    border: 1px solid var(--gs-border);
    border-radius: var(--gs-radius-lg);
    padding: 1.5rem;
    transition: all var(--gs-duration) var(--gs-ease);
    box-shadow: var(--gs-shadow-xs);
    cursor: default;
}

.gs-card:hover {
    border-color: var(--gs-border-hover);
    box-shadow: var(--gs-shadow-md);
    transform: translateY(-2px);
}

.gs-card-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 0.875rem;
}

.gs-card-icon {
    width: 40px;
    height: 40px;
    background: var(--gs-surface-subtle);
    border-radius: var(--gs-radius-sm);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.25rem;
    transition: background var(--gs-duration) var(--gs-ease);
}

.gs-card:hover .gs-card-icon {
    background: var(--gs-blue-light);
}

.gs-card-tag {
    font-size: 0.6875rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    color: var(--gs-text-tertiary);
}

.gs-card h3 {
    font-size: 0.9375rem;
    font-weight: 700;
    color: var(--gs-text-primary);
    margin: 0 0 0.375rem;
    letter-spacing: -0.01em;
}

.gs-card p {
    font-size: 0.8125rem;
    color: var(--gs-text-secondary);
    margin: 0;
    line-height: 1.55;
}

/* ══════════════════════════════════════════════════════════
   AI WORKSPACE
   ══════════════════════════════════════════════════════════ */
.gs-workspace {
    background: var(--gs-surface);
    border: 1px solid var(--gs-border);
    border-radius: var(--gs-radius-xl);
    padding: 1.75rem 2rem;
    margin-bottom: 1.25rem;
    box-shadow: var(--gs-shadow-sm);
    animation: gs-fadeIn 0.35s var(--gs-ease);
}

.gs-workspace-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding-bottom: 1rem;
    margin-bottom: 1.25rem;
    border-bottom: 1px solid var(--gs-border);
}

.gs-agent-info {
    display: flex;
    align-items: center;
    gap: 0.75rem;
}

.gs-agent-avatar {
    width: 40px;
    height: 40px;
    background: var(--gs-blue-light);
    border: 1px solid var(--gs-blue-50);
    border-radius: var(--gs-radius-sm);
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 1.25rem;
}

.gs-agent-name {
    font-size: 1rem;
    font-weight: 700;
    color: var(--gs-text-primary);
    letter-spacing: -0.01em;
    margin: 0;
}

.gs-agent-sub {
    font-size: 0.75rem;
    color: var(--gs-text-tertiary);
    font-weight: 400;
}

.gs-welcome-badge {
    font-size: 0.8125rem;
    color: var(--gs-text-secondary);
    background: var(--gs-surface-subtle);
    border: 1px solid var(--gs-border);
    padding: 6px 14px;
    border-radius: var(--gs-radius-full);
    max-width: 480px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
}

/* ── Chat Messages ── */
.gs-msg {
    border-radius: var(--gs-radius-lg);
    padding: 1rem 1.25rem;
    margin-bottom: 0.75rem;
    line-height: 1.7;
    font-size: 0.9375rem;
    animation: gs-slideUp 0.2s var(--gs-ease);
}

.gs-msg-user {
    background: var(--gs-surface-subtle);
    border: 1px solid var(--gs-border);
    color: var(--gs-text-primary);
}

.gs-msg-agent {
    background: var(--gs-surface);
    border: 1px solid var(--gs-border);
    border-left: 3px solid var(--gs-blue);
    color: var(--gs-text-primary);
}

.gs-msg-meta {
    font-size: 0.6875rem;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    margin-bottom: 0.5rem;
    display: flex;
    align-items: center;
    gap: 6px;
}

.gs-msg-meta-user { color: var(--gs-text-tertiary); }
.gs-msg-meta-agent { color: var(--gs-blue); }

/* ══════════════════════════════════════════════════════════
   INPUTS & BUTTONS
   ══════════════════════════════════════════════════════════ */
textarea {
    background: var(--gs-surface) !important;
    color: var(--gs-text-primary) !important;
    border: 1px solid var(--gs-border) !important;
    border-radius: var(--gs-radius-md) !important;
    font-family: var(--gs-font) !important;
    font-size: 0.9375rem !important;
    padding: 0.875rem 1rem !important;
    transition: all var(--gs-duration) var(--gs-ease) !important;
    box-shadow: var(--gs-shadow-xs) !important;
}

textarea:focus {
    border-color: var(--gs-blue) !important;
    box-shadow: var(--gs-shadow-focus) !important;
    outline: none !important;
}

input[type="text"] {
    border-radius: var(--gs-radius-sm) !important;
    border: 1px solid var(--gs-border) !important;
    font-family: var(--gs-font) !important;
    transition: all var(--gs-duration) var(--gs-ease) !important;
}

input[type="text"]:focus {
    border-color: var(--gs-blue) !important;
    box-shadow: var(--gs-shadow-focus) !important;
}

.stButton > button {
    border-radius: var(--gs-radius-sm) !important;
    font-family: var(--gs-font) !important;
    font-weight: 600 !important;
    font-size: 0.875rem !important;
    padding: 0.5rem 1.25rem !important;
    transition: all var(--gs-duration) var(--gs-ease) !important;
    border: 1px solid var(--gs-border) !important;
    letter-spacing: -0.01em !important;
}

button[kind="primary"],
.stButton > button[data-testid="stBaseButton-primary"] {
    background: var(--gs-blue) !important;
    border-color: var(--gs-blue) !important;
    color: var(--gs-text-inverse) !important;
    box-shadow: var(--gs-shadow-sm) !important;
}

button[kind="primary"]:hover,
.stButton > button[data-testid="stBaseButton-primary"]:hover {
    background: var(--gs-blue-hover) !important;
    border-color: var(--gs-blue-hover) !important;
    box-shadow: var(--gs-shadow-md) !important;
    transform: translateY(-1px) !important;
}

.stButton > button:not([data-testid="stBaseButton-primary"]):hover {
    border-color: var(--gs-border-hover) !important;
    background: var(--gs-surface-subtle) !important;
}

/* ══════════════════════════════════════════════════════════
   SIDEBAR COMPONENTS
   ══════════════════════════════════════════════════════════ */
.gs-sidebar-brand {
    display: flex;
    align-items: center;
    gap: 0.625rem;
    margin-bottom: 0.25rem;
}

.gs-sidebar-logo {
    width: 28px;
    height: 28px;
    background: var(--gs-blue);
    border-radius: 7px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.875rem;
    color: white;
}

.gs-sidebar-name {
    font-size: 1.0625rem;
    font-weight: 800;
    color: var(--gs-text-primary);
    letter-spacing: -0.03em;
}

.gs-sidebar-tagline {
    color: var(--gs-text-tertiary);
    font-size: 0.8125rem;
    margin-top: 0;
    margin-bottom: 1.25rem;
    font-weight: 400;
}

.gs-progress-card {
    background: var(--gs-surface-subtle);
    border: 1px solid var(--gs-border);
    border-radius: var(--gs-radius-md);
    padding: 1rem;
    margin-bottom: 1rem;
}

.gs-progress-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    font-size: 0.8125rem;
    font-weight: 600;
    color: var(--gs-text-primary);
    margin-bottom: 0.25rem;
}

.gs-progress-sub {
    font-size: 0.75rem;
    color: var(--gs-text-tertiary);
}

.gs-progress-track {
    background: var(--gs-border);
    border-radius: var(--gs-radius-full);
    height: 6px;
    width: 100%;
    margin: 0.5rem 0 0;
    overflow: hidden;
}

.gs-progress-fill {
    background: var(--gs-blue);
    height: 100%;
    border-radius: var(--gs-radius-full);
    transition: width 0.5s var(--gs-ease);
}

.gs-helpline {
    background: var(--gs-surface-subtle);
    border: 1px solid var(--gs-border);
    border-radius: var(--gs-radius-md);
    padding: 1rem;
    margin-top: 1rem;
}

.gs-helpline-title {
    font-size: 0.8125rem;
    font-weight: 700;
    color: var(--gs-text-primary);
    margin-bottom: 0.625rem;
    display: flex;
    align-items: center;
    gap: 6px;
}

.gs-helpline-item {
    font-size: 0.8125rem;
    color: var(--gs-text-secondary);
    margin-bottom: 0.5rem;
    line-height: 1.5;
}

.gs-helpline-item strong {
    color: var(--gs-text-primary);
    font-weight: 600;
}

/* ── Expander Overrides ── */
div[data-testid="stExpander"] {
    background: var(--gs-surface) !important;
    border: 1px solid var(--gs-border) !important;
    border-radius: var(--gs-radius-md) !important;
    box-shadow: var(--gs-shadow-xs) !important;
    margin-bottom: 1rem !important;
}

/* ── Select box styling ── */
div[data-testid="stSelectbox"] > div > div {
    border-radius: var(--gs-radius-sm) !important;
}

/* ══════════════════════════════════════════════════════════
   ANIMATIONS
   ══════════════════════════════════════════════════════════ */
@keyframes gs-fadeIn {
    from { opacity: 0; transform: translateY(8px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes gs-slideUp {
    from { opacity: 0; transform: translateY(4px); }
    to { opacity: 1; transform: translateY(0); }
}

/* ══════════════════════════════════════════════════════════
   RESPONSIVE
   ══════════════════════════════════════════════════════════ */
@media (max-width: 768px) {
    .gs-cards { grid-template-columns: 1fr; }
    .gs-hero { padding: 1.5rem; }
    .gs-hero h1 { font-size: 1.5rem; }
    .gs-hero-stats { flex-wrap: wrap; gap: 1rem; }
    .gs-workspace { padding: 1.25rem; }
    .gs-toolbar { flex-wrap: wrap; gap: 0.5rem; padding: 0.75rem; }
    .gs-portals { flex-wrap: wrap; }
}
</style>
""",
    unsafe_allow_html=True,
)


# ──────────────────────────────────────────────────────────
# Session-state initialisation
# ──────────────────────────────────────────────────────────

def _init_state() -> None:
    """Ensure all session-state keys exist."""
    if "messages" not in st.session_state:
        st.session_state.messages = {k: [] for k in agent_keys()}
    if "active_agent" not in st.session_state:
        st.session_state.active_agent = agent_keys()[0]
    if "language" not in st.session_state:
        st.session_state.language = "English"
    if "session_code" not in st.session_state:
        st.session_state.session_code = generate_session_code()
    if "pending_quick" not in st.session_state:
        st.session_state.pending_quick = None
    if "progress" not in st.session_state:
        st.session_state.progress = {
            "death_cert": False,
            "bank_informed": False,
            "insurance_claim": False,
            "govt_schemes": False,
            "legal_heir": False,
        }
    if "family_memory" not in st.session_state:
        st.session_state.family_memory = {
            "deceased_name": "",
            "date_of_demise": "",
            "bank_name": "",
            "account_number": "",
            "claimant_name": "",
            "location": "",
        }

_init_state()


# ──────────────────────────────────────────────────────────
# Groq Agent & Multi-Language Loop
# ──────────────────────────────────────────────────────────

def call_groq_agent(system_prompt: str, history: list[dict], family_memory: dict, language: str = "English") -> tuple[str, dict | None]:
    """
    Execute autonomous agent loop with Groq Function Calling and Multi-Language Prompt Injection.
    """
    if not GROQ_API_KEY:
        return (
            "⚠️ **API Key Not Configured**\n\n"
            "Please add your Groq API key to the `.env` file:\n"
            "```env\nGROQ_API_KEY=gsk_your_key_here\n```\n"
            "Then restart the app.",
            None,
        )

    try:
        client = Groq(api_key=GROQ_API_KEY)

        # Inject family memory context into system prompt
        mem_items = [f"- {k.replace('_', ' ').title()}: {v}" for k, v in family_memory.items() if v]
        full_system_prompt = system_prompt
        if mem_items:
            full_system_prompt += (
                "\n\nKNOWN FAMILY CONTEXT MEMORY:\n" + "\n".join(mem_items) +
                "\nUse this context directly without asking the family again."
            )

        # Inject Language Instructions
        if language == "தமிழ் (Tamil)":
            full_system_prompt += (
                "\n\nCRITICAL LANGUAGE REQUIREMENT:\n"
                "You MUST write your entire response in clear, polite, and compassionate Tamil (தமிழ்).\n"
                "Translate all document names, steps, guidance, and questions into natural Tamil."
            )
        elif language == "हिंदी (Hindi)":
            full_system_prompt += (
                "\n\nCRITICAL LANGUAGE REQUIREMENT:\n"
                "You MUST write your entire response in clear, polite, and compassionate Hindi (हिंदी).\n"
                "Translate all guidance, steps, and explanations into natural Hindi."
            )

        messages = [{"role": "system", "content": full_system_prompt}] + history
        generated_pdf_data = None

        # First LLM completion call with tool definitions
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=TOOLS_SCHEMA,
            tool_choice="auto",
            max_tokens=1200,
            temperature=0.7,
        )

        response_message = response.choices[0].message

        # Check if the agent called any tools
        if response_message.tool_calls:
            messages.append(response_message)

            for tool_call in response_message.tool_calls:
                fn_name = tool_call.function.name
                fn_args = json.loads(tool_call.function.arguments) if tool_call.function.arguments else {}

                # Execute tool call
                result = execute_tool_call(fn_name, fn_args, family_memory)

                if result.get("action") == "pdf_generated":
                    generated_pdf_data = result

                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": json.dumps(result, default=str),
                })

            # Second LLM completion call to generate final response incorporating tool results
            second_response = client.chat.completions.create(
                model=MODEL,
                messages=messages,
                max_tokens=1000,
                temperature=0.7,
            )
            return second_response.choices[0].message.content, generated_pdf_data

        return response_message.content, None

    except Exception as exc:  # noqa: BLE001
        return (
            "😔 Something went wrong while connecting to the assistant. "
            f"Please try again.\n\n*Details: {exc!s}*",
            None,
        )


# ──────────────────────────────────────────────────────────
# Render Components
# ──────────────────────────────────────────────────────────

def render_top_nav() -> None:
    """Render premium top toolbar with Language, Save Progress, Continue, and Portal Links."""
    tb_col1, tb_col2, tb_col3 = st.columns([2.5, 1.5, 2.5])

    with tb_col1:
        st.markdown(
            """
            <div class="gs-toolbar">
                <div class="gs-toolbar-brand">
                    <div class="gs-logo">🕊️</div>
                    <span class="gs-wordmark">GriefSync</span>
                </div>
                <div class="gs-toolbar-status">
                    <span class="gs-dot"></span> Active
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with tb_col2:
        lang = st.selectbox(
            "Language",
            options=["English", "தமிழ் (Tamil)", "हिंदी (Hindi)"],
            index=["English", "தமிழ் (Tamil)", "हिंदी (Hindi)"].index(st.session_state.language),
            key="tb_select_lang",
            label_visibility="collapsed",
        )
        st.session_state.language = lang

    with tb_col3:
        code_col1, code_col2 = st.columns([1.3, 1.0])
        with code_col1:
            if st.button(f"💾 Save Progress ({st.session_state.session_code})", key="tb_btn_save", use_container_width=True):
                code = save_session(
                    st.session_state.session_code,
                    st.session_state.family_memory,
                    st.session_state.progress,
                    st.session_state.active_agent,
                    st.session_state.language,
                )
                st.session_state.session_code = code
                st.toast(f"✅ Progress Saved! Family ID: {code}")
        with code_col2:
            if st.button("📂 Continue", key="tb_btn_toggle_resume", use_container_width=True):
                st.session_state.show_resume_input = not st.session_state.get("show_resume_input", False)

    # Continue session input row
    if st.session_state.get("show_resume_input"):
        st.markdown("<div style='margin-top:0.25rem;'></div>", unsafe_allow_html=True)
        res_col1, res_col2 = st.columns([3, 1])
        with res_col1:
            r_code = st.text_input("Enter Family ID", placeholder="e.g. FAM-8921", key="tb_input_load_code", label_visibility="collapsed")
        with res_col2:
            if st.button("Load", key="tb_btn_load_action", use_container_width=True):
                sess_data = load_session(r_code)
                if sess_data:
                    st.session_state.session_code = sess_data["session_code"]
                    st.session_state.family_memory = sess_data["family_memory"]
                    st.session_state.progress = sess_data["progress"]
                    st.session_state.active_agent = sess_data["active_agent"]
                    st.session_state.language = sess_data["language"]
                    st.toast("✅ Family Session Loaded!")
                    st.rerun()
                else:
                    st.toast("❌ Invalid Family ID. Please check and try again.")

    # Official Portals bar
    st.markdown(
        """
        <div class="gs-portals">
            <span class="gs-portals-label">Official Portals</span>
            <a href="https://crstn.org" target="_blank">TN Death Certificate ↗</a>
            <span class="gs-portals-sep">●</span>
            <a href="https://tnesevai.tn.gov.in" target="_blank">TN Legal Heir ↗</a>
            <span class="gs-portals-sep">●</span>
            <a href="https://unifiedportal-mem.epfindia.gov.in" target="_blank">EPFO Portal ↗</a>
            <span class="gs-portals-sep">●</span>
            <a href="https://licindia.in" target="_blank">LIC Claims ↗</a>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_hero() -> None:
    """Render premium hero section."""
    st.markdown(
        """
        <div class="gs-hero">
            <div class="gs-hero-badge">🕊️ Bereavement Guidance Platform</div>
            <h1>Compassionate guidance when families need it most.</h1>
            <p>
                Navigate documents, bank processes, insurance claims, government schemes,
                and funeral arrangements with step-by-step AI assistance. Available in English, Tamil, and Hindi.
            </p>
            <div class="gs-hero-stats">
                <div class="gs-stat"><strong>40+</strong> Tasks Covered</div>
                <div class="gs-stat"><strong>6</strong> Specialized Guides</div>
                <div class="gs-stat"><strong>3</strong> Languages</div>
                <div class="gs-stat"><strong>5</strong> PDF Generators</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_action_cards() -> None:
    """Render feature cards."""
    st.markdown(
        """
        <div class="gs-cards">
            <div class="gs-card">
                <div class="gs-card-header">
                    <div class="gs-card-icon">📋</div>
                    <span class="gs-card-tag">Documents</span>
                </div>
                <h3>Essential Documentation</h3>
                <p>Know what to collect, where to apply, and priority timelines — death certificates, legal heir, succession.</p>
            </div>
            <div class="gs-card">
                <div class="gs-card-header">
                    <div class="gs-card-icon">📍</div>
                    <span class="gs-card-tag">Action Plan</span>
                </div>
                <h3>Structured Step-by-Step Plan</h3>
                <p>Break banking closures, insurance claims, and government pensions into clear, manageable milestones.</p>
            </div>
            <div class="gs-card">
                <div class="gs-card-header">
                    <div class="gs-card-icon">💬</div>
                    <span class="gs-card-tag">AI Assistant</span>
                </div>
                <h3>Compassionate AI Guidance</h3>
                <p>Ask tailored questions and receive immediate, empathetic answers from specialized guides — anytime.</p>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_chat_msg(msg: dict, agent: dict) -> None:
    """Render formatted chat message."""
    role = msg.get("role")
    content = msg.get("content", "")
    pdf_attachment = msg.get("pdf_data")

    if role == "user":
        st.markdown(
            f"""
            <div class="gs-msg gs-msg-user">
                <div class="gs-msg-meta gs-msg-meta-user">You</div>
                {_md_safe(content)}
            </div>
            """,
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
            <div class="gs-msg gs-msg-agent">
                <div class="gs-msg-meta gs-msg-meta-agent">{agent['icon']} {agent['label']}</div>
                {_md_safe(content)}
            </div>
            """,
            unsafe_allow_html=True,
        )
        if pdf_attachment:
            st.download_button(
                label=f"📥 Download: {pdf_attachment.get('filename', 'Letter.pdf')}",
                data=pdf_attachment["pdf_bytes"],
                file_name=pdf_attachment.get("filename", "Bank_Claim_Letter.pdf"),
                mime="application/pdf",
                type="primary",
                key=f"dl_pdf_{hash(content[:20])}",
            )


def _md_safe(text: str) -> str:
    """Sanitise and parse markdown text for display inside cards."""
    import re
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\*(.+?)\*", r"<em>\1</em>", text)
    text = text.replace("\n", "<br>")
    return text


# ──────────────────────────────────────────────────────────
# Sidebar
# ──────────────────────────────────────────────────────────

with st.sidebar:
    st.markdown(
        """
        <div class="gs-sidebar-brand">
            <div class="gs-sidebar-logo">🕊️</div>
            <span class="gs-sidebar-name">GriefSync</span>
        </div>
        <p class="gs-sidebar-tagline">
            You don't have to navigate this alone.
        </p>
        """,
        unsafe_allow_html=True,
    )

    labels = agent_labels()
    keys = agent_keys()
    current_idx = keys.index(st.session_state.active_agent)

    st.markdown("<div style='font-size:0.75rem;font-weight:700;color:#9CA3AF;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.375rem;'>Guides</div>", unsafe_allow_html=True)
    selected_label = st.radio(
        "Select Guide",
        options=labels,
        index=current_idx,
        label_visibility="collapsed",
    )

    selected_idx = labels.index(selected_label)
    st.session_state.active_agent = keys[selected_idx]

    # ── Family Session Save & Continue ──
    with st.expander("💾 Family Session", expanded=False):
        st.caption(f"Family ID: **{st.session_state.session_code}**")
        col_s1, col_s2 = st.columns(2)
        with col_s1:
            if st.button("Save Progress", key="btn_save_sess", use_container_width=True):
                code = save_session(
                    st.session_state.session_code,
                    st.session_state.family_memory,
                    st.session_state.progress,
                    st.session_state.active_agent,
                    st.session_state.language,
                )
                st.session_state.session_code = code
                st.success(f"Saved: {code}")
        with col_s2:
            load_code = st.text_input("Family ID", placeholder="FAM-XXXX", key="input_load_code", label_visibility="collapsed")
            if st.button("Continue", key="btn_load_sess", use_container_width=True):
                sess_data = load_session(load_code)
                if sess_data:
                    st.session_state.session_code = sess_data["session_code"]
                    st.session_state.family_memory = sess_data["family_memory"]
                    st.session_state.progress = sess_data["progress"]
                    st.session_state.active_agent = sess_data["active_agent"]
                    st.session_state.language = sess_data["language"]
                    st.success("Loaded!")
                    st.rerun()
                else:
                    st.error("Invalid ID")

    # ── Family Memory ──
    with st.expander("🧠 Family Context", expanded=False):
        st.caption("Details automatically extracted by the AI or entered by you.")
        mem = st.session_state.family_memory
        mem["deceased_name"] = st.text_input("Deceased Name", value=mem.get("deceased_name", ""), key="mem_dec")
        mem["date_of_demise"] = st.text_input("Date of Demise", value=mem.get("date_of_demise", ""), key="mem_date")
        mem["bank_name"] = st.text_input("Primary Bank", value=mem.get("bank_name", ""), key="mem_bank")
        mem["account_number"] = st.text_input("Account Number", value=mem.get("account_number", ""), key="mem_acc")
        mem["claimant_name"] = st.text_input("Claimant / Heir", value=mem.get("claimant_name", ""), key="mem_clm")
        mem["location"] = st.text_input("City / State", value=mem.get("location", ""), key="mem_loc")

    # ── Progress Tracker ──
    completed_tasks = sum(1 for v in st.session_state.progress.values() if v)
    total_tasks = len(st.session_state.progress)
    pct = int((completed_tasks / total_tasks) * 100) if total_tasks > 0 else 0

    st.markdown(
        f"""
        <div class="gs-progress-card">
            <div class="gs-progress-header">
                <span>Progress</span>
                <span>{pct}%</span>
            </div>
            <div class="gs-progress-sub">{completed_tasks} of {total_tasks} milestones</div>
            <div class="gs-progress-track">
                <div class="gs-progress-fill" style="width: {pct}%;"></div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.session_state.progress["death_cert"] = st.checkbox(
        "Death Certificate obtained",
        value=st.session_state.progress["death_cert"],
        key="cb_dc",
    )
    st.session_state.progress["bank_informed"] = st.checkbox(
        "Bank account informed",
        value=st.session_state.progress["bank_informed"],
        key="cb_bank",
    )
    st.session_state.progress["insurance_claim"] = st.checkbox(
        "Insurance claim filed",
        value=st.session_state.progress["insurance_claim"],
        key="cb_ins",
    )
    st.session_state.progress["govt_schemes"] = st.checkbox(
        "Government schemes reviewed",
        value=st.session_state.progress["govt_schemes"],
        key="cb_gov",
    )
    st.session_state.progress["legal_heir"] = st.checkbox(
        "Legal Heir Certificate applied",
        value=st.session_state.progress["legal_heir"],
        key="cb_lh",
    )

    st.markdown("<div style='margin-top:0.5rem;'></div>", unsafe_allow_html=True)
    checklist_pdf_bytes = generate_checklist_pdf(st.session_state.progress)
    st.download_button(
        label="📥 Export Checklist (PDF)",
        data=checklist_pdf_bytes,
        file_name="GriefSync_Checklist.pdf",
        mime="application/pdf",
        use_container_width=True,
    )

    # ── Helpline ──
    st.markdown(
        """
        <div class="gs-helpline">
            <div class="gs-helpline-title">💚 Crisis Helplines</div>
            <div class="gs-helpline-item">
                <strong>iCall</strong><br>
                9152987821 (Mon–Sat, 8am–10pm)
            </div>
            <div class="gs-helpline-item" style="margin-bottom:0;">
                <strong>Vandrevala Foundation</strong><br>
                1860-2662-345 (24/7)
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


# ──────────────────────────────────────────────────────────
# Main Workspace
# ──────────────────────────────────────────────────────────

render_top_nav()
render_hero()
render_action_cards()

active_key = st.session_state.active_agent
agent = get_agent(active_key)
chat_history = st.session_state.messages[active_key]

# ── AI Workspace ──
st.markdown('<div class="gs-workspace">', unsafe_allow_html=True)

st.markdown(
    f"""
    <div class="gs-workspace-header">
        <div class="gs-agent-info">
            <div class="gs-agent-avatar">{agent['icon']}</div>
            <div>
                <h3 class="gs-agent-name">{agent['label']}</h3>
                <div class="gs-agent-sub">GriefSync · {st.session_state.language}</div>
            </div>
        </div>
        <div class="gs-welcome-badge">{agent['welcome']}</div>
    </div>
    """,
    unsafe_allow_html=True,
)

if chat_history:
    for msg in chat_history:
        render_chat_msg(msg, agent)
else:
    st.markdown(
        f"""
        <div class="gs-msg gs-msg-agent">
            <div class="gs-msg-meta gs-msg-meta-agent">{agent['icon']} {agent['label']}</div>
            Hello. I'm your <strong>{agent['label']}</strong> — here to help you through this. I can generate official letters, look up requirements, and guide you step by step. How can I assist you today?
        </div>
        """,
        unsafe_allow_html=True,
    )

# ── Suggested Questions ──
if not chat_history:
    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
    st.markdown("<div style='font-size:0.8125rem;font-weight:600;color:#9CA3AF;margin-bottom:0.5rem;'>Suggested</div>", unsafe_allow_html=True)

    qq_cols = st.columns(len(agent["quick_questions"]))
    for i, q in enumerate(agent["quick_questions"]):
        with qq_cols[i]:
            if st.button(q, key=f"qq_{active_key}_{i}", use_container_width=True):
                st.session_state.user_input = q
                st.rerun()

st.markdown('</div>', unsafe_allow_html=True)


# ── Dynamic Agent Tools ──
mem = st.session_state.family_memory

if active_key == "bank_guide":
    with st.expander("⚡ Bank Tools — Claim Intimation Letter (PDF)", expanded=False):
        st.markdown("##### Official Bank Account Claim Letter")
        st.caption("Fill in or let the AI auto-generate this PDF.")
        col_a, col_b = st.columns(2)
        with col_a:
            b_name = st.text_input("Bank Name *", value=mem.get("bank_name", ""), placeholder="e.g. State Bank of India", key="pdf_b_name")
            b_branch = st.text_input("Branch Name *", placeholder="e.g. Adyar Branch, Chennai", key="pdf_b_branch")
            dec_name = st.text_input("Deceased Name *", value=mem.get("deceased_name", ""), placeholder="e.g. K. Ramesh", key="pdf_dec_name")
        with col_b:
            acc_no = st.text_input("Account Number *", value=mem.get("account_number", ""), placeholder="e.g. 30123456789", key="pdf_acc_no")
            clm_name = st.text_input("Claimant Name *", value=mem.get("claimant_name", ""), placeholder="e.g. R. Suresh", key="pdf_clm_name")
            demise_date = st.text_input("Date of Demise *", value=mem.get("date_of_demise", ""), placeholder="e.g. 15/07/2026", key="pdf_demise_date")

        errs = validate_bank_form_inputs(b_name, b_branch, dec_name, acc_no, clm_name, demise_date)
        if not errs:
            pdf_b = generate_bank_claim_pdf(b_name.strip(), dec_name.strip(), clm_name.strip(), acc_no.strip(), demise_date.strip(), b_branch.strip())
            st.download_button("📥 Download Letter (PDF)", data=pdf_b, file_name=f"Bank_Claim_{b_name.strip()}.pdf", mime="application/pdf", type="primary", use_container_width=True)
        else:
            st.warning("⚠️ " + " | ".join(errs))

elif active_key == "document_guide":
    with st.expander("⚡ Document Tools — Application Request Letter (PDF)", expanded=False):
        st.markdown("##### Official Document Application Letter")
        st.caption("Generate a pre-filled request letter for government offices.")
        col_a, col_b = st.columns(2)
        with col_a:
            off_name = st.text_input("Office / Authority *", placeholder="e.g. Taluk Office Adyar", key="pdf_doc_off")
            doc_name = st.text_input("Document Requested *", placeholder="e.g. Legal Heir Certificate", key="pdf_doc_type")
        with col_b:
            app_name = st.text_input("Applicant Name *", value=mem.get("claimant_name", ""), placeholder="e.g. R. Suresh", key="pdf_doc_app")
            dec_name = st.text_input("Deceased Name *", value=mem.get("deceased_name", ""), placeholder="e.g. K. Ramesh", key="pdf_doc_dec")
            demise_date = st.text_input("Date of Demise *", value=mem.get("date_of_demise", ""), placeholder="e.g. 15/07/2026", key="pdf_doc_date")

        if off_name and doc_name and app_name and dec_name:
            pdf_b = generate_document_intimation_pdf(off_name.strip(), doc_name.strip(), dec_name.strip(), app_name.strip(), demise_date.strip())
            st.download_button("📥 Download Letter (PDF)", data=pdf_b, file_name=f"Document_Request_{doc_name.strip()}.pdf", mime="application/pdf", type="primary", use_container_width=True)
        else:
            st.info("Fill in the details above to generate your letter.")

elif active_key == "insurance_guide":
    with st.expander("⚡ Insurance Tools — Death Claim Letter (PDF)", expanded=False):
        st.markdown("##### Insurance Death Claim Intimation Letter")
        st.caption("Generate a formal claim letter for insurance providers.")
        col_a, col_b = st.columns(2)
        with col_a:
            ins_name = st.text_input("Insurance Company *", placeholder="e.g. LIC of India", key="pdf_ins_co")
            pol_no = st.text_input("Policy Number *", placeholder="e.g. 701234567", key="pdf_ins_pol")
        with col_b:
            nom_name = st.text_input("Nominee Name *", value=mem.get("claimant_name", ""), placeholder="e.g. R. Suresh", key="pdf_ins_nom")
            dec_name = st.text_input("Deceased Assured *", value=mem.get("deceased_name", ""), placeholder="e.g. K. Ramesh", key="pdf_ins_dec")
            demise_date = st.text_input("Date of Demise *", value=mem.get("date_of_demise", ""), placeholder="e.g. 15/07/2026", key="pdf_ins_date")

        if ins_name and pol_no and nom_name and dec_name:
            pdf_b = generate_insurance_claim_pdf(ins_name.strip(), pol_no.strip(), dec_name.strip(), nom_name.strip(), demise_date.strip())
            st.download_button("📥 Download Letter (PDF)", data=pdf_b, file_name=f"Insurance_Claim_{pol_no.strip()}.pdf", mime="application/pdf", type="primary", use_container_width=True)
        else:
            st.info("Fill in policy details to generate your letter.")

elif active_key == "scheme_guide":
    with st.expander("⚡ Scheme Tools — Government Claim Letter (PDF)", expanded=False):
        st.markdown("##### Government Scheme Claim Letter")
        st.caption("Generate a claim letter for PMJJBY, EPF, or state pensions.")
        col_a, col_b = st.columns(2)
        with col_a:
            sch_office = st.text_input("Office / Scheme *", placeholder="e.g. SBI Branch (PMJJBY)", key="pdf_sch_off")
            sch_doc = st.text_input("Scheme / Form *", placeholder="e.g. PMJJBY Claim", key="pdf_sch_doc")
        with col_b:
            nom_name = st.text_input("Beneficiary Name *", value=mem.get("claimant_name", ""), placeholder="e.g. R. Suresh", key="pdf_sch_nom")
            dec_name = st.text_input("Deceased Member *", value=mem.get("deceased_name", ""), placeholder="e.g. K. Ramesh", key="pdf_sch_dec")
            demise_date = st.text_input("Date of Demise *", value=mem.get("date_of_demise", ""), placeholder="e.g. 15/07/2026", key="pdf_sch_date")

        if sch_office and sch_doc and nom_name and dec_name:
            pdf_b = generate_document_intimation_pdf(sch_office.strip(), sch_doc.strip(), dec_name.strip(), nom_name.strip(), demise_date.strip())
            st.download_button("📥 Download Letter (PDF)", data=pdf_b, file_name="Scheme_Claim.pdf", mime="application/pdf", type="primary", use_container_width=True)
        else:
            st.info("Enter scheme and beneficiary details to generate your letter.")

elif active_key == "funeral_guide":
    with st.expander("⚡ Funeral Tools — Rites Checklist (PDF)", expanded=False):
        st.markdown("##### Funeral & Last Rites Checklist")
        st.caption("Export a printable checklist of rituals and practical arrangements.")
        checklist_pdf_bytes = generate_checklist_pdf(st.session_state.progress)
        st.download_button("📥 Download Checklist (PDF)", data=checklist_pdf_bytes, file_name="Funeral_Checklist.pdf", mime="application/pdf", type="primary", use_container_width=True)

elif active_key == "grief_support":
    with st.expander("⚡ Grief Tools — Support & Helpline Guide (PDF)", expanded=False):
        st.markdown("##### Crisis & Grief Support Resource Guide")
        st.caption("Download a print-ready emergency helpline reference card.")
        contact_person = mem.get("claimant_name") or "Family Member"
        grief_pdf = generate_grief_support_pdf(contact_person)
        st.download_button("📥 Download Resource Card (PDF)", data=grief_pdf, file_name="Grief_Support_Card.pdf", mime="application/pdf", type="primary", use_container_width=True)


# ── Chat Input ──
st.markdown("")

user_input = st.text_area(
    "Your message",
    placeholder=f"Ask a question, request a letter, or describe your situation...",
    height=90,
    label_visibility="collapsed",
    key="user_input",
)

def handle_send():
    if st.session_state.user_input and st.session_state.user_input.strip():
        st.session_state.pending_message = st.session_state.user_input.strip()
    st.session_state.user_input = ""

btn_col1, btn_col2 = st.columns([4, 1])
with btn_col1:
    send_clicked = st.button(
        "Send Message →", type="primary", use_container_width=True, on_click=handle_send
    )
with btn_col2:
    clear_clicked = st.button("Clear 🗑️", use_container_width=True)

st.markdown(
    """
    <div style="text-align:center;font-size:0.75rem;color:#9CA3AF;margin-top:0.5rem;">
        🔒 Private & Secure · Your data stays on your device.
    </div>
    """,
    unsafe_allow_html=True,
)

# ── Message Processing ──
if st.session_state.get("pending_message"):
    cleaned = st.session_state.pending_message
    st.session_state.pending_message = None

    st.session_state.messages[active_key].append(
        {"role": "user", "content": cleaned}
    )

    with st.spinner(f"Thinking..."):
        reply_text, pdf_data = call_groq_agent(
            agent["system_prompt"],
            st.session_state.messages[active_key],
            st.session_state.family_memory,
            st.session_state.language,
        )

    assistant_msg = {"role": "assistant", "content": reply_text}
    if pdf_data:
        assistant_msg["pdf_data"] = pdf_data

    st.session_state.messages[active_key].append(assistant_msg)
    st.rerun()

# ── Clear Chat ──
if clear_clicked:
    st.session_state.messages[active_key] = []
    st.rerun()
