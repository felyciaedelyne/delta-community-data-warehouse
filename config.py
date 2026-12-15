import streamlit as st

PALETTE = {
    "navy": "#003893",
    "teal": "#0096A4",
    "sage": "#789D16",
    "gold": "#D4C373",
    "coral": "#C0504D",
    "bg": "#EEF2F6",
    "card": "#FFFFFF",
    "muted": "#64748B",
    "text": "#0F172A",
    "border": "#E2E8F0",
}

CHART_SEQ = [
    PALETTE["teal"],
    PALETTE["navy"],
    PALETTE["sage"],
    PALETTE["gold"],
    PALETTE["coral"],
    "#4A7C9B",
]

NAV_MAP = {
    "📊 Overview": "Overview",
    "👥 Membership": "Membership",
    "💰 Deposit": "Deposit",
    "🏦 Business Lending": "Business Lending",
    "🔗 Cross-Subject": "Cross-Subject",
}

OLAP_MAP = {
    "Overview": "OLAP: ROLL-UP & SLICING",
    "Membership": "OLAP: DICING (AGE & CABANG)",
    "Deposit": "OLAP: SLICE & PIVOT",
    "Business Lending": "OLAP: SLICE & SLA CABANG",
    "Cross-Subject": "OLAP: CROSS-STAR DIMENSIONS",
}


def inject_styles():
    st.markdown(f"""
    <style>
        #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{
            visibility: hidden;
        }}
        header[data-testid="stHeader"] {{
            background: transparent !important;
            pointer-events: none;
        }}
        [data-testid="collapsedControl"], [data-testid="stExpandSidebarButton"] {{
            visibility: visible !important;
            pointer-events: auto !important;
            background-color: #F4F4F2 !important;
            border-radius: 10px !important;
            box-shadow: 0 2px 6px rgba(15, 23, 42, 0.12) !important;
            margin: 6px 0 0 6px !important;
        }}

        .stApp {{
            background-color: {PALETTE["bg"]};
            color: {PALETTE["text"]};
            font-family: 'Segoe UI', sans-serif;
        }}
        .block-container {{
            padding: 0.6rem 1.1rem 0.6rem 1.1rem !important;
            max-width: 100% !important;
        }}

        /* Header Top Bar */
        .top-bar {{
            background-color: {PALETTE["teal"]};
            color: white;
            padding: 9px 16px;
            border-radius: 10px;
            margin-bottom: 8px;
            display: flex;
            align-items: center;
            justify-content: space-between;
            box-shadow: 0 2px 8px rgba(30, 77, 183, 0.22);
        }}
        .top-title {{ font-size: 16px; font-weight: 800; margin: 0; line-height: 1.2; }}
        .top-sub {{ font-size: 10.5px; opacity: 0.9; margin-top: 1px; }}
        .olap-pill {{
            background: rgba(255,255,255,0.16);
            border: 1px solid rgba(255,255,255,0.35);
            color: #FFFFFF;
            padding: 4px 10px;
            border-radius: 999px;
            font-size: 10px;
            font-weight: 700;
            white-space: nowrap;
        }}

        /* Filter Bar */
        .stSelectbox label {{
            font-size: 10.5px !important;
            font-weight: 700 !important;
            color: {PALETTE["navy"]} !important;
        }}
        .stSelectbox [data-baseweb="select"] > div {{
            min-height: 32px !important;
            font-size: 11.5px !important;
            background-color: white !important;
            border-radius: 7px !important;
        }}

        /* KPI Card */
        .kpi-card {{
            background: {PALETTE["card"]};
            border-radius: 9px;
            padding: 10px 12px;
            border: 1px solid {PALETTE["border"]};
            border-top: 3px solid {PALETTE["teal"]};
            box-shadow: 0 1px 4px rgba(15,23,42,0.05);
            text-align: center;
            margin-bottom: 6px;
        }}
        .kpi-lbl {{
            font-size: 11.5px;
            font-weight: 700;
            color: {PALETTE["muted"]};
            text-transform: uppercase;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}
        .kpi-val {{
            font-size: 22px;
            font-weight: 800;
            color: {PALETTE["text"]};
            line-height: 1.2;
            margin-top: 3px;
        }}
        .kpi-sub {{
            font-size: 10.5px;
            font-weight: 600;
            margin-top: 2px;
            white-space: nowrap;
            overflow: hidden;
            text-overflow: ellipsis;
        }}

        /* Sidebar */
        [data-testid="stSidebar"] {{
            background-color: #F5F6F8 !important;
            border-right: 1px solid {PALETTE["border"]};
            width: 225px !important;
            min-width: 225px !important;
        }}
        [data-testid="stSidebar"] button[kind="secondary"] {{
            background-color: #FFFFFF !important;
            color: #1E293B !important;
            border: 1px solid #D1D5DB !important;
            border-radius: 10px !important;
            padding: 0.55rem 0.75rem !important;
            font-weight: 700 !important;
            box-shadow: 0 1px 2px rgba(0, 0, 0, 0.03) !important;
        }}
        [data-testid="stSidebar"] button[kind="secondary"]:hover {{
            border-color: {PALETTE["teal"]} !important;
            color: {PALETTE["teal"]} !important;
            background-color: #F8FAFC !important;
        }}
        [data-testid="stSidebar"] button[kind="primary"] {{
            background-color: {PALETTE["teal"]} !important;
            color: #FFFFFF !important;
            border: 1px solid {PALETTE["teal"]} !important;
            border-radius: 10px !important;
            padding: 0.55rem 0.75rem !important;
            font-weight: 700 !important;
        }}

        /* Tombol Reset Filter */
        .main .stButton > button {{
            height: 32px !important;
            min-height: 32px !important;
            margin-top: 23px !important;
            border-radius: 7px !important;
            font-size: 11.5px !important;
            font-weight: 700 !important;
            background-color: #FFFFFF !important;
            color: {PALETTE["navy"]} !important;
            border: 1px solid #CBD5E1 !important;
        }}
        .main .stButton > button:hover {{
            background-color: {PALETTE["teal"]} !important;
            color: #FFFFFF !important;
            border-color: {PALETTE["teal"]} !important;
        }}
    </style>
    """, unsafe_allow_html=True)