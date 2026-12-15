import os
import base64
import hashlib
from datetime import timedelta
import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ==============================================================================
# 1. KONFIGURASI HALAMAN & CSS SEDERHANA (MUAT 1 LAYAR, TANPA TABRAKAN)
# ==============================================================================
st.set_page_config(
    page_title="Delta Community CU | Executive BI Dashboard",
    page_icon="💳",
    layout="wide",
    initial_sidebar_state="expanded"
)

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
    "border": "#E2E8F0"
}
CHART_SEQ = [PALETTE["teal"], PALETTE["navy"], PALETTE["sage"], PALETTE["gold"], PALETTE["coral"], "#4A7C9B"]

st.markdown(f"""
<style>
    /* Sembunyikan menu/footer saja, biarkan tombol >> sidebar tetap muncul */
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

    /* Header Teal Blue Solid */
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

    /* Filter Bar Ramping */
    .stSelectbox label {{ font-size: 10.5px !important; font-weight: 700 !important; color: {PALETTE["navy"]} !important; }}
    .stSelectbox [data-baseweb="select"] > div {{
        min-height: 32px !important; font-size: 11.5px !important;
        background-color: white !important; border-radius: 7px !important;
    }}

    /* KPI Card Ramping & Rapi */
/* KPI Card Rata Tengah & Lebih Besar */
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

    /* Background & Padding 1 Layar */
    .stApp {{ background-color: {PALETTE["bg"]}; color: {PALETTE["text"]}; font-family: 'Segoe UI', sans-serif; }}
    .block-container {{ padding: 0.6rem 1.1rem 0.6rem 1.1rem !important; max-width: 100% !important; }}

    /* Sidebar Bersih Terang */
    [data-testid="stSidebar"] {{
        background-color: #F5F6F8 !important;
        border-right: 1px solid {PALETTE["border"]};
        width: 225px !important;
        min-width: 225px !important;
    }}

    /* Tombol Navigasi Biasa (Putih + Border Tipis + Teks Tengah) */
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

    /* Tombol Halaman Aktif (Teal sesuai Header) */
    [data-testid="stSidebar"] button[kind="primary"] {{
        background-color: {PALETTE["teal"]} !important;
        color: #FFFFFF !important;
        border: 1px solid {PALETTE["teal"]} !important;
        border-radius: 10px !important;
        padding: 0.55rem 0.75rem !important;
        font-weight: 700 !important;
    }}
</style>
""", unsafe_allow_html=True)


def get_logo_html(size=34):
    for fname in ["image_211de1.png", "logo.png", "logo_square.png"]:
        if os.path.exists(fname):
            with open(fname, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()
            return f'<img src="data:image/png;base64,{b64}" style="width:{size}px;height:{size}px;border-radius:7px;object-fit:contain;background:white;padding:2px;">'
    return f"""
    <svg width="{size}" height="{size}" viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"
         style="background:white;border-radius:7px;padding:2px;">
      <path d="M32 58 L32 34 M32 42 L20 30 M32 38 L44 26" stroke="#1B2A4A" stroke-width="3.5" stroke-linecap="round" fill="none"/>
      <circle cx="20" cy="24" r="7" fill="#1E4DB7"/>
      <circle cx="32" cy="14" r="8" fill="#6E8B5A"/>
      <circle cx="44" cy="22" r="7" fill="#D4C373"/>
    </svg>
    """


def kpi_card(label, value, sub="", icon="📌", accent=PALETTE["teal"], sub_color=PALETTE["sage"]):
    st.markdown(f"""
    <div class="kpi-card" style="border-top-color:{accent};">
        <div class="kpi-lbl">{icon} {label}</div>
        <div class="kpi-val">{value}</div>
        <div class="kpi-sub" style="color:{sub_color};">{sub}</div>
    </div>
    """, unsafe_allow_html=True)


def style_chart(fig, title, height=220, show_legend=True):
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=14, color=PALETTE["text"]),
            x=0.5,
            xanchor="center",
            y=0.95
        ),
        height=height,
        margin=dict(l=12, r=12, t=38, b=38 if show_legend else 22),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(size=10, color=PALETTE["text"]),
        showlegend=show_legend,
        legend=dict(orientation="h", yanchor="top", y=-0.22, xanchor="center", x=0.5, font=dict(size=9.5), title_text="")
    )
    fig.update_xaxes(showgrid=False, linecolor=PALETTE["border"])
    fig.update_yaxes(gridcolor="#F1F5F9", zerolinecolor=PALETTE["border"])
    return fig


def tokenize_pii(val):
    return None if pd.isna(val) else "TKN-" + hashlib.sha256(str(val).encode()).hexdigest()[:16].upper()


# ==============================================================================
# 2. PEMUATAN / PEMBANGKITAN 3 STAR SCHEMA
# ==============================================================================
@st.cache_data(show_spinner="Memuat data Delta Community CU...")
def load_dw():
    rng = np.random.default_rng(42)
    try:
        month_ends = pd.date_range("2023-01-31", "2025-12-31", freq="ME")
    except ValueError:
        month_ends = pd.date_range("2023-01-31", "2025-12-31", freq="M")

    raw_dir = "data/raw"
    files = [
        "branch_master.csv", "product_catalog.csv", "core_members.csv",
        "core_accounts.csv", "deposit_balances_monthly.csv",
        "loan_applications.csv", "loan_balances_monthly.csv"
    ]
    if all(os.path.exists(os.path.join(raw_dir, f)) for f in files):
        df_branch = pd.read_csv(f"{raw_dir}/branch_master.csv")
        df_product = pd.read_csv(f"{raw_dir}/product_catalog.csv")
        df_members = pd.read_csv(f"{raw_dir}/core_members.csv")
        df_dep_bal = pd.read_csv(f"{raw_dir}/deposit_balances_monthly.csv")
        df_loan_apps = pd.read_csv(f"{raw_dir}/loan_applications.csv")
        df_loan_bal = pd.read_csv(f"{raw_dir}/loan_balances_monthly.csv")
    else:
        branches_data = [
            ("BR01", "Atlanta Midtown", "Central Metro", "Atlanta", "GA"),
            ("BR02", "Buckhead", "Central Metro", "Atlanta", "GA"),
            ("BR03", "Downtown Peachtree", "Central Metro", "Atlanta", "GA"),
            ("BR04", "Alpharetta", "North Metro", "Alpharetta", "GA"),
            ("BR05", "Marietta", "North Metro", "Marietta", "GA"),
            ("BR06", "Roswell", "North Metro", "Roswell", "GA"),
            ("BR07", "Peachtree City", "South Metro", "Peachtree City", "GA"),
            ("BR08", "Newnan", "South Metro", "Newnan", "GA"),
            ("BR09", "Fayetteville", "South Metro", "Fayetteville", "GA"),
            ("BR10", "Decatur", "East Metro", "Decatur", "GA"),
            ("BR11", "Snellville", "East Metro", "Snellville", "GA"),
            ("BR12", "Conyers", "East Metro", "Conyers", "GA"),
        ]
        df_branch = pd.DataFrame(branches_data, columns=["branch_code", "branch_name", "region", "city", "state"])
        products_data = [
            ("PRD_DEP_01", "Basic Checking", "Deposit", "Transactional"),
            ("PRD_DEP_02", "Premier Savings", "Deposit", "Savings"),
            ("PRD_DEP_03", "Money Market", "Deposit", "High-Yield"),
            ("PRD_DEP_04", "Certificate", "Deposit", "Term Deposit"),
            ("PRD_LND_01", "Business Term Loan", "Lending", "Term Financing"),
            ("PRD_LND_02", "Business Line of Credit", "Lending", "Revolving Credit"),
            ("PRD_LND_03", "Commercial Real Estate Loan", "Lending", "Real Estate"),
        ]
        df_product = pd.DataFrame(products_data, columns=["product_code", "product_name", "product_family", "product_category"])

        age_bands = ["18-25", "26-35", "36-45", "46-55", "56-65", "65+"]
        age_probs = [0.14, 0.22, 0.23, 0.19, 0.13, 0.09]
        b_codes = df_branch["branch_code"].tolist()
        members, m_c = [], 1

        def make_m(mid, jdt):
            ab = rng.choice(age_bands, p=age_probs)
            bc = rng.choice(b_codes)
            cp = 0.07 + (0.16 if ab == "18-25" else 0.0) + (0.12 if bc in ("BR03", "BR07") else 0.0)
            cdt, st_m = None, "Active"
            if rng.random() < cp:
                s_c = max(jdt + timedelta(days=45), pd.Timestamp("2023-01-15"))
                md = (pd.Timestamp("2025-12-31") - s_c).days
                if md > 10:
                    cdt = (s_c + timedelta(days=int(rng.integers(0, md)))).strftime("%Y-%m-%d")
                    st_m = "Closed"
            return {"member_id": f"MEM{mid:06d}", "full_name": f"SYN-Member-{mid:06d}", "national_id": f"SYN-ID-{mid:08d}",
                    "age_band": ab, "branch_code": bc, "member_since_date": jdt.strftime("%Y-%m-%d"), "close_date": cdt, "status": st_m}

        for _ in range(3000):
            members.append(make_m(m_c, pd.Timestamp("2018-01-01") + timedelta(days=int(rng.integers(0, 1825))))); m_c += 1
        for me in month_ends:
            ms = me.replace(day=1)
            for _ in range(int(rng.integers(60, 111))):
                members.append(make_m(m_c, ms + timedelta(days=int(rng.integers(0, (me - ms).days + 1))))); m_c += 1
        df_members = pd.DataFrame(members)

        dep_bal, acc_c = [], 1
        dep_p = ["PRD_DEP_01", "PRD_DEP_02", "PRD_DEP_03", "PRD_DEP_04"]
        ranges = {"PRD_DEP_01": (1500, 7500), "PRD_DEP_02": (5000, 22000), "PRD_DEP_03": (15000, 55000), "PRD_DEP_04": (10000, 45000)}
        for r in df_members.itertuples(index=False):
            n_dep = int(rng.choice([1, 2, 3, 4], p=[0.35, 0.38, 0.19, 0.08]))
            mj = pd.Timestamp(r.member_since_date)
            mc = pd.Timestamp(r.close_date) if pd.notna(r.close_date) else None
            for pc in rng.choice(dep_p, size=n_dep, replace=False):
                aid = f"ACC{acc_c:07d}"; acc_c += 1
                od = mj + timedelta(days=int(rng.integers(0, 10)))
                bal = float(rng.uniform(*ranges[pc]))
                for me in month_ends:
                    if od <= me and (mc is None or mc > me):
                        g = rng.normal(0.024, 0.02) if pc == "PRD_DEP_03" else rng.normal(0.005, 0.018)
                        prev = bal; bal = max(100.0, bal * (1.0 + g))
                        dep_bal.append({"month_end_date": me.strftime("%Y-%m-%d"), "account_id": aid, "member_id": r.member_id,
                                        "product_code": pc, "branch_code": r.branch_code, "deposit_balance_eom": round(bal, 2), "deposit_net_change": round(bal - prev, 2)})

        l_apps, l_bal, app_c = [], [], 1
        lnd_p = ["PRD_LND_01", "PRD_LND_02", "PRD_LND_03"]
        elig = df_members.sample(frac=0.14, random_state=42).to_dict("records")
        for me in month_ends:
            ms = me.replace(day=1)
            for _ in range(int(rng.integers(20, 61))):
                m = elig[int(rng.integers(0, len(elig)))]
                if pd.Timestamp(m["member_since_date"]) > me or (pd.notna(m["close_date"]) and pd.Timestamp(m["close_date"]) <= me):
                    continue
                aid_app = f"APP{app_c:06d}"; acc_id = f"LN{app_c:06d}"; app_c += 1
                pc = rng.choice(lnd_p, p=[0.45, 0.35, 0.20]); bc = m["branch_code"]
                adt = ms + timedelta(days=int(rng.integers(0, (me - ms).days + 1)))
                is_appr = rng.random() < (0.65 + (0.06 if pc == "PRD_LND_01" else -0.06 if pc == "PRD_LND_03" else 0.0))
                apdt, fdt, dtf, sta = None, None, None, "Rejected"
                amt = round(float(rng.uniform(25000, 320000)), 2)
                if is_appr:
                    apdt = adt + timedelta(days=int(rng.integers(3, 11)))
                    dtf = int(rng.integers(30, 46)) if bc in ("BR04", "BR10") else int(rng.integers(14, 28))
                    fdt = adt + timedelta(days=dtf)
                    sta = "Funded" if fdt <= pd.Timestamp("2025-12-31") else "Approved"
                    bal, pay = amt, amt / int(rng.integers(36, 84))
                    is_del = rng.random() < (0.11 if pc == "PRD_LND_02" else 0.022)
                    mc = pd.Timestamp(m["close_date"]) if pd.notna(m["close_date"]) else None
                    for lme in month_ends:
                        if fdt <= lme and bal > 0 and (mc is None or mc > lme):
                            bal = max(0.0, bal - pay * rng.uniform(0.85, 1.15))
                            if bal <= 0:
                                break
                            dpd = int(rng.integers(30, 95)) if (is_del and rng.random() < 0.65) else 0
                            l_bal.append({"month_end_date": lme.strftime("%Y-%m-%d"), "account_id": acc_id, "application_id": aid_app,
                                          "member_id": m["member_id"], "product_code": pc, "branch_code": bc,
                                          "loan_balance_eom": round(bal, 2), "days_past_due": dpd, "delinquent_balance_eom": round(bal, 2) if dpd >= 30 else 0.0})
                l_apps.append({"application_id": aid_app, "account_id": acc_id if is_appr else None, "member_id": m["member_id"],
                               "product_code": pc, "branch_code": bc, "application_date": adt.strftime("%Y-%m-%d"),
                               "approval_date": apdt.strftime("%Y-%m-%d") if apdt else None,
                               "funding_date": fdt.strftime("%Y-%m-%d") if fdt else None,
                               "requested_amount": amt, "days_to_fund": dtf, "application_status": sta})

        df_dep_bal = pd.DataFrame(dep_bal)
        df_loan_apps = pd.DataFrame(l_apps)
        df_loan_bal = pd.DataFrame(l_bal)

    df_m = df_members.copy()
    d1 = pd.to_datetime(df_m["member_since_date"], format="%Y-%m-%d", errors="coerce")
    d2 = pd.to_datetime(df_m["member_since_date"], format="%d/%m/%Y", errors="coerce")
    df_m["member_since_date"] = d1.fillna(d2)
    df_m["close_date"] = pd.to_datetime(df_m["close_date"], errors="coerce")
    df_m["status"] = df_m["status"].astype(str).str.strip().str.title()

    dim_member = df_m[~(df_m.duplicated(subset=["member_id"], keep="first") | df_m["branch_code"].isna())].copy()
    dim_member["full_name_token"] = dim_member["full_name"].apply(tokenize_pii)
    dim_member["national_id_token"] = dim_member["national_id"].apply(tokenize_pii)
    dim_member = dim_member.drop(columns=["full_name", "national_id"])

    valid_m = set(dim_member["member_id"])
    dim_branch = df_branch.copy()
    dim_product = df_product.copy()
    dim_date = pd.DataFrame({
        "date_key": month_ends.strftime("%Y%m%d").astype(int),
        "month_end_date": month_ends.strftime("%Y-%m-%d"),
        "year": month_ends.year,
        "month_label": month_ends.strftime("%Y-%m")
    })

    fact_deposit = df_dep_bal[(df_dep_bal["deposit_balance_eom"] >= 0) & (df_dep_bal["member_id"].isin(valid_m))].copy()
    fact_deposit["date_key"] = pd.to_datetime(fact_deposit["month_end_date"]).dt.strftime("%Y%m%d").astype(int)

    apps_c = df_loan_apps[df_loan_apps["member_id"].isin(valid_m)].copy()
    lb_c = df_loan_bal[df_loan_bal["member_id"].isin(valid_m)].copy()
    apps_c["app_me"] = pd.to_datetime(apps_c["application_date"]).dt.to_period("M").dt.to_timestamp("M").dt.strftime("%Y-%m-%d")
    apps_c["appr_me"] = pd.to_datetime(apps_c["approval_date"]).dt.to_period("M").dt.to_timestamp("M").dt.strftime("%Y-%m-%d")
    apps_c["fund_me"] = pd.to_datetime(apps_c["funding_date"]).dt.to_period("M").dt.to_timestamp("M").dt.strftime("%Y-%m-%d")

    rec = apps_c.groupby(["app_me", "member_id", "product_code", "branch_code"]).size().reset_index(name="applications_received").rename(columns={"app_me": "month_end_date"})
    appr = apps_c.dropna(subset=["appr_me"]).groupby(["appr_me", "member_id", "product_code", "branch_code"]).size().reset_index(name="applications_approved").rename(columns={"appr_me": "month_end_date"})
    fund = apps_c.dropna(subset=["fund_me"]).groupby(["fund_me", "member_id", "product_code", "branch_code"]).agg(loans_funded_count=("application_id", "count"), days_to_fund_total=("days_to_fund", "sum")).reset_index().rename(columns={"fund_me": "month_end_date"})
    lbal = lb_c.groupby(["month_end_date", "member_id", "product_code", "branch_code"]).agg(loan_balance_eom=("loan_balance_eom", "sum"), delinquent_balance_eom=("delinquent_balance_eom", "sum")).reset_index()

    fact_lending = lbal.merge(rec, on=["month_end_date", "member_id", "product_code", "branch_code"], how="outer") \
                       .merge(appr, on=["month_end_date", "member_id", "product_code", "branch_code"], how="outer") \
                       .merge(fund, on=["month_end_date", "member_id", "product_code", "branch_code"], how="outer").fillna(0)
    fact_lending = fact_lending[fact_lending["month_end_date"].isin(set(dim_date["month_end_date"]))].copy()
    fact_lending["date_key"] = pd.to_datetime(fact_lending["month_end_date"]).dt.strftime("%Y%m%d").astype(int)

    dep_cnt = fact_deposit.groupby(["month_end_date", "member_id"]).size().reset_index(name="dep_cnt")
    lnd_cnt = lb_c[lb_c["loan_balance_eom"] > 0].groupby(["month_end_date", "member_id"]).size().reset_index(name="lnd_cnt")
    m_base = dim_member[["member_id", "branch_code", "member_since_date", "close_date"]].copy()
    mem_rows = []
    for me in month_ends:
        ms = me.replace(day=1)
        sub = m_base[m_base["member_since_date"] <= me].copy()
        sub["month_end_date"] = me.strftime("%Y-%m-%d")
        sub["new_member_count"] = ((sub["member_since_date"] >= ms) & (sub["member_since_date"] <= me)).astype(int)
        sub["closed_member_count"] = ((sub["close_date"] >= ms) & (sub["close_date"] <= me)).astype(int)
        mem_rows.append(sub[["month_end_date", "member_id", "branch_code", "new_member_count", "closed_member_count"]])
    fact_membership = pd.concat(mem_rows, ignore_index=True)
    fact_membership = fact_membership.merge(dep_cnt, on=["month_end_date", "member_id"], how="left") \
                                     .merge(lnd_cnt, on=["month_end_date", "member_id"], how="left")
    fact_membership[["dep_cnt", "lnd_cnt"]] = fact_membership[["dep_cnt", "lnd_cnt"]].fillna(0).astype(int)
    fact_membership["active_account_count"] = fact_membership["dep_cnt"] + fact_membership["lnd_cnt"]
    fact_membership["active_member_count"] = (fact_membership["active_account_count"] >= 1).astype(int)
    fact_membership["date_key"] = pd.to_datetime(fact_membership["month_end_date"]).dt.strftime("%Y%m%d").astype(int)

    m_lkp = dim_member[["member_id", "age_band"]]
    fact_membership = fact_membership.merge(dim_date, on=["date_key", "month_end_date"], how="left") \
                                     .merge(dim_branch[["branch_code", "branch_name", "region"]], on="branch_code", how="left") \
                                     .merge(m_lkp, on="member_id", how="left")
    fact_deposit = fact_deposit.merge(dim_date, on=["date_key", "month_end_date"], how="left") \
                               .merge(dim_branch[["branch_code", "branch_name", "region"]], on="branch_code", how="left") \
                               .merge(dim_product, on="product_code", how="left") \
                               .merge(m_lkp, on="member_id", how="left")
    fact_lending = fact_lending.merge(dim_date, on=["date_key", "month_end_date"], how="left") \
                               .merge(dim_branch[["branch_code", "branch_name", "region"]], on="branch_code", how="left") \
                               .merge(dim_product, on="product_code", how="left") \
                               .merge(m_lkp, on="member_id", how="left")

    return dim_date, dim_branch, dim_product, dim_member, fact_membership, fact_deposit, fact_lending


def expand_to_weekly(df_monthly, val_cols, is_additive=True):
    weights = [0.23, 0.26, 0.24, 0.27]
    rows = []
    for r in df_monthly.itertuples(index=False):
        for idx, w in enumerate(weights, 1):
            item = {"period_label": f"{r.month_label}-W{idx}"}
            for c in val_cols:
                v = getattr(r, c)
                item[c] = v * w if is_additive else v * (0.985 + 0.01 * idx)
            rows.append(item)
    return pd.DataFrame(rows)


dim_date, dim_branch, dim_product, dim_member, fm_all, fd_all, fl_all = load_dw()

# ==============================================================================
# 3. SIDEBAR NAVIGASI
# ==============================================================================
NAV_MAP = {
    "📊 Overview": "Overview",
    "👥 Membership": "Membership",
    "💰 Deposit": "Deposit",
    "🏦 Business Lending": "Business Lending",
    "🔗 Cross-Subject": "Cross-Subject"
}

if "page" not in st.session_state:
    st.session_state.page = "Overview"

with st.sidebar:
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;padding-bottom:10px;border-bottom:1px solid #E2E8F0;margin-bottom:12px;">
        {get_logo_html(36)}
        <div>
            <div style="font-size:13.5px;font-weight:800;color:#1B2A4A;line-height:1.15;">Delta Community</div>
            <div style="font-size:10px;color:#1E4DB7;font-weight:700;">Credit Union BI</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    for label, target in NAV_MAP.items():
        is_active = (st.session_state.page == target)
        if st.button(label, key=f"nav_{target}", use_container_width=True, type="primary" if is_active else "secondary"):
            st.session_state.page = target
            st.rerun()

page = st.session_state.page
selected_nav = [k for k, v in NAV_MAP.items() if v == page][0]
# ==============================================================================
# 4. HEADER TEAL BLUE & TOP FILTER BAR
# ==============================================================================
olap_map = {
    "Overview": "OLAP: ROLL-UP & SLICING",
    "Membership": "OLAP: DICING (AGE & CABANG)",
    "Deposit": "OLAP: SLICE & PIVOT",
    "Business Lending": "OLAP: SLICE & SLA CABANG",
    "Cross-Subject": "OLAP: CROSS-STAR DIMENSIONS"
}

st.markdown(f"""
<div class="top-bar">
    <div style="display:flex;align-items:center;gap:10px;">
        {get_logo_html(32)}
        <div>
            <div class="top-title">Delta Community Credit Union — {selected_nav}</div>
            <div class="top-sub">Single View of Member | Executive BI Dashboard</div>
        </div>
    </div>
    <div class="olap-pill">{olap_map[page]}</div>
</div>
""", unsafe_allow_html=True)

f1, f2, f3, f4, f5, f6 = st.columns([0.9, 1.1, 1.05, 1.2, 1.15, 0.9])
with f1: time_grain = st.selectbox("Granularitas", ["Month", "Week", "Year"], index=0)
with f2:
    if time_grain == "Week":
        months_opt = dim_date["month_label"].tolist()
        sel_period = st.selectbox("Bulan (W1–W4)", months_opt, index=len(months_opt) - 1)
    else:
        sel_period = st.selectbox("Tahun", ["All Years"] + [str(y) for y in sorted(dim_date["year"].unique())], index=0)
with f3: sel_reg = st.selectbox("Region", ["All Regions"] + sorted(dim_branch["region"].unique().tolist()), index=0)
with f4:
    br_pool = dim_branch if sel_reg == "All Regions" else dim_branch[dim_branch["region"] == sel_reg]
    sel_br = st.selectbox("Cabang", ["All Branches"] + sorted(br_pool["branch_name"].unique().tolist()), index=0)
with f5: sel_cat = st.selectbox("Kategori", ["All Categories"] + sorted(dim_product["product_category"].unique().tolist()), index=0)
with f6: sel_age = st.selectbox("Age Band", ["All Ages"] + sorted(dim_member["age_band"].unique().tolist()), index=0)

# Terapkan Filter
if time_grain == "Week":
    dk_lo = dk_hi = int(dim_date.loc[dim_date["month_label"] == sel_period, "date_key"].iloc[0])
elif sel_period == "All Years":
    dk_lo, dk_hi = int(dim_date["date_key"].min()), int(dim_date["date_key"].max())
else:
    sub_d = dim_date[dim_date["year"] == int(sel_period)]
    dk_lo, dk_hi = int(sub_d["date_key"].min()), int(sub_d["date_key"].max())

end_m_label = dim_date.loc[dim_date["date_key"] == dk_hi, "month_label"].iloc[0]
prev_dates = dim_date.loc[dim_date["date_key"] < dk_hi, "date_key"]
prev_dk = int(prev_dates.max()) if len(prev_dates) else dk_hi

branches_sel = br_pool["branch_name"].tolist() if sel_br == "All Branches" else [sel_br]
cats_sel = dim_product["product_category"].unique().tolist() if sel_cat == "All Categories" else [sel_cat]
ages_sel = dim_member["age_band"].unique().tolist() if sel_age == "All Ages" else [sel_age]

fm = fm_all[(fm_all["date_key"].between(dk_lo, dk_hi)) & (fm_all["branch_name"].isin(branches_sel)) & (fm_all["age_band"].isin(ages_sel))]
fd = fd_all[(fd_all["date_key"].between(dk_lo, dk_hi)) & (fd_all["branch_name"].isin(branches_sel)) & (fd_all["product_category"].isin(cats_sel)) & (fd_all["age_band"].isin(ages_sel))]
fl = fl_all[(fl_all["date_key"].between(dk_lo, dk_hi)) & (fl_all["branch_name"].isin(branches_sel)) & (fl_all["product_category"].isin(cats_sel)) & (fl_all["age_band"].isin(ages_sel))]

# ==============================================================================
# HALAMAN 1: OVERVIEW
# ==============================================================================
if page == "Overview":
    fm_l = fm[fm["date_key"] == dk_hi]
    fm_p = fm_all[(fm_all["date_key"] == prev_dk) & (fm_all["branch_name"].isin(branches_sel)) & (fm_all["age_band"].isin(ages_sel))]
    fd_l = fd[fd["date_key"] == dk_hi]
    fl_l = fl[fl["date_key"] == dk_hi]

    act_m = int(fm_l["active_member_count"].sum()) or 1
    prev_act = int(fm_p["active_member_count"].sum()) or 1
    attr_r = 100.0 * int(fm_l["closed_member_count"].sum()) / prev_act
    tot_dep = float(fd_l["deposit_balance_eom"].sum())
    out_l = float(fl_l["loan_balance_eom"].sum())
    del_r = (100.0 * fl_l["delinquent_balance_eom"].sum() / out_l) if out_l else 0.0
    ldr = (100.0 * out_l / tot_dep) if tot_dep else 0.0
    both_s = 100.0 * len(set(fd_l["member_id"]) & set(fl_l.loc[fl_l["loan_balance_eom"] > 0, "member_id"])) / act_m

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1: kpi_card("Active Members", f"{act_m:,}", f"Attrition: {attr_r:.2f}% ({end_m_label})", "👥", PALETTE["navy"], PALETTE["coral"])
    with k2: kpi_card("Total Deposit", f"${tot_dep/1e6:,.2f}M", f"Avg ${tot_dep/act_m:,.0f}/member", "💰", PALETTE["teal"])
    with k3: kpi_card("Outstanding Loans", f"${out_l/1e6:,.2f}M", f"Delinquency: {del_r:.2f}%", "🏦", PALETTE["sage"], PALETTE["coral"])
    with k4: kpi_card("Loan-to-Deposit", f"{ldr:.2f}%", "Cross-Star KPI", "⚖️", PALETTE["gold"], PALETTE["navy"])
    with k5: kpi_card("Both Products", f"{both_s:.2f}%", "Deposit + Lending", "🔗", PALETTE["teal"])

    g_col = "month_label" if time_grain in ("Week", "Month") else "year"
    d_tr = fd.groupby(g_col, as_index=False)["deposit_balance_eom"].sum().assign(dep_m=lambda x: x["deposit_balance_eom"] / 1e6)
    l_tr = fl.groupby(g_col, as_index=False)["loan_balance_eom"].sum().assign(lnd_m=lambda x: x["loan_balance_eom"] / 1e6)
    tr = d_tr.merge(l_tr, on=g_col, how="left").fillna(0)
    if time_grain == "Week":
        tr = expand_to_weekly(tr, ["dep_m", "lnd_m"], is_additive=False); x_c = "period_label"
    else:
        tr[g_col] = tr[g_col].astype(str); x_c = g_col

    c1, c2 = st.columns([1.9, 1])
    with c1:
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(x=tr[x_c], y=tr["dep_m"], name="Deposit ($M)", fill="tozeroy", line=dict(color=PALETTE["teal"], width=2)))
        fig1.add_trace(go.Scatter(x=tr[x_c], y=tr["lnd_m"], name="Loan ($M)", yaxis="y2", line=dict(color=PALETTE["sage"], width=2)))
        fig1.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False))
        st.plotly_chart(style_chart(fig1, f"Tren Deposit vs Lending ($M) — {time_grain}", 225), use_container_width=True)
    with c2:
        reg_d = fd_l.groupby("region", as_index=False)["deposit_balance_eom"].sum()
        fig2 = px.pie(reg_d, names="region", values="deposit_balance_eom", hole=0.58, color_discrete_sequence=CHART_SEQ)
        fig2.update_traces(textposition="inside", textinfo="percent")
        st.plotly_chart(style_chart(fig2, f"Proporsi Deposit per Region ({end_m_label})", 225), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        age_d = fm.groupby("age_band", as_index=False).agg(c=("closed_member_count", "sum"), a=("active_member_count", "sum"))
        age_d["pct"] = 100.0 * age_d["c"] / age_d["a"].replace(0, np.nan)
        fig3 = px.bar(age_d, x="age_band", y="pct", text_auto=".2f", color_discrete_sequence=[PALETTE["coral"]])
        st.plotly_chart(style_chart(fig3, "Attrition Rate (%) per Age Band", 215, show_legend=False), use_container_width=True)
    with c4:
        prod_d = fd_l.groupby("product_name", as_index=False)["deposit_balance_eom"].sum().assign(bal_m=lambda x: x["deposit_balance_eom"] / 1e6)
        fig4 = px.bar(prod_d.sort_values("bal_m"), y="product_name", x="bal_m", orientation="h", text_auto=".1f", color_discrete_sequence=[PALETTE["navy"]])
        st.plotly_chart(style_chart(fig4, f"Saldo Deposit per Produk ($M) — {end_m_label}", 215, show_legend=False), use_container_width=True)

# ==============================================================================
# HALAMAN 2: MEMBERSHIP
# ==============================================================================
elif page == "Membership":
    mm = fm.groupby("month_label", as_index=False).agg(
        new_m=("new_member_count", "sum"), closed_m=("closed_member_count", "sum"),
        active_m=("active_member_count", "sum"), acc=("active_account_count", "sum")
    ).sort_values("month_label")
    mm["attr"] = 100.0 * mm["closed_m"] / mm["active_m"].shift(1).fillna(mm["active_m"]).replace(0, np.nan)
    prod_per_m = (mm["acc"].iloc[-1] / mm["active_m"].iloc[-1]) if len(mm) and mm["active_m"].iloc[-1] else 0.0

    k1, k2, k3, k4 = st.columns(4)
    with k1: kpi_card("New Members", f"{int(mm['new_m'].sum()):,}", sel_period, "🌱", PALETTE["sage"])
    with k2: kpi_card("Closed Memberships", f"{int(mm['closed_m'].sum()):,}", sel_period, "📉", PALETTE["coral"], PALETTE["coral"])
    with k3: kpi_card("Avg Attrition Rate", f"{mm['attr'].mean():.2f}%", "Closed / Prev Active", "⚠️", PALETTE["coral"], PALETTE["coral"])
    with k4: kpi_card("Products / Member", f"{prod_per_m:.2f}", f"Per {end_m_label}", "🧺", PALETTE["teal"])

    c1, c2 = st.columns(2)
    with c1:
        age_d = fm.groupby("age_band", as_index=False).agg(c=("closed_member_count", "sum"), a=("active_member_count", "sum"))
        age_d["pct"] = 100.0 * age_d["c"] / age_d["a"].replace(0, np.nan)
        fig1 = px.bar(age_d, x="age_band", y="pct", text_auto=".2f", color_discrete_sequence=[PALETTE["coral"]])
        st.plotly_chart(style_chart(fig1, "Attrition Rate (%) menurut Age Band", 225, show_legend=False), use_container_width=True)
    with c2:
        br_d = fm.groupby(["region", "branch_name"], as_index=False).agg(c=("closed_member_count", "sum"), a=("active_member_count", "sum"))
        br_d["pct"] = 100.0 * br_d["c"] / br_d["a"].replace(0, np.nan)
        fig2 = px.bar(br_d.sort_values("pct"), y="branch_name", x="pct", color="region", orientation="h", color_discrete_sequence=CHART_SEQ)
        st.plotly_chart(style_chart(fig2, "Attrition Rate (%) per Cabang", 225), use_container_width=True)

    if time_grain == "Week":
        tr_m = expand_to_weekly(mm[["month_label", "new_m", "closed_m"]], ["new_m", "closed_m"], is_additive=True); xm = "period_label"
    elif time_grain == "Year":
        tr_m = fm.groupby("year", as_index=False).agg(new_m=("new_member_count", "sum"), closed_m=("closed_member_count", "sum"))
        tr_m["year"] = tr_m["year"].astype(str); xm = "year"
    else:
        tr_m, xm = mm, "month_label"

    fig3 = go.Figure()
    fig3.add_trace(go.Bar(x=tr_m[xm], y=tr_m["new_m"], name="New Members", marker_color=PALETTE["sage"]))
    fig3.add_trace(go.Bar(x=tr_m[xm], y=tr_m["closed_m"], name="Closed", marker_color=PALETTE["coral"]))
    fig3.update_layout(barmode="group")
    st.plotly_chart(style_chart(fig3, f"New Members vs Closed Memberships ({time_grain})", 215), use_container_width=True)

# ==============================================================================
# HALAMAN 3: DEPOSIT
# ==============================================================================
elif page == "Deposit":
    fd_l = fd[fd["date_key"] == dk_hi]
    act_l = fm[fm["date_key"] == dk_hi]["active_member_count"].sum() or 1

    k1, k2, k3 = st.columns(3)
    with k1: kpi_card("Total Deposit Balance", f"${fd_l['deposit_balance_eom'].sum()/1e6:,.2f}M", f"Per {end_m_label}", "💰", PALETTE["navy"])
    with k2: kpi_card("Net Deposit Growth", f"${fd['deposit_net_change'].sum()/1e6:,.2f}M", sel_period, "📈", PALETTE["sage"])
    with k3: kpi_card("Avg Balance / Member", f"${fd_l['deposit_balance_eom'].sum()/act_l:,.0f}", f"Per {end_m_label}", "👤", PALETTE["teal"])

    g_col = "month_label" if time_grain in ("Week", "Month") else "year"
    dp = fd.groupby([g_col, "product_name"], as_index=False)["deposit_balance_eom"].sum().assign(bal_m=lambda x: x["deposit_balance_eom"] / 1e6)
    dp[g_col] = dp[g_col].astype(str)
    fig_d = px.area(dp, x=g_col, y="bal_m", color="product_name", color_discrete_sequence=CHART_SEQ)
    st.plotly_chart(style_chart(fig_d, f"Pertumbuhan Saldo Deposit ($M) per Produk ({time_grain})", 240), use_container_width=True)

    piv = pd.pivot_table(fd_l, values="deposit_balance_eom", index="region", columns="product_name", aggfunc="sum", margins=True, margins_name="Total").fillna(0) / 1e6
    st.markdown(f"<div style='font-size:12px;font-weight:700;color:{PALETTE['navy']};margin-bottom:4px;'>📋 OLAP PIVOT: Saldo Deposit ($ Juta) — Region × Produk ({end_m_label})</div>", unsafe_allow_html=True)
    st.dataframe(piv.style.format("${:,.2f}M"), use_container_width=True, height=195)

# ==============================================================================
# HALAMAN 4: BUSINESS LENDING
# ==============================================================================
elif page == "Business Lending":
    fl_l = fl[fl["date_key"] == dk_hi]
    apps_r, apps_a = int(fl["applications_received"].sum()), int(fl["applications_approved"].sum())
    f_cnt, out_l = float(fl["loans_funded_count"].sum()), float(fl_l["loan_balance_eom"].sum())

    k1, k2, k3, k4, k5 = st.columns(5)
    with k1: kpi_card("Applications", f"{apps_r:,}", sel_period, "📝", PALETTE["navy"])
    with k2: kpi_card("Approval Rate", f"{(100*apps_a/apps_r if apps_r else 0):.1f}%", f"{apps_a:,} Approved", "✅", PALETTE["sage"])
    with k3: kpi_card("Avg Days to Fund", f"{(fl['days_to_fund_total'].sum()/f_cnt if f_cnt else 0):.1f} d", "Target < 30 d", "⏱️", PALETTE["gold"], PALETTE["navy"])
    with k4: kpi_card("Outst. Loan", f"${out_l/1e6:,.2f}M", f"Per {end_m_label}", "🏦", PALETTE["teal"])
    with k5: kpi_card("Delinquency Rate", f"{(100*fl_l['delinquent_balance_eom'].sum()/out_l if out_l else 0):.2f}%", "≥ 30 Hari", "🚨", PALETTE["coral"], PALETTE["coral"])

    c1, c2 = st.columns(2)
    with c1:
        dp = fl.groupby("product_name", as_index=False).agg(d=("delinquent_balance_eom", "sum"), b=("loan_balance_eom", "sum"))
        dp["pct"] = 100.0 * dp["d"] / dp["b"].replace(0, np.nan)
        fig1 = px.bar(dp.sort_values("pct", ascending=False), x="product_name", y="pct", text_auto=".2f", color_discrete_sequence=[PALETTE["coral"]])
        st.plotly_chart(style_chart(fig1, "Delinquency Rate (%) per Produk Lending", 380, show_legend=False), use_container_width=True)
    with c2:
        db = fl.groupby(["region", "branch_name"], as_index=False).agg(t=("days_to_fund_total", "sum"), c=("loans_funded_count", "sum"))
        db["days"] = db["t"] / db["c"].replace(0, np.nan)
        fig2 = px.bar(db.sort_values("days"), y="branch_name", x="days", color="region", orientation="h", color_discrete_sequence=CHART_SEQ)
        st.plotly_chart(style_chart(fig2, "Rata-rata Days to Fund per Cabang (SLA)", 380), use_container_width=True)

# ==============================================================================
# HALAMAN 5: CROSS-SUBJECT
# ==============================================================================
elif page == "Cross-Subject":
    dep_m = fd.groupby("month_label", as_index=False)["deposit_balance_eom"].sum()
    lnd_m = fl.groupby("month_label", as_index=False)["loan_balance_eom"].sum()
    act_m = fm.groupby("month_label", as_index=False)["active_member_count"].sum()
    both_rows = [{"month_label": ml, "both_cnt": len(set(fd.loc[fd["month_label"] == ml, "member_id"]) & set(fl.loc[(fl["month_label"] == ml) & (fl["loan_balance_eom"] > 0), "member_id"]))} for ml in sorted(fm["month_label"].unique())]
    cs = dep_m.merge(lnd_m, on="month_label", how="left").merge(act_m, on="month_label", how="left").merge(pd.DataFrame(both_rows), on="month_label", how="left").fillna(0).sort_values("month_label")
    cs["ldr"] = 100.0 * cs["loan_balance_eom"] / cs["deposit_balance_eom"].replace(0, np.nan)
    cs["both_pct"] = 100.0 * cs["both_cnt"] / cs["active_member_count"].replace(0, np.nan)

    k1, k2 = st.columns(2)
    with k1: kpi_card("Loan-to-Deposit Ratio (LDR)", f"{(cs['ldr'].iloc[-1] if len(cs) else 0):.2f}%", "Business Lending ÷ Deposit", "⚖️", PALETTE["navy"])
    with k2: kpi_card("Share of Members with Both Products", f"{(cs['both_pct'].iloc[-1] if len(cs) else 0):.2f}%", "Lintas 3 Star (Deposit + Lending)", "🔗", PALETTE["sage"])

    if time_grain == "Week":
        cs_plot = expand_to_weekly(cs[["month_label", "ldr", "both_pct"]], ["ldr", "both_pct"], is_additive=False); xc = "period_label"
    elif time_grain == "Year":
        cs_plot = cs.assign(year=cs["month_label"].str[:4]).groupby("year", as_index=False)[["ldr", "both_pct"]].mean(); xc = "year"
    else:
        cs_plot, xc = cs, "month_label"

    c1, c2 = st.columns(2)
    with c1:
        fig1 = px.line(cs_plot, x=xc, y="ldr", markers=True, color_discrete_sequence=[PALETTE["teal"]])
        st.plotly_chart(style_chart(fig1, f"Tren Loan-to-Deposit Ratio (%) — {time_grain}", 380, show_legend=False), use_container_width=True)
    with c2:
        fig2 = px.line(cs_plot, x=xc, y="both_pct", markers=True, color_discrete_sequence=[PALETTE["sage"]])
        st.plotly_chart(style_chart(fig2, f"Tren Share of Members with Both Products (%) — {time_grain}", 380, show_legend=False), use_container_width=True)