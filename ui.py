
import streamlit as st


def apply_theme():
    st.markdown("""
    <style>

    /* Main background */
    .stApp {
        background-color: #0b1120;
        color: #f1f5f9;
    }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #111c2e;
        border-right: 1px solid #263449;
    }

    /* Main content */
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2rem;
        max-width: 1400px;
    }

    /* Headings */
    h1, h2, h3 {
        color: #f1f5f9 !important;
    }

    /* Input fields */
    [data-baseweb="select"] > div,
    [data-baseweb="input"] > div {
        background-color: #172337;
        border-radius: 10px;
    }

    /* Expandable sections */
    [data-testid="stExpander"] {
        background-color: #172337;
        border-radius: 12px;
        border: 1px solid #334155;
    }

    /* Standard buttons */
    .stButton > button {
        border-radius: 10px;
        font-weight: 600;
        min-height: 45px;
    }

    /* Primary SOS button */
    .stButton > button[kind="primary"] {
        background: linear-gradient(
            145deg, #ef4444, #b91c1c
        );
        color: white;
        border: 3px solid #f87171;
        border-radius: 50%;
        width: 155px;
        height: 155px;
        font-size: 24px;
        font-weight: bold;
        box-shadow:
            0 0 0 10px rgba(239,68,68,0.10),
            0 0 35px rgba(239,68,68,0.35);
        transition: 0.2s ease;
    }

    .stButton > button[kind="primary"]:hover {
        background: #dc2626;
        color: white;
        transform: scale(1.04);
    }

    .stButton > button[kind="primary"] p {
        font-size: 22px;
        font-weight: bold;
    }

    /* Metrics */
    [data-testid="stMetric"] {
        background-color: #172337;
        border: 1px solid #263449;
        padding: 20px;
        border-radius: 14px;
    }

    /* Alerts */
    [data-testid="stAlert"] {
        border-radius: 12px;
    }

    /* Dashboard header */
    .safeher-header {
        background: linear-gradient(
            120deg, #172337, #134e4a
        );
        padding: 28px;
        border-radius: 18px;
        border: 1px solid #2dd4bf;
        margin-bottom: 24px;
    }

    .safeher-header h1 {
        font-size: 42px;
        margin: 0;
    }

    .safeher-header p {
        color: #cbd5e1;
        font-size: 17px;
        margin-top: 8px;
    }

    /* Mobile responsiveness */
    @media (max-width: 600px) {
        .block-container {
            padding: 1rem;
        }

        .safeher-header {
            padding: 18px;
        }

        .safeher-header h1 {
            font-size: 30px;
        }
    }

    /* Center the SOS button */
.st-key-send_sos .stButton {
    display: flex;
    justify-content: center;
    margin-top: 20px;
    margin-bottom: 25px;
}

/* Center the SOS button */
.stButton:has(button[kind="primary"]) {
    display: flex !important;
    justify-content: center !important;
    width: 100% !important;
    padding: 15px 0;
}

/* Compact dashboard */
.safeher-header {
    padding: 18px 25px !important;
    margin-bottom: 10px !important;
}

[data-testid="stMetric"] {
    padding: 12px !important;
}

hr {
    margin: 15px 0 !important;
}

button[kind="primary"] {
    display: block !important;
    margin: 0 auto !important;
}

    </style>
    """, unsafe_allow_html=True)


def render_header():
    st.markdown("""
    <div class="safeher-header">
        <h1>🛡️ SafeHer AI</h1>
        <p>Women Safety & Emergency Assistance System</p>
        <p style="color:#5eead4; font-size:13px;">
            SOS Alerts • GPS Location • Safety Mapping
        </p>
    </div>
    """, unsafe_allow_html=True)


def render_overview():

    c1, c2, c3, c4 = st.columns(4)

    c1.metric("Contact Capacity", "5")
    c2.metric("Location Service", "GPS")
    c3.metric("Alert Channel", "WhatsApp")
    c4.metric("Emergency Helpline", "112")

    st.divider()
