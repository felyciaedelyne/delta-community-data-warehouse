import pandas as pd
import plotly.express as px
import streamlit as st
from config import PALETTE, CHART_SEQ
from components.ui import kpi_card, style_chart

#Mengambil data
def render_deposit(ctx):
    fm, fd = ctx["fm"], ctx["fd"]
    dk_hi, end_m_label, sel_period, time_grain = ctx["dk_hi"], ctx["end_m_label"], ctx["sel_period"], ctx["time_grain"]

    #Menentukan data periode terakhir
    fd_l = fd[fd["date_key"] == dk_hi]
    act_l = fm[fm["date_key"] == dk_hi]["active_member_count"].sum() or 1

    #Menampilkan KPI
    k1, k2, k3 = st.columns(3)
    with k1: kpi_card("Total Deposit Balance", f"${fd_l['deposit_balance_eom'].sum()/1e6:,.2f}M", f"", PALETTE["sage"])
    with k2: kpi_card("Net Deposit Growth", f"${fd['deposit_net_change'].sum()/1e6:,.2f}M", f"", PALETTE["teal"])
    with k3: kpi_card("Avg Balance / Member", f"${fd_l['deposit_balance_eom'].sum()/act_l:,.0f}", f"", PALETTE["sage"])

    #Membuat grafik pertumbuhan
    g_col = "month_label" if time_grain in ("Week", "Month") else "year"
    dp = fd.groupby([g_col, "product_name"], as_index=False)["deposit_balance_eom"].sum().assign(bal_m=lambda x: x["deposit_balance_eom"] / 1e6)
    dp[g_col] = dp[g_col].astype(str)
    fig_d = px.area(dp, x=g_col, y="bal_m", color="product_name", color_discrete_sequence=CHART_SEQ)
    st.plotly_chart(style_chart(fig_d, f"Deposit Balance Growth ($M) by Product ({time_grain})", 240), use_container_width=True)

    piv = pd.pivot_table(fd_l, values="deposit_balance_eom", index="region", columns="product_name", aggfunc="sum", margins=True, margins_name="Total").fillna(0) / 1e6
    st.markdown(f"<div style='font-size:12px;font-weight:700;color:{PALETTE['navy']};margin-bottom:4px;'> Deposit Balance($M) by Region ({end_m_label})</div>", unsafe_allow_html=True)
    st.dataframe(piv.style.format("${:,.2f}M"), use_container_width=True, height=195)