import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st
from config import PALETTE
from components.ui import kpi_card, style_chart
from data_load import expand_to_weekly

#Mengambil data 
def render_cross_subject(ctx):
    fm, fd, fl = ctx["fm"], ctx["fd"], ctx["fl"]
    time_grain = ctx["time_grain"]

    #Menghitung indikator analisis
    dep_m = fd.groupby("month_label", as_index=False)["deposit_balance_eom"].sum()
    lnd_m = fl.groupby("month_label", as_index=False)["loan_balance_eom"].sum()
    act_m = fm.groupby("month_label", as_index=False)["active_member_count"].sum()
    both_rows = [
        {
            "month_label": ml,
            "both_cnt": len(
                set(fd.loc[fd["month_label"] == ml, "member_id"])
                & set(fl.loc[(fl["month_label"] == ml) & (fl["loan_balance_eom"] > 0), "member_id"])
            ),
        }
        for ml in sorted(fm["month_label"].unique())
    ]

    #Melakukan penggabungan data
    cs = (
        dep_m.merge(lnd_m, on="month_label", how="left")
        .merge(act_m, on="month_label", how="left")
        .merge(pd.DataFrame(both_rows), on="month_label", how="left")
        .fillna(0)
        .sort_values("month_label")
    )

    #Menghitung 2 indikator utama
    cs["ldr"] = 100.0 * cs["loan_balance_eom"] / cs["deposit_balance_eom"].replace(0, np.nan)
    cs["both_pct"] = 100.0 * cs["both_cnt"] / cs["active_member_count"].replace(0, np.nan)

    #Menampilkan KPI
    k1, k2 = st.columns(2)
    with k1: kpi_card("Loan-to-Deposit Ratio (LDR)", f"{(cs['ldr'].iloc[-1] if len(cs) else 0):.2f}%", "Business Lending ÷ Deposit", PALETTE["sage"])
    with k2: kpi_card("Share of Members with Both Products", f"{(cs['both_pct'].iloc[-1] if len(cs) else 0):.2f}%", "Among 3 Stars (Deposit + Lending)", PALETTE["teal"])

    if time_grain == "Week":
        cs_plot = expand_to_weekly(cs[["month_label", "ldr", "both_pct"]], ["ldr", "both_pct"], is_additive=False)
        xc = "period_label"
    elif time_grain == "Year":
        cs_plot = cs.assign(year=cs["month_label"].str[:4]).groupby("year", as_index=False)[["ldr", "both_pct"]].mean()
        xc = "year"
    else:
        cs_plot, xc = cs, "month_label"

    c1, c2 = st.columns(2)
    with c1:
        fig1 = px.line(cs_plot, x=xc, y="ldr", markers=True, color_discrete_sequence=[PALETTE["teal"]])
        st.plotly_chart(style_chart(fig1, f"Loan-to-Deposit Ratio (%) - {time_grain}", 380, show_legend=False), use_container_width=True)
    with c2:
        fig2 = px.line(cs_plot, x=xc, y="both_pct", markers=True, color_discrete_sequence=[PALETTE["sage"]])
        st.plotly_chart(style_chart(fig2, f"Share of Members with Both Products (%) - {time_grain}", 380, show_legend=False), use_container_width=True)