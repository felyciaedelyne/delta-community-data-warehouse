import numpy as np
import plotly.express as px
import streamlit as st
from config import PALETTE, CHART_SEQ
from components.ui import kpi_card, style_chart

#Mengambil data
def render_lending(ctx):
    fl = ctx["fl"]
    dk_hi, end_m_label, sel_period = ctx["dk_hi"], ctx["end_m_label"], ctx["sel_period"]

    #Menentukan data dan menghitung indikator
    fl_l = fl[fl["date_key"] == dk_hi]
    apps_r, apps_a = int(fl["applications_received"].sum()), int(fl["applications_approved"].sum())
    f_cnt, out_l = float(fl["loans_funded_count"].sum()), float(fl_l["loan_balance_eom"].sum())

    #Menampilkan KPI
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1: kpi_card(" Applications Received", f"{apps_r:,}", f"", PALETTE["sage"])
    with k2: kpi_card("Approval Rate", f"{(100*apps_a/apps_r if apps_r else 0):.1f}%", f"{apps_a:,} Approved", PALETTE["teal"])
    with k3: kpi_card("Avg Days to Fund", f"{(fl['days_to_fund_total'].sum()/f_cnt if f_cnt else 0):.1f} d", "Target less than < 30 days", PALETTE["sage"])
    with k4: kpi_card("Outstanding Loan", f"${out_l/1e6:,.2f}M", f"", PALETTE["teal"])
    with k5: kpi_card("Delinquency Rate", f"{(100*fl_l['delinquent_balance_eom'].sum()/out_l if out_l else 0):.2f}%", "≥ 30 Hari", PALETTE["sage"])

    #Membuat visualisasi analisis
    c1, c2 = st.columns(2)
    with c1:
        dp = fl.groupby("product_name", as_index=False).agg(d=("delinquent_balance_eom", "sum"), b=("loan_balance_eom", "sum"))
        dp["pct"] = 100.0 * dp["d"] / dp["b"].replace(0, np.nan)
        fig1 = px.bar(dp.sort_values("pct", ascending=False), x="product_name", y="pct", text_auto=".2f", color_discrete_sequence=[PALETTE["coral"]])
        st.plotly_chart(style_chart(fig1, "Delinquency Rate (%) by Product Lending", 380, show_legend=False), use_container_width=True)
    with c2:
        db = fl.groupby(["region", "branch_name"], as_index=False).agg(t=("days_to_fund_total", "sum"), c=("loans_funded_count", "sum"))
        db["days"] = db["t"] / db["c"].replace(0, np.nan)
        fig2 = px.bar(db.sort_values("days"), y="branch_name", x="days", color="region", orientation="h", color_discrete_sequence=CHART_SEQ)
        st.plotly_chart(style_chart(fig2, "Average Days to Fund by Branches", 380), use_container_width=True)