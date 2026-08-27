"""Streamlit UI for AI Support & TAM Intelligence Platform."""
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

import streamlit as st
import json
from datetime import datetime

# ─── Page Config ───────────────────────────────────────────────
st.set_page_config(
    page_title="AI Support & TAM Intelligence",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── Custom CSS ────────────────────────────────────────────────
st.markdown("""
<style>
/* ─── Import Google Font ──────────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500&display=swap');

/* ─── Root Variables ──────────────────────────────────────── */
:root {
    --primary: #7c3aed;
    --primary-light: #a78bfa;
    --primary-dark: #5b21b6;
    --secondary: #06b6d4;
    --accent: #f472b6;
    --success: #10b981;
    --warning: #f59e0b;
    --danger: #ef4444;
    --info: #3b82f6;
    --bg-primary: #f8fafc;
    --bg-secondary: #f1f5f9;
    --bg-card: #ffffff;
    --bg-card-hover: #f8fafc;
    --text-primary: #0f172a;
    --text-secondary: #1e293b;
    --text-muted: #334155;
    --border-color: #e2e8f0;
    --border-hover: #7c3aed;
    --shadow-sm: 0 1px 3px rgba(0, 0, 0, 0.08);
    --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.1);
    --shadow-lg: 0 10px 30px rgba(0, 0, 0, 0.12);
    --shadow-xl: 0 20px 50px rgba(0, 0, 0, 0.15);
}

/* ─── Global Styling ──────────────────────────────────────── */
.stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    background: var(--bg-primary) !important;
    color: var(--text-primary) !important;
}

/* ─── Light Background ────────────────────────────────────── */
.stApp::before {
    content: '';
    position: fixed;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: 
        radial-gradient(ellipse at 20% 80%, rgba(124, 58, 237, 0.05) 0%, transparent 50%),
        radial-gradient(ellipse at 80% 20%, rgba(6, 182, 212, 0.05) 0%, transparent 50%),
        linear-gradient(180deg, #f8fafc 0%, #f1f5f9 100%);
    z-index: -1;
}

/* ─── Sidebar Styling ─────────────────────────────────────── */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%) !important;
    border-right: 1px solid var(--border-color);
    box-shadow: 2px 0 10px rgba(0, 0, 0, 0.05);
}

section[data-testid="stSidebar"] .stRadio > div {
    gap: 8px;
}

section[data-testid="stSidebar"] .stRadio > div > label {
    background: rgba(124, 58, 237, 0.03);
    border: 1px solid transparent;
    border-radius: 12px;
    padding: 14px 18px;
    transition: all 0.3s ease;
    color: #1e293b !important;
}

section[data-testid="stSidebar"] .stRadio > div > label span,
section[data-testid="stSidebar"] .stRadio > div > label p,
section[data-testid="stSidebar"] .stRadio > div > label div {
    color: #1e293b !important;
    opacity: 1 !important;
    visibility: visible !important;
}

/* Force all text in sidebar to be visible */
section[data-testid="stSidebar"] * {
    color: #1e293b !important;
}

section[data-testid="stSidebar"] [data-checked="true"] * {
    color: #7c3aed !important;
}

section[data-testid="stSidebar"] .stRadio > div > label:hover {
    background: rgba(124, 58, 237, 0.08);
    border-color: rgba(124, 58, 237, 0.2);
    transform: translateX(6px);
    color: #7c3aed !important;
}

section[data-testid="stSidebar"] .stRadio > div > label[data-checked="true"] {
    background: linear-gradient(135deg, rgba(124, 58, 237, 0.1) 0%, rgba(6, 182, 212, 0.08) 100%);
    border: 1px solid rgba(124, 58, 237, 0.3);
    box-shadow: var(--shadow-md);
    transform: translateX(6px);
    color: #7c3aed !important;
    font-weight: 600;
}



/* ─── Card Styling ────────────────────────────────────────── */
div[data-testid="stMetric"] {
    background: var(--bg-card);
    border: 1px solid var(--border-color);
    border-radius: 16px;
    padding: 24px;
    box-shadow: var(--shadow-sm);
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

div[data-testid="stMetric"]::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, #7c3aed, #06b6d4, #f472b6);
    opacity: 0;
    transition: opacity 0.3s ease;
}

div[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-lg);
    border-color: rgba(124, 58, 237, 0.3);
}

div[data-testid="stMetric"]:hover::before {
    opacity: 1;
}

div[data-testid="stMetric"] label {
    color: #1e293b !important;
    font-weight: 600;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.08em;
}

div[data-testid="stMetric"] div[data-testid="stMetricValue"] {
    color: #0f172a !important;
    font-weight: 800;
    font-size: 1.8rem;
}

div[data-testid="stMetric"] div[data-testid="stMetricDelta"] > div {
    color: #10b981 !important;
}

/* ─── Button Styling ──────────────────────────────────────── */
.stButton > button {
    background: linear-gradient(135deg, #7c3aed 0%, #6d28d9 100%);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 14px 28px;
    font-weight: 700;
    font-size: 0.95rem;
    transition: all 0.3s ease;
    box-shadow: 0 4px 15px rgba(124, 58, 237, 0.3);
    text-transform: uppercase;
    letter-spacing: 0.03em;
}

.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 25px rgba(124, 58, 237, 0.4);
    background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
}

.stButton > button:active {
    transform: translateY(0);
}

.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #06b6d4 0%, #0891b2 100%);
    box-shadow: 0 4px 15px rgba(6, 182, 212, 0.3);
}

.stButton > button[kind="primary"]:hover {
    box-shadow: 0 8px 25px rgba(6, 182, 212, 0.4);
    background: linear-gradient(135deg, #22d3ee 0%, #06b6d4 100%);
}

.stButton > button[kind="secondary"] {
    background: white;
    color: var(--primary);
    border: 2px solid var(--border-color);
    box-shadow: var(--shadow-sm);
}

.stButton > button[kind="secondary"]:hover {
    background: rgba(124, 58, 237, 0.05);
    border-color: var(--primary);
    box-shadow: var(--shadow-md);
}

/* ─── Input Styling ───────────────────────────────────────── */
.stTextInput > div > div > input,
.stTextArea > div > div > textarea {
    background: white !important;
    border: 2px solid var(--border-color) !important;
    border-radius: 12px !important;
    color: var(--text-primary) !important;
    padding: 14px 18px !important;
    transition: all 0.3s ease !important;
    font-size: 1rem !important;
}

.stTextInput > div > div > input:focus,
.stTextArea > div > div > textarea:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 4px rgba(124, 58, 237, 0.1) !important;
}

.stTextInput > div > div > input::placeholder,
.stTextArea > div > div > textarea::placeholder {
    color: var(--text-muted) !important;
}

/* ─── Selectbox Styling ───────────────────────────────────── */
.stSelectbox > div > div {
    background: white !important;
    border: 2px solid var(--border-color) !important;
    border-radius: 12px !important;
    color: var(--text-primary) !important;
    transition: all 0.3s ease !important;
}

.stSelectbox > div > div:hover {
    border-color: var(--primary) !important;
}

.stSelectbox > div > div:focus-within {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 4px rgba(124, 58, 237, 0.1) !important;
}

/* ─── Expander Styling ────────────────────────────────────── */
.streamlit-expanderHeader {
    background: white !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 12px !important;
    padding: 14px 18px !important;
    color: var(--text-primary) !important;
    font-weight: 600 !important;
    transition: all 0.3s ease !important;
}

.streamlit-expanderHeader:hover {
    border-color: var(--primary) !important;
    background: rgba(124, 58, 237, 0.03) !important;
    box-shadow: var(--shadow-sm) !important;
}

/* ─── Alert Styling ───────────────────────────────────────── */
.stAlert {
    border-radius: 12px !important;
    border: none !important;
    padding: 16px 20px !important;
    box-shadow: var(--shadow-sm);
}

div[data-baseweb="notification"][kind="positive"] {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.1) 0%, rgba(6, 182, 212, 0.1) 100%) !important;
    border-left: 4px solid #10b981 !important;
    color: #065f46 !important;
}

div[data-baseweb="notification"][kind="warning"] {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.1) 0%, rgba(251, 146, 60, 0.1) 100%) !important;
    border-left: 4px solid #f59e0b !important;
    color: #92400e !important;
}

div[data-baseweb="notification"][kind="error"] {
    background: linear-gradient(135deg, rgba(239, 68, 68, 0.1) 0%, rgba(244, 114, 182, 0.1) 100%) !important;
    border-left: 4px solid #ef4444 !important;
    color: #991b1b !important;
}

div[data-baseweb="notification"][kind="info"] {
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.1) 0%, rgba(124, 58, 237, 0.1) 100%) !important;
    border-left: 4px solid #3b82f6 !important;
    color: #1e40af !important;
}

/* ─── Custom Cards ────────────────────────────────────────── */
.gradient-card {
    background: white;
    border: 1px solid var(--border-color);
    border-radius: 16px;
    padding: 28px;
    margin: 16px 0;
    box-shadow: var(--shadow-sm);
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.gradient-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, #7c3aed, #06b6d4, #f472b6);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.gradient-card:hover {
    border-color: rgba(124, 58, 237, 0.3);
    box-shadow: var(--shadow-lg);
    transform: translateY(-2px);
}

.gradient-card:hover::before {
    opacity: 1;
}

/* ─── Hero Section ────────────────────────────────────────── */
.hero-section {
    background: linear-gradient(135deg, #7c3aed 0%, #6d28d9 25%, #4c1d95 50%, #0891b2 75%, #06b6d4 100%);
    border-radius: 20px;
    padding: 48px;
    margin-bottom: 32px;
    text-align: center;
    animation: fadeInUp 0.6s ease;
    box-shadow: 0 20px 60px rgba(124, 58, 237, 0.3);
    position: relative;
    overflow: hidden;
}

.hero-section::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: 
        radial-gradient(circle at 20% 80%, rgba(255, 255, 255, 0.15) 0%, transparent 40%),
        radial-gradient(circle at 80% 20%, rgba(255, 255, 255, 0.1) 0%, transparent 40%);
    pointer-events: none;
}

.hero-section h1 {
    color: white !important;
    font-size: 2.8rem !important;
    font-weight: 800 !important;
    margin-bottom: 12px !important;
    text-shadow: 0 2px 10px rgba(0, 0, 0, 0.2);
    position: relative;
    z-index: 1;
}

.hero-section p {
    color: rgba(255, 255, 255, 0.95) !important;
    font-size: 1.15rem !important;
    max-width: 700px !important;
    margin: 0 auto !important;
    position: relative;
    z-index: 1;
    line-height: 1.7;
}

/* ─── Animations ──────────────────────────────────────────── */
@keyframes fadeInUp {
    from {
        opacity: 0;
        transform: translateY(20px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

@keyframes fadeInLeft {
    from {
        opacity: 0;
        transform: translateX(-20px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

@keyframes fadeInRight {
    from {
        opacity: 0;
        transform: translateX(20px);
    }
    to {
        opacity: 1;
        transform: translateX(0);
    }
}

@keyframes pulse {
    0%, 100% {
        opacity: 1;
        transform: scale(1);
    }
    50% {
        opacity: 0.8;
        transform: scale(1.05);
    }
}

.animate-fade-in {
    animation: fadeInUp 0.5s ease;
}

.animate-fade-in-left {
    animation: fadeInLeft 0.5s ease;
}

.animate-fade-in-right {
    animation: fadeInRight 0.5s ease;
}

.animate-pulse {
    animation: pulse 2s ease-in-out infinite;
}

/* ─── Urgency Badges ──────────────────────────────────────── */
.urgency-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 10px 20px;
    border-radius: 24px;
    font-weight: 700;
    font-size: 0.9rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.urgency-p1 {
    background: linear-gradient(135deg, rgba(239, 68, 68, 0.15) 0%, rgba(220, 38, 38, 0.15) 100%);
    border: 2px solid rgba(239, 68, 68, 0.5);
    color: #dc2626;
}

.urgency-p2 {
    background: linear-gradient(135deg, rgba(249, 115, 22, 0.15) 0%, rgba(234, 88, 12, 0.15) 100%);
    border: 2px solid rgba(249, 115, 22, 0.5);
    color: #ea580c;
}

.urgency-p3 {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.15) 0%, rgba(202, 138, 4, 0.15) 100%);
    border: 2px solid rgba(245, 158, 11, 0.5);
    color: #d97706;
}

.urgency-p4 {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.15) 0%, rgba(5, 150, 105, 0.15) 100%);
    border: 2px solid rgba(16, 185, 129, 0.5);
    color: #059669;
}

/* ─── Risk Badges ─────────────────────────────────────────── */
.risk-badge {
    display: inline-flex;
    align-items: center;
    gap: 8px;
    padding: 8px 16px;
    border-radius: 20px;
    font-weight: 700;
    font-size: 0.8rem;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.risk-churn {
    background: rgba(239, 68, 68, 0.1);
    border: 1px solid rgba(239, 68, 68, 0.4);
    color: #dc2626;
}

.risk-escalation {
    background: rgba(249, 115, 22, 0.1);
    border: 1px solid rgba(249, 115, 22, 0.4);
    color: #ea580c;
}

.risk-recurring {
    background: rgba(139, 92, 246, 0.1);
    border: 1px solid rgba(139, 92, 246, 0.4);
    color: #7c3aed;
}

/* ─── Feature Cards ───────────────────────────────────────── */
.feature-card {
    background: white;
    border: 1px solid var(--border-color);
    border-radius: 16px;
    padding: 32px;
    text-align: center;
    transition: all 0.3s ease;
    height: 100%;
    position: relative;
    overflow: hidden;
}

.feature-card::after {
    content: '';
    position: absolute;
    bottom: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, #7c3aed, #06b6d4);
    transform: scaleX(0);
    transition: transform 0.3s ease;
}

.feature-card:hover {
    transform: translateY(-6px);
    box-shadow: var(--shadow-lg);
    border-color: rgba(124, 58, 237, 0.3);
}

.feature-card:hover::after {
    transform: scaleX(1);
}

.feature-card h3 {
    color: var(--text-primary) !important;
    font-size: 1.15rem !important;
    margin: 16px 0 10px 0 !important;
    font-weight: 700 !important;
}

.feature-card p {
    color: #1e293b !important;
    font-size: 0.95rem !important;
    margin: 0 !important;
    line-height: 1.6;
}

.feature-icon {
    font-size: 3rem !important;
    margin-bottom: 16px !important;
}

/* ─── Stat Cards ──────────────────────────────────────────── */
.stat-card {
    background: white;
    border: 1px solid var(--border-color);
    border-radius: 16px;
    padding: 24px;
    text-align: center;
    transition: all 0.3s ease;
    position: relative;
    overflow: hidden;
}

.stat-card::before {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    height: 3px;
    background: linear-gradient(90deg, #7c3aed, #06b6d4, #f472b6);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.stat-card:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-lg);
}

.stat-card:hover::before {
    opacity: 1;
}

.stat-value {
    font-size: 2.2rem !important;
    font-weight: 800 !important;
    background: linear-gradient(135deg, #7c3aed, #06b6d4);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    line-height: 1.2;
}

.stat-label {
    color: #1e293b !important;
    font-size: 0.8rem !important;
    margin-top: 8px !important;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    font-weight: 600;
}

/* ─── Table Styling ───────────────────────────────────────── */
.stDataFrame {
    border-radius: 12px !important;
    overflow: hidden;
    border: 1px solid var(--border-color) !important;
    box-shadow: var(--shadow-sm) !important;
}

/* ─── Progress Bar ────────────────────────────────────────── */
.stProgress > div > div > div {
    background: linear-gradient(90deg, #7c3aed, #06b6d4) !important;
    border-radius: 10px !important;
    height: 8px !important;
}

/* ─── Header Styling ──────────────────────────────────────── */
h1, h2, h3, h4 {
    color: #0f172a !important;
}

h1 {
    font-weight: 800 !important;
    letter-spacing: -0.02em !important;
}

h2, h3 {
    font-weight: 700 !important;
}

/* ─── Divider Styling ─────────────────────────────────────── */
hr {
    border: none !important;
    height: 1px !important;
    background: linear-gradient(90deg, transparent 0%, var(--border-color) 50%, transparent 100%) !important;
    margin: 24px 0 !important;
}

/* ─── Custom Scrollbar ────────────────────────────────────── */
::-webkit-scrollbar {
    width: 8px;
    height: 8px;
}

::-webkit-scrollbar-track {
    background: var(--bg-secondary);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb {
    background: linear-gradient(135deg, #7c3aed 0%, #6d28d9 100%);
    border-radius: 4px;
}

::-webkit-scrollbar-thumb:hover {
    background: linear-gradient(135deg, #8b5cf6 0%, #7c3aed 100%);
}

/* ─── Markdown Styling ────────────────────────────────────── */
.stMarkdown p {
    color: #1e293b;
    line-height: 1.7;
}

.stMarkdown ul, .stMarkdown ol {
    color: #1e293b;
}

.stMarkdown li {
    margin-bottom: 8px;
    line-height: 1.6;
}

.stMarkdown strong {
    color: var(--text-primary);
}

/* ─── Container Styling ───────────────────────────────────── */
.block-container {
    padding-top: 2rem !important;
    padding-bottom: 2rem !important;
    max-width: 1200px !important;
}

/* ─── Logo Animation ──────────────────────────────────────── */
.logo-animate {
    display: inline-block;
    animation: bounce 2s ease infinite;
}

@keyframes bounce {
    0%, 100% {
        transform: translateY(0);
    }
    50% {
        transform: translateY(-10px);
    }
}

/* ─── Pulse Dot ───────────────────────────────────────────── */
.pulse-dot {
    display: inline-block;
    width: 12px;
    height: 12px;
    border-radius: 50%;
    background: #10b981;
    margin-right: 8px;
    animation: pulseDot 2s ease-in-out infinite;
}

@keyframes pulseDot {
    0%, 100% {
        box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.7);
    }
    50% {
        box-shadow: 0 0 0 8px rgba(16, 185, 129, 0);
    }
}

/* ─── Evidence Quote ──────────────────────────────────────── */
.evidence-quote {
    background: var(--bg-secondary);
    border-left: 4px solid var(--primary);
    border-radius: 0 12px 12px 0;
    padding: 16px 20px;
    margin: 12px 0;
    font-style: italic;
    color: var(--text-secondary);
}

/* ─── Success Box ─────────────────────────────────────────── */
.success-box {
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.08) 0%, rgba(6, 182, 212, 0.08) 100%);
    border: 1px solid rgba(16, 185, 129, 0.3);
    border-radius: 16px;
    padding: 24px;
    margin: 16px 0;
    animation: fadeInUp 0.5s ease;
}

.success-box h3 {
    color: #059669 !important;
    margin-bottom: 8px !important;
}

.success-box p {
    color: var(--text-secondary) !important;
    margin: 0 !important;
}

/* ─── Warning Box ─────────────────────────────────────────── */
.warning-box {
    background: linear-gradient(135deg, rgba(245, 158, 11, 0.08) 0%, rgba(251, 146, 60, 0.08) 100%);
    border: 1px solid rgba(245, 158, 11, 0.3);
    border-radius: 16px;
    padding: 24px;
    margin: 16px 0;
    animation: fadeInUp 0.5s ease;
}

/* ─── Code Styling ────────────────────────────────────────── */
code {
    background: rgba(124, 58, 237, 0.1) !important;
    color: var(--primary) !important;
    padding: 4px 8px !important;
    border-radius: 6px !important;
    font-size: 0.9em !important;
    font-family: 'JetBrains Mono', monospace !important;
}

pre {
    background: var(--bg-secondary) !important;
    border: 1px solid var(--border-color) !important;
    border-radius: 12px !important;
    padding: 16px !important;
    color: var(--text-primary) !important;
    font-family: 'JetBrains Mono', monospace !important;
}

/* ─── Footer Styling ──────────────────────────────────────── */
.footer {
    text-align: center;
    padding: 28px;
    color: var(--text-muted);
    font-size: 0.85rem;
    border-top: 1px solid var(--border-color);
    margin-top: 48px;
    background: white;
    border-radius: 16px 16px 0 0;
}

.footer p {
    color: #1e293b !important;
    margin: 4px 0 !important;
}

/* ─── Badge Styling ───────────────────────────────────────── */
.badge {
    display: inline-flex;
    align-items: center;
    gap: 6px;
    padding: 6px 14px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.05em;
}

.badge-success {
    background: rgba(16, 185, 129, 0.1);
    color: #059669;
    border: 1px solid rgba(16, 185, 129, 0.3);
}

.badge-warning {
    background: rgba(245, 158, 11, 0.1);
    color: #d97706;
    border: 1px solid rgba(245, 158, 11, 0.3);
}

.badge-danger {
    background: rgba(239, 68, 68, 0.1);
    color: #dc2626;
    border: 1px solid rgba(239, 68, 68, 0.3);
}

/* ─── Tab Styling ─────────────────────────────────────────── */
.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: var(--bg-secondary);
    padding: 8px;
    border-radius: 12px;
}

.stTabs [data-baseweb="tab"] {
    background: transparent;
    border: none;
    border-radius: 10px;
    color: var(--text-muted);
    padding: 10px 20px;
    transition: all 0.3s ease;
}

.stTabs [data-baseweb="tab"]:hover {
    background: rgba(124, 58, 237, 0.08);
    color: #7c3aed;
}

.stTabs [aria-selected="true"] {
    background: white !important;
    color: #7c3aed !important;
    box-shadow: var(--shadow-sm);
    font-weight: 600;
}

/* ─── Spinner ─────────────────────────────────────────────── */
.stSpinner > div {
    border-color: #7c3aed transparent transparent transparent !important;
    border-width: 3px !important;
}

/* ─── Columns Gap ─────────────────────────────────────────── */
[data-testid="stHorizontalBlock"] > div {
    padding: 0 10px;
}

/* ─── Form Styling ────────────────────────────────────────── */
.stForm {
    background: white;
    border: 1px solid var(--border-color);
    border-radius: 16px;
    padding: 24px;
    box-shadow: var(--shadow-sm);
}

/* ─── Sidebar Logo ────────────────────────────────────────── */
.sidebar-logo {
    text-align: center;
    padding: 20px 0;
}

.sidebar-logo h2 {
    color: var(--primary) !important;
    margin: 0 !important;
}

.sidebar-logo p {
    color: #1e293b !important;
    margin: 4px 0 0 0 !important;
}

/* ─── Status Indicator ────────────────────────────────────── */
.status-healthy {
    color: #059669;
}

.status-warning {
    color: #d97706;
}

.status-critical {
    color: #dc2626;
}

/* ─── Tech Stack Card ─────────────────────────────────────── */
.tech-card {
    padding: 16px;
    border-radius: 12px;
    border: 1px solid var(--border-color);
    background: white;
    transition: all 0.3s ease;
}

.tech-card:hover {
    border-color: var(--primary);
    box-shadow: var(--shadow-md);
}

/* ─── Architecture Card ───────────────────────────────────── */
.arch-card {
    padding: 20px;
    border-radius: 12px;
    text-align: center;
    border: 1px solid var(--border-color);
    background: white;
    transition: all 0.3s ease;
}

.arch-card:hover {
    transform: translateY(-4px);
    box-shadow: var(--shadow-md);
}

/* ─── Glow Effect ─────────────────────────────────────────── */
.glow {
    animation: glow 2s ease-in-out infinite alternate;
}

@keyframes glow {
    from {
        box-shadow: 0 0 15px rgba(124, 58, 237, 0.2);
    }
    to {
        box-shadow: 0 0 30px rgba(124, 58, 237, 0.4);
    }
}

/* ─── Quote Styling ───────────────────────────────────────── */
.quote-card {
    background: var(--bg-secondary);
    border-left: 4px solid var(--primary);
    border-radius: 0 12px 12px 0;
    padding: 20px;
    margin: 12px 0;
}

.quote-card p {
    margin: 0;
    color: var(--text-secondary);
    font-style: italic;
}
</style>
""", unsafe_allow_html=True)


# ─── Helper Functions ────────────────────────────────────────────
def render_urgency_badge(urgency: str) -> str:
    """Render urgency badge with color."""
    colors = {
        "P1": ("urgency-p1", "🔴", "Critical"),
        "P2": ("urgency-p2", "🟠", "High"),
        "P3": ("urgency-p3", "🟡", "Medium"),
        "P4": ("urgency-p4", "🟢", "Low"),
    }
    css_class, icon, label = colors.get(urgency, ("urgency-p4", "⚪", "Unknown"))
    return f'<span class="urgency-badge {css_class}">{icon} {urgency} - {label}</span>'


def render_risk_badge(risk_type: str) -> str:
    """Render risk type badge."""
    colors = {
        "churn": ("risk-churn", "🔴"),
        "escalation": ("risk-escalation", "🟠"),
        "recurring": ("risk-recurring", "🟡"),
        "data_loss": ("risk-churn", "🔴"),
        "performance": ("risk-escalation", "🟠"),
    }
    css_class, icon = colors.get(risk_type, ("risk-recurring", "⚪"))
    return f'<span class="risk-badge {css_class}">{icon} {risk_type.upper()}</span>'


def render_stat_card(value: str, label: str, icon: str = "") -> str:
    """Render a stat card."""
    icon_html = f'<div style="font-size: 1.5rem; margin-bottom: 8px;">{icon}</div>' if icon else ""
    return f"""
    <div class="stat-card">
        {icon_html}
        <div class="stat-value">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """


def render_feature_card(icon: str, title: str, description: str) -> str:
    """Render a feature card."""
    return f"""
    <div class="feature-card">
        <div class="feature-icon">{icon}</div>
        <h3>{title}</h3>
        <p>{description}</p>
    </div>
    """


# ─── Navigation callback ───────────────────────────────────────────
def navigate_to(target_page: str):
    st.session_state.page = target_page

# ─── Sidebar ─────────────────────────────────────────────────────
NAV_PAGES = ["🏠 Dashboard", "📋 Ticket Triage", "🏢 Account Health", "📊 Evaluation", "⚙️ System Info"]

with st.sidebar:
    st.markdown("""
    <div class="sidebar-logo">
        <div class="logo-animate" style="font-size: 3rem; margin-bottom: 8px;">🤖</div>
        <h2 style="font-size: 1.2rem;">AI Support</h2>
        <p style="font-size: 0.9rem;">& TAM Intelligence</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    page = st.radio(
        "Navigation",
        NAV_PAGES,
        index=NAV_PAGES.index(st.session_state.get("page", "🏠 Dashboard")),
        label_visibility="collapsed",
        key="sidebar_nav",
        on_change=lambda: navigate_to(st.session_state.sidebar_nav),
    )
    
    st.markdown("---")
    
    # Quick Stats in Sidebar
    st.markdown("""
    <div style="padding: 16px; background: linear-gradient(135deg, rgba(124, 58, 237, 0.05) 0%, rgba(6, 182, 212, 0.05) 100%); border-radius: 14px; border: 1px solid var(--border-color); margin-bottom: 16px;">
        <div style="display: flex; justify-content: space-around; text-align: center;">
            <div>
                <div style="color: #7c3aed; font-size: 1.1rem; font-weight: 700;">500+</div>
                <div style="color: #1e293b; font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.05em;">Tickets</div>
            </div>
            <div style="width: 1px; background: var(--border-color);"></div>
            <div>
                <div style="color: #06b6d4; font-size: 1.1rem; font-weight: 700;">50</div>
                <div style="color: #1e293b; font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.05em;">Accounts</div>
            </div>
            <div style="width: 1px; background: var(--border-color);"></div>
            <div>
                <div style="color: #f472b6; font-size: 1.1rem; font-weight: 700;">100%</div>
                <div style="color: #1e293b; font-size: 0.7rem; text-transform: uppercase; letter-spacing: 0.05em;">Pass</div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    st.markdown("""
    <div style="text-align: center; padding: 14px; background: rgba(16, 185, 129, 0.05); border-radius: 12px; border: 1px solid rgba(16, 185, 129, 0.2);">
        <div style="display: flex; align-items: center; justify-content: center; gap: 8px;">
            <span class="pulse-dot"></span>
            <span style="color: #1e293b; font-size: 0.85rem; font-weight: 500;">System Online</span>
        </div>
        <p style="color: #1e293b; margin: 8px 0 0 0; font-size: 0.7rem;">v1.0.0 | Zycus Assessment</p>
    </div>
    """, unsafe_allow_html=True)


# ─── Dashboard Page ──────────────────────────────────────────────
def page_dashboard():
    """Home dashboard page."""
    
    # Hero Section
    st.markdown("""
    <div class="hero-section">
        <h1>🤖 AI Support & TAM Intelligence</h1>
        <p>Enterprise-grade AI platform for intelligent ticket triage and account health monitoring. Built with Python, FastAPI, Streamlit, and RAG-powered retrieval.</p>
    </div>
    """, unsafe_allow_html=True)
    
    # Stats Row
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(render_stat_card("500+", "Support Tickets", "📋"), unsafe_allow_html=True)
    with col2:
        st.markdown(render_stat_card("50", "Customer Accounts", "🏢"), unsafe_allow_html=True)
    with col3:
        st.markdown(render_stat_card("9", "KB Documents", "📚"), unsafe_allow_html=True)
    with col4:
        st.markdown(render_stat_card("100%", "Test Pass Rate", "✅"), unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Feature Cards
    st.markdown("## ✨ Core Features")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown(render_feature_card(
            "🔍",
            "Intelligent Ticket Triage",
            "Automatically classify, prioritize, and route support tickets with AI-powered analysis and evidence-based reasoning"
        ), unsafe_allow_html=True)
        
        st.markdown(render_feature_card(
            "📊",
            "Account Health Monitoring",
            "Detect churn risks, escalation signals, and generate actionable QBR briefs for TAMs"
        ), unsafe_allow_html=True)
    
    with col2:
        st.markdown(render_feature_card(
            "📚",
            "RAG-Powered Retrieval",
            "TF-IDF search across 9 knowledge base documents for accurate context grounding"
        ), unsafe_allow_html=True)
        
        st.markdown(render_feature_card(
            "🧪",
            "Evaluation Framework",
            "10 test cases with quality scoring to ensure reliable, auditable AI outputs"
        ), unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Quick Actions
    st.markdown("## 🚀 Quick Actions")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📋 Analyze a Ticket", use_container_width=True, key="dash_triage"):
            navigate_to("📋 Ticket Triage")
            st.rerun()
    
    with col2:
        if st.button("🏢 Check Account Health", use_container_width=True, key="dash_health"):
            navigate_to("🏢 Account Health")
            st.rerun()
    
    with col3:
        if st.button("📊 View Evaluations", use_container_width=True, key="dash_eval"):
            navigate_to("📊 Evaluation")
            st.rerun()
    
    st.markdown("---")
    
    # Architecture Overview
    st.markdown("## 🏗️ Architecture")
    
    st.markdown("""
    <div class="gradient-card">
        <div style="display: grid; grid-template-columns: repeat(4, 1fr); gap: 16px; text-align: center;">
            <div class="arch-card">
                <div style="font-size: 2.2rem; margin-bottom: 10px;">📥</div>
                <h4 style="color: #0f172a; margin: 0 0 4px 0; font-size: 0.95rem;">Input Layer</h4>
                <p style="color: #1e293b; margin: 0; font-size: 0.8rem;">Streamlit UI + FastAPI</p>
            </div>
            <div class="arch-card">
                <div style="font-size: 2.2rem; margin-bottom: 10px;">📚</div>
                <h4 style="color: #0f172a; margin: 0 0 4px 0; font-size: 0.95rem;">Retrieval</h4>
                <p style="color: #1e293b; margin: 0; font-size: 0.8rem;">TF-IDF Search</p>
            </div>
            <div class="arch-card">
                <div style="font-size: 2.2rem; margin-bottom: 10px;">⚙️</div>
                <h4 style="color: #0f172a; margin: 0 0 4px 0; font-size: 0.95rem;">Processing</h4>
                <p style="color: #1e293b; margin: 0; font-size: 0.8rem;">Rules + LLM</p>
            </div>
            <div class="arch-card">
                <div style="font-size: 2.2rem; margin-bottom: 10px;">📤</div>
                <h4 style="color: #0f172a; margin: 0 0 4px 0; font-size: 0.95rem;">Output</h4>
                <p style="color: #1e293b; margin: 0; font-size: 0.8rem;">Structured JSON</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Tech Stack
    st.markdown("## 🛠️ Technology Stack")
    
    st.markdown("""
    <div class="gradient-card">
        <div style="display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px;">
            <div class="tech-card" style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 1.5rem;">🐍</span>
                <div>
                    <div style="color: #0f172a; font-weight: 600; font-size: 0.95rem;">Python 3.11</div>
                    <div style="color: #1e293b; font-size: 0.8rem;">Core Language</div>
                </div>
            </div>
            <div class="tech-card" style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 1.5rem;">⚡</span>
                <div>
                    <div style="color: #0f172a; font-weight: 600; font-size: 0.95rem;">FastAPI</div>
                    <div style="color: #1e293b; font-size: 0.8rem;">API Framework</div>
                </div>
            </div>
            <div class="tech-card" style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 1.5rem;">🎨</span>
                <div>
                    <div style="color: #0f172a; font-weight: 600; font-size: 0.95rem;">Streamlit</div>
                    <div style="color: #1e293b; font-size: 0.8rem;">UI Framework</div>
                </div>
            </div>
            <div class="tech-card" style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 1.5rem;">🤖</span>
                <div>
                    <div style="color: #0f172a; font-weight: 600; font-size: 0.95rem;">OpenAI API</div>
                    <div style="color: #1e293b; font-size: 0.8rem;">LLM Integration</div>
                </div>
            </div>
            <div class="tech-card" style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 1.5rem;">📊</span>
                <div>
                    <div style="color: #0f172a; font-weight: 600; font-size: 0.95rem;">TF-IDF</div>
                    <div style="color: #1e293b; font-size: 0.8rem;">Retrieval Engine</div>
                </div>
            </div>
            <div class="tech-card" style="display: flex; align-items: center; gap: 12px;">
                <span style="font-size: 1.5rem;">✅</span>
                <div>
                    <div style="color: #0f172a; font-weight: 600; font-size: 0.95rem;">Pytest</div>
                    <div style="color: #1e293b; font-size: 0.8rem;">Testing Framework</div>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─── Ticket Triage Page ──────────────────────────────────────────
def page_triage():
    """Ticket Triage page."""
    
    # Header
    header_left, header_right = st.columns([5, 1])
    with header_left:
        st.markdown("""
    <div style="margin-bottom: 24px;">
        <h1 style="margin: 0;">📋 Ticket Triage</h1>
        <p style="color: #1e293b; margin: 8px 0 0 0; font-size: 1.05rem;">Analyze support tickets with AI-powered classification and RAG retrieval</p>
    </div>
    """, unsafe_allow_html=True)
    with header_right:
        if st.button("🏠 Home", key="triage_home_btn", use_container_width=True):
            navigate_to("🏠 Dashboard")
            st.rerun()
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.markdown("""
        <div class="gradient-card" style="margin-bottom: 16px;">
            <h3 style="margin: 0 0 8px 0; display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.3rem;">📝</span> Ticket Details
            </h3>
            <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Enter the support ticket information for analysis</p>
        </div>
        """, unsafe_allow_html=True)
        
        subject = st.text_input(
            "Subject",
            placeholder="e.g., Unable to connect DataBridge Pro to Connectors",
            value=st.session_state.get("_triage_subject_val", ""),
            key="_triage_subject_widget",
        )
        
        body = st.text_area(
            "Ticket Body",
            height=200,
            placeholder="Describe the issue in detail...\n\n💡 Tip: Include error messages, affected users, and impact details for better analysis.",
            value=st.session_state.get("_triage_body_val", ""),
            key="_triage_body_widget",
        )
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            analyze_btn = st.button("🔍 Analyze Ticket", type="primary", use_container_width=True)
        with col_btn2:
            example_btn = st.button("📝 Load Example", use_container_width=True)
        
        # Example tickets
        examples = [
            {
                "name": "🔧 DataBridge Pro Connector Issue",
                "subject": "Unable to connect DataBridge Pro to Connectors",
                "body": "We're experiencing an issue with DataBridge Pro. Our Connectors pipeline has been failing since yesterday. Error message: ERR_CONNECTION_TIMEOUT after 30s. This is impacting 47 users. We've tried restarting but the issue persists."
            },
            {
                "name": "🚨 Production Outage",
                "subject": "Production outage - all CloudSync services down",
                "body": "URGENT: Our entire CloudSync deployment is down. All 500 users are unable to access the platform. This is a complete production outage affecting our business operations. We need immediate assistance."
            },
            {
                "name": "🔐 SSO Authentication Error",
                "subject": "SSO configuration not working for new users",
                "body": "We set up SSO for CloudSync last month and it works for existing users, but new joiners can't authenticate. Error: DEPENDENCY_UNAVAILABLE: downstream service unreachable. Our IDP: Salesforce. 308 people blocked from accessing the platform."
            },
            {
                "name": "💰 Billing Inquiry",
                "subject": "Question about AnalyticsHub pricing",
                "body": "Hi, I'm trying to understand the difference between the Professional and Business plans for AnalyticsHub. We currently have 15 users and need to export data regularly. Can you help clarify the limits?"
            }
        ]
        
        example_choice = st.selectbox(
            "Or select an example ticket:",
            [e["name"] for e in examples],
            key="example_select"
        )
        
        if st.button("📋 Load Selected Example", use_container_width=True, key="load_example_btn"):
            selected = next(e for e in examples if e["name"] == example_choice)
            st.session_state._triage_subject_val = selected["subject"]
            st.session_state._triage_body_val = selected["body"]
            st.rerun()
    
    with col2:
        if analyze_btn and subject and body:
            with st.spinner("🤖 Analyzing ticket..."):
                try:
                    from app.triage.service import triage_ticket
                    result = triage_ticket({"subject": subject, "body": body})
                    
                    st.markdown("""
                    <div class="gradient-card animate-fade-in-right">
                        <h3 style="margin: 0 0 8px 0; display: flex; align-items: center; gap: 10px;">
                            <span style="font-size: 1.3rem;">📊</span> Analysis Results
                        </h3>
                        <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">AI-powered triage assessment complete</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Metrics Row
                    metric_cols = st.columns(4)
                    with metric_cols[0]:
                        st.metric("Product Area", result.product_area)
                    with metric_cols[1]:
                        st.metric("Category", result.issue_category)
                    with metric_cols[2]:
                        st.markdown(f"**Urgency**<br>{render_urgency_badge(result.urgency)}", unsafe_allow_html=True)
                    with metric_cols[3]:
                        st.metric("Team", result.recommended_responder_team)
                    
                    st.markdown("---")
                    
                    # Known Issue Alert
                    if result.known_issue:
                        st.markdown("""
                        <div class="warning-box animate-fade-in">
                            <h4 style="margin: 0 0 8px 0; display: flex; align-items: center; gap: 10px;">
                                <span style="font-size: 1.2rem;">⚠️</span> Known Issue Detected
                            </h4>
                            <p style="margin: 0; color: #92400e;">This appears to match a known issue pattern in the knowledge base.</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # AI Reasoning
                    st.markdown(f"""
                    <div class="gradient-card animate-fade-in">
                        <h3 style="margin: 0 0 14px 0; display: flex; align-items: center; gap: 10px;">
                            <span style="font-size: 1.2rem;">💡</span> AI Reasoning
                        </h3>
                        <p style="color: var(--text-secondary); line-height: 1.7; margin: 0;">{result.reasoning}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # KB References
                    if result.knowledge_base_matches:
                        st.markdown("### 📚 Knowledge Base References")
                        for match in result.knowledge_base_matches:
                            with st.expander(f"📄 {match.document}"):
                                st.markdown(f"**Relevance:** {match.relevance}")
                                st.markdown("**Evidence:**")
                                st.markdown(f"> {match.evidence}")
                    
                    # Draft Response
                    st.markdown("### ✉️ Draft First Response")
                    st.text_area(
                        "Response",
                        result.draft_first_response,
                        height=150,
                        disabled=True,
                        key="draft_response"
                    )
                    
                except Exception as e:
                    st.error(f"❌ Analysis failed: {e}")
        
        elif analyze_btn:
            st.warning("⚠️ Please provide both subject and body.")
        
        else:
            # Empty state
            st.markdown("""
            <div class="gradient-card" style="text-align: center; padding: 70px 28px;">
                <div style="font-size: 4.5rem; margin-bottom: 16px;">📋</div>
                <h3 style="color: #1e293b; margin: 0 0 8px 0;">Enter a ticket to analyze</h3>
                <p style="color: #334155; margin: 0; font-size: 1rem;">Or load an example to get started with AI-powered triage</p>
            </div>
            """, unsafe_allow_html=True)


# ─── Account Health Page ─────────────────────────────────────────
def page_account_health():
    """Account Health page."""
    
    # Header
    header_left, header_right = st.columns([5, 1])
    with header_left:
        st.markdown("""
    <div style="margin-bottom: 24px;">
        <h1 style="margin: 0;">🏢 Account Health</h1>
        <p style="color: #1e293b; margin: 8px 0 0 0; font-size: 1.05rem;">Generate comprehensive account health briefs for QBR preparation</p>
    </div>
    """, unsafe_allow_html=True)
    with header_right:
        if st.button("🏠 Home", key="health_home_btn", use_container_width=True):
            navigate_to("🏠 Dashboard")
            st.rerun()
    
    from app.data.loaders import load_accounts
    accounts = load_accounts()
    
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.markdown("""
        <div class="gradient-card" style="margin-bottom: 16px;">
            <h3 style="margin: 0 0 8px 0; display: flex; align-items: center; gap: 10px;">
                <span style="font-size: 1.3rem;">🔍</span> Select Account
            </h3>
            <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Choose a customer account to analyze</p>
        </div>
        """, unsafe_allow_html=True)
        
        account_options = {f"{a['company']} ({a['account_id']})": a['account_id'] for a in accounts}
        selected = st.selectbox("Select Account", list(account_options.keys()), key="account_select")
        account_id = account_options[selected]
        
        generate_btn = st.button("📊 Generate Account Brief", type="primary", use_container_width=True)
        
        # Account Summary Card
        selected_account = next(a for a in accounts if a['account_id'] == account_id)
        health = selected_account.get('health_status', 'Unknown')
        
        st.markdown(f"""
        <div class="gradient-card">
            <div style="display: flex; justify-content: space-between; align-items: start; margin-bottom: 14px;">
                <div>
                    <h4 style="margin: 0 0 4px 0; font-size: 1.05rem;">{selected_account['company']}</h4>
                    <p style="color: #1e293b; margin: 0; font-size: 0.85rem;">{selected_account['account_id']}</p>
                </div>
                <span class="badge badge-{'success' if health == 'Healthy' else 'warning' if health == 'At Risk' else 'danger'}">{health}</span>
            </div>
            <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; font-size: 0.9rem;">
                <div>
                    <span style="color: #1e293b; font-weight: 600;">TAM:</span>
                    <span style="color: #1e293b;">{selected_account.get('tam', 'N/A')}</span>
                </div>
                <div>
                    <span style="color: #1e293b; font-weight: 600;">Plan:</span>
                    <span style="color: #1e293b;">{selected_account.get('plan_tier', 'N/A')}</span>
                </div>
                <div>
                    <span style="color: #1e293b; font-weight: 600;">ARR:</span>
                    <span style="color: #1e293b;">${selected_account.get('arr_usd', 0):,}</span>
                </div>
                <div>
                    <span style="color: #1e293b; font-weight: 600;">NPS:</span>
                    <span style="color: #1e293b;">{selected_account.get('nps_score', 'N/A')}</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)
    
    with col2:
        if generate_btn:
            with st.spinner("🤖 Generating account health analysis..."):
                try:
                    from app.tam.service import get_account_health
                    result = get_account_health(account_id)
                    
                    st.markdown("""
                    <div class="gradient-card animate-fade-in-right">
                        <h3 style="margin: 0 0 8px 0; display: flex; align-items: center; gap: 10px;">
                            <span style="font-size: 1.3rem;">📊</span> Account Health Brief
                        </h3>
                        <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Comprehensive analysis for QBR preparation</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Metrics Row
                    metrics = result.metrics
                    metric_cols = st.columns(4)
                    with metric_cols[0]:
                        st.metric("Tickets (90d)", metrics.get("total_tickets_90d", 0))
                    with metric_cols[1]:
                        st.metric("Open Tickets", metrics.get("open_tickets", 0))
                    with metric_cols[2]:
                        st.metric("P1 Tickets", metrics.get("p1_tickets_90d", 0))
                    with metric_cols[3]:
                        health_status = metrics.get("health_status", "Unknown")
                        health_emoji = {"Healthy": "🟢", "At Risk": "🟠", "Churning": "🔴"}.get(health_status, "⚪")
                        st.metric("Health", f"{health_emoji} {health_status}")
                    
                    st.markdown("---")
                    
                    # Executive Summary
                    st.markdown(f"""
                    <div class="gradient-card animate-fade-in">
                        <h3 style="margin: 0 0 14px 0; display: flex; align-items: center; gap: 10px;">
                            <span style="font-size: 1.2rem;">📋</span> Executive Summary
                        </h3>
                        <p style="color: var(--text-secondary); line-height: 1.7; margin: 0;">{result.executive_summary}</p>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Risks
                    st.markdown("### ⚠️ Open Risks & Flagged Issues")
                    if result.open_risks:
                        for risk in result.open_risks:
                            st.markdown(f"""
                            <div class="gradient-card animate-fade-in">
                                <div style="display: flex; align-items: center; gap: 12px; margin-bottom: 12px;">
                                    {render_risk_badge(risk.risk_type)}
                                    <span style="color: #1e293b; font-size: 0.85rem; font-family: 'JetBrains Mono', monospace;">{risk.ticket_id}</span>
                                </div>
                                <p style="color: #0f172a; margin: 0 0 8px 0; font-weight: 600;">Reason:</p>
                                <p style="color: #1e293b; margin: 0 0 14px 0; line-height: 1.6;">{risk.reason}</p>
                                <div class="evidence-quote">
                                    <p style="margin: 0; color: #1e293b; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.05em; font-weight: 600;">Evidence Quote</p>
                                    <p style="margin: 6px 0 0 0; color: #1e293b;">{risk.evidence_quote}</p>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.markdown("""
                        <div class="success-box">
                            <h4 style="margin: 0 0 8px 0; display: flex; align-items: center; gap: 10px;">
                                <span style="font-size: 1.2rem;">✅</span> No High-Confidence Risks
                            </h4>
                            <p style="margin: 0;">This account appears healthy with no significant risk signals detected.</p>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    # Talking Points
                    st.markdown("### 💬 Recommended Talking Points")
                    st.markdown("""
                    <div class="gradient-card animate-fade-in">
                        <ol style="color: #1e293b; margin: 0; padding-left: 22px; line-height: 1.8;">
                    """, unsafe_allow_html=True)
                    
                    for point in result.recommended_talking_points:
                        st.markdown(f"<li style='margin-bottom: 10px;'>{point}</li>", unsafe_allow_html=True)
                    
                    st.markdown("</ol></div>", unsafe_allow_html=True)
                    
                except ValueError as e:
                    st.error(f"❌ {e}")
                except Exception as e:
                    st.error(f"Analysis failed: {e}")
        
        else:
            # Empty state
            st.markdown("""
            <div class="gradient-card" style="text-align: center; padding: 70px 28px;">
                <div style="font-size: 4.5rem; margin-bottom: 16px;">🏢</div>
                <h3 style="color: #1e293b; margin: 0 0 8px 0;">Select an account to analyze</h3>
                <p style="color: #334155; margin: 0; font-size: 1rem;">Generate health briefs, detect risks, and get talking points for QBR</p>
            </div>
            """, unsafe_allow_html=True)


# ─── Evaluation Page ─────────────────────────────────────────────
def page_evaluation():
    """Evaluation Dashboard page."""
    
    # Header
    header_left, header_right = st.columns([5, 1])
    with header_left:
        st.markdown("""
    <div style="margin-bottom: 24px;">
        <h1 style="margin: 0;">📊 Evaluation Dashboard</h1>
        <p style="color: #1e293b; margin: 8px 0 0 0; font-size: 1.05rem;">Monitor AI quality metrics and test coverage</p>
    </div>
    """, unsafe_allow_html=True)
    with header_right:
        if st.button("🏠 Home", key="eval_home_btn", use_container_width=True):
            navigate_to("🏠 Dashboard")
            st.rerun()
    
    # Try to load existing report
    eval_report_path = project_root / "evals" / "eval_report.json"
    
    if eval_report_path.exists():
        with open(eval_report_path) as f:
            report = json.load(f)
        
        summary = report["summary"]
        
        # Summary Stats
        metric_cols = st.columns(5)
        with metric_cols[0]:
            st.markdown(render_stat_card(str(summary["total_tests"]), "Total Tests", "🧪"), unsafe_allow_html=True)
        with metric_cols[1]:
            st.markdown(render_stat_card(f"{summary['pass_rate']:.0%}", "Pass Rate", "✅"), unsafe_allow_html=True)
        with metric_cols[2]:
            st.markdown(render_stat_card(f"{summary['average_quality_score']:.2f}", "Avg Quality", "⭐"), unsafe_allow_html=True)
        with metric_cols[3]:
            st.markdown(render_stat_card(f"{summary['task_1_score']:.2f}", "Task 1 Score", "📋"), unsafe_allow_html=True)
        with metric_cols[4]:
            st.markdown(render_stat_card(f"{summary['task_2_score']:.2f}", "Task 2 Score", "🏢"), unsafe_allow_html=True)
        
        st.markdown("---")
        
        # Progress Bars
        st.markdown("### 📈 Quality Metrics")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.markdown("**Task 1 (Triage) Quality**")
            st.progress(summary['task_1_score'])
            st.caption(f"Score: {summary['task_1_score']:.2f} | Target: ≥0.80")
        
        with col2:
            st.markdown("**Task 2 (Account Health) Quality**")
            st.progress(summary['task_2_score'])
            st.caption(f"Score: {summary['task_2_score']:.2f} | Target: ≥0.80")
        
        st.markdown("---")
        
        # Results Table
        st.markdown("### 📋 Test Results")
        
        results_data = []
        for r in report["results"]:
            status_icon = "✅" if r["passed"] else "❌"
            results_data.append({
                "Test ID": r["test_id"],
                "Task": r["task"].replace("_", " ").title(),
                "Status": f"{status_icon} {'PASS' if r['passed'] else 'FAIL'}",
                "Quality Score": f"{r['quality_score']:.2f}",
                "Failure Reason": r.get("failure_reason", "—")[:50],
            })
        
        st.dataframe(results_data, use_container_width=True, height=400)
        
        # Action Buttons
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 Refresh Results", use_container_width=True):
                st.rerun()
        with col2:
            if st.button("▶️ Re-run Evaluation", use_container_width=True, type="secondary"):
                with st.spinner("Running evaluation..."):
                    try:
                        from app.evaluation.evaluator import run_evaluation, save_evaluation_report
                        report = run_evaluation()
                        save_evaluation_report(report)
                        st.success("✅ Evaluation completed!")
                        st.rerun()
                    except Exception as e:
                        st.error(f"Evaluation failed: {e}")
    
    else:
        st.markdown("""
        <div class="gradient-card" style="text-align: center; padding: 70px 28px;">
            <div style="font-size: 4.5rem; margin-bottom: 16px;">📊</div>
            <h3 style="color: var(--text-secondary); margin: 0 0 8px 0;">No evaluation report found</h3>
            <p style="color: #334155; margin: 0 0 20px 0; font-size: 1rem;">Run the evaluation harness to generate quality metrics</p>
        </div>
        """, unsafe_allow_html=True)
        
        if st.button("▶️ Run Evaluation", type="primary", use_container_width=True):
            with st.spinner("Running evaluation..."):
                try:
                    from app.evaluation.evaluator import run_evaluation, save_evaluation_report
                    report = run_evaluation()
                    save_evaluation_report(report)
                    st.success("✅ Evaluation completed!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Evaluation failed: {e}")


# ─── System Info Page ────────────────────────────────────────────
def page_system_info():
    """System Information page."""
    
    # Header
    header_left, header_right = st.columns([5, 1])
    with header_left:
        st.markdown("""
    <div style="margin-bottom: 24px;">
        <h1 style="margin: 0;">⚙️ System Information</h1>
        <p style="color: #1e293b; margin: 8px 0 0 0; font-size: 1.05rem;">Architecture, configuration, and methodology</p>
    </div>
    """, unsafe_allow_html=True)
    with header_right:
        if st.button("🏠 Home", key="sysinfo_home_btn", use_container_width=True):
            navigate_to("🏠 Dashboard")
            st.rerun()
    
    # Architecture Card
    st.markdown("""
    <div class="gradient-card">
        <h3 style="margin: 0 0 18px 0; display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 1.2rem;">🏗️</span> Architecture
        </h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Backend</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Python with FastAPI - High-performance async API</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">UI</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Streamlit - Interactive data application</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Retrieval</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">TF-IDF lexical search - Deterministic, no external API</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">LLM</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">OpenAI-compatible API - Configurable endpoint</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Data Flow Card
    st.markdown("""
    <div class="gradient-card">
        <h3 style="margin: 0 0 18px 0; display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 1.2rem;">🔄</span> Data Flow
        </h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 24px;">
            <div>
                <h4 style="color: #7c3aed; margin: 0 0 14px 0; display: flex; align-items: center; gap: 8px;">
                    <span>📋</span> Ticket Triage Pipeline
                </h4>
                <ol style="color: #1e293b; margin: 0; padding-left: 22px; line-height: 2;">
                    <li>Ticket Input (Subject + Body)</li>
                    <li>KB Retrieval (TF-IDF Search)</li>
                    <li>Rule-based Classification</li>
                    <li>LLM Reasoning Generation</li>
                    <li>Structured JSON Output</li>
                </ol>
            </div>
            <div>
                <h4 style="color: #06b6d4; margin: 0 0 14px 0; display: flex; align-items: center; gap: 8px;">
                    <span>🏢</span> Account Health Pipeline
                </h4>
                <ol style="color: #1e293b; margin: 0; padding-left: 22px; line-height: 2;">
                    <li>Account Lookup</li>
                    <li>90-day Ticket Filter</li>
                    <li>Risk Detection</li>
                    <li>Metric Calculation</li>
                    <li>LLM Summary Generation</li>
                </ol>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # RAG Approach Card
    st.markdown("""
    <div class="gradient-card">
        <h3 style="margin: 0 0 18px 0; display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 1.2rem;">📚</span> RAG Approach
        </h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Method</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">TF-IDF lexical search - Deterministic, no external API</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Chunking</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Split on horizontal rules, preserve headings</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Retrieval</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Top-k cosine similarity (default: 5)</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Grounding</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">LLM uses only retrieved content - Anti-hallucination</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # LLM Configuration Card
    from app.config import LLM_MODEL, LLM_TEMPERATURE, TRIAGE_PROMPT_VERSION, TAM_PROMPT_VERSION
    
    st.markdown(f"""
    <div class="gradient-card">
        <h3 style="margin: 0 0 18px 0; display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 1.2rem;">🤖</span> LLM Configuration
        </h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Model</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">{LLM_MODEL}</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Temperature</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">{LLM_TEMPERATURE} (Deterministic)</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Triage Prompt</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">{TRIAGE_PROMPT_VERSION}</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">TAM Prompt</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">{TAM_PROMPT_VERSION}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Security Card
    st.markdown("""
    <div class="gradient-card">
        <h3 style="margin: 0 0 18px 0; display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 1.2rem;">🔒</span> Security
        </h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px;">
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">API Keys</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Environment variables via .env files</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Version Control</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">.env excluded from repository</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Data</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Synthetic mock data only - No real customer data</p>
            </div>
            <div class="tech-card">
                <p style="color: #0f172a; margin: 0 0 4px 0; font-weight: 600;">Logging</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.9rem;">Sanitized - No PII in logs</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Design Decisions Card
    st.markdown("""
    <div class="gradient-card">
        <h3 style="margin: 0 0 18px 0; display: flex; align-items: center; gap: 10px;">
            <span style="font-size: 1.2rem;">🎯</span> Key Design Decisions
        </h3>
        <div style="display: grid; grid-template-columns: repeat(2, 1fr); gap: 14px;">
            <div class="tech-card" style="border-left: 3px solid var(--primary);">
                <p style="color: #7c3aed; margin: 0 0 4px 0; font-weight: 600; font-size: 0.9rem;">TF-IDF over Embeddings</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.85rem;">Deterministic, no external API, fast for keywords</p>
            </div>
            <div class="tech-card" style="border-left: 3px solid var(--secondary);">
                <p style="color: #06b6d4; margin: 0 0 4px 0; font-weight: 600; font-size: 0.9rem;">Rule-based + LLM</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.85rem;">Rules for critical decisions, LLM for reasoning</p>
            </div>
            <div class="tech-card" style="border-left: 3px solid var(--accent);">
                <p style="color: #f472b6; margin: 0 0 4px 0; font-weight: 600; font-size: 0.9rem;">Fallback Mode</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.85rem;">Works without LLM API key - Graceful degradation</p>
            </div>
            <div class="tech-card" style="border-left: 3px solid var(--success);">
                <p style="color: #10b981; margin: 0 0 4px 0; font-weight: 600; font-size: 0.9rem;">Evidence-Based</p>
                <p style="color: #1e293b; margin: 0; font-size: 0.85rem;">All claims backed by source data - No hallucination</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


# ─── Main Router ─────────────────────────────────────────────────
# Initialize session state
if "page" not in st.session_state:
    st.session_state.page = "🏠 Dashboard"

# Route to the selected page
current_page = st.session_state.page

if current_page == "🏠 Dashboard":
    page_dashboard()
elif current_page == "📋 Ticket Triage":
    page_triage()
elif current_page == "🏢 Account Health":
    page_account_health()
elif current_page == "📊 Evaluation":
    page_evaluation()
elif current_page == "⚙️ System Info":
    page_system_info()

# Footer
st.markdown("""
<div class="footer">
    <p style="font-weight: 600; color: #0f172a;">🤖 AI Support & TAM Intelligence Platform</p>
    <p style="color: #1e293b;">Built for Zycus AI Engineer Assessment | Powered by FastAPI + Streamlit + TF-IDF + LLM</p>
    <p style="margin-top: 8px; font-size: 0.75rem; color: #1e293b;">v1.0.0 | 500 Tickets • 50 Accounts • 9 KB Documents • 54 Unit Tests • 10 Evaluation Cases</p>
</div>
""", unsafe_allow_html=True)
