import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from config import PALETTE, CHART_SEQ
from components.ui import kpi_card, style_chart
from data_load import expand_to_weekly

#Mengambil data
def render_membership(ctx):
    fm = ctx["fm"]
    sel_period, end_m_label, time_grain = ctx["sel_period"], ctx["end_m_label"], ctx["time_grain"]

    #Menghitung data member
    mm = (
        fm.groupby("month_label", as_index=False)
        .agg(
            new_m=("new_member_count", "sum"),
            closed_m=("closed_member_count", "sum"),
            active_m=("active_member_count", "sum"),
            acc=("active_account_count", "sum"),
        )
        .sort_values("month_label")
    )
    mm["attr"] = 100.0 * mm["closed_m"] / mm["active_m"].shift(1).fillna(mm["active_m"]).replace(0, np.nan)
    prod_per_m = (mm["acc"].iloc[-1] / mm["active_m"].iloc[-1]) if len(mm) and mm["active_m"].iloc[-1] else 0.0

    #Menampilkan KPI
    k1, k2, k3, k4 = st.columns(4)
    with k1: kpi_card("New Members", f"{int(mm['new_m'].sum()):,}", f"", PALETTE["sage"])
    with k2: kpi_card("Closed Memberships", f"{int(mm['closed_m'].sum()):,}", f"", PALETTE["teal"])
    with k3: kpi_card("Avg Attrition Rate", f"{mm['attr'].mean():.2f}%", f"", PALETTE["sage"])
    with k4: kpi_card("Products / Member", f"{prod_per_m:.2f}", f"", PALETTE["teal"])

    #Menampilkan grafik yang dikelompokkan berdasarkan usia
    c1, c2 = st.columns(2)
    with c1:
        age_d = fm.groupby("age_band", as_index=False).agg(c=("closed_member_count", "sum"), a=("active_member_count", "sum"))
        age_d["pct"] = 100.0 * age_d["c"] / age_d["a"].replace(0, np.nan)
        fig1 = px.bar(age_d, x="age_band", y="pct", text_auto=".2f", color_discrete_sequence=[PALETTE["coral"]])
        st.plotly_chart(style_chart(fig1, "Member Attrition (%) by Age Band", 225, show_legend=False), use_container_width=True)
    with c2:
        br_d = fm.groupby(["region", "branch_name"], as_index=False).agg(c=("closed_member_count", "sum"), a=("active_member_count", "sum"))
        br_d["pct"] = 100.0 * br_d["c"] / br_d["a"].replace(0, np.nan)
        fig2 = px.bar(br_d.sort_values("pct"), y="branch_name", x="pct", color="region", orientation="h", color_discrete_sequence=CHART_SEQ)
        st.plotly_chart(style_chart(fig2, "Member Attrition (%) by Branches", 225), use_container_width=True)

    #Menampilkan grafik berdasarkan pemilihan waktu
    if time_grain == "Week":
        tr_m = expand_to_weekly(mm[["month_label", "new_m", "closed_m"]], ["new_m", "closed_m"], is_additive=True)
        xm = "period_label"
    elif time_grain == "Year":
        tr_m = fm.groupby("year", as_index=False).agg(new_m=("new_member_count", "sum"), closed_m=("closed_member_count", "sum"))
        tr_m["year"] = tr_m["year"].astype(str)
        xm = "year"
    else:
        tr_m, xm = mm, "month_label"

    #Membuat barchart
    fig3 = go.Figure()
    fig3.add_trace(go.Bar(x=tr_m[xm], y=tr_m["new_m"], name="New Members", marker_color=PALETTE["sage"]))
    fig3.add_trace(go.Bar(x=tr_m[xm], y=tr_m["closed_m"], name="Closed", marker_color=PALETTE["coral"]))
    fig3.update_layout(barmode="group")
    st.plotly_chart(style_chart(fig3, f"New Members vs End Memberships ({time_grain})", 215), use_container_width=True)