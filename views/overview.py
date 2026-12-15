import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from config import PALETTE, CHART_SEQ
from components.ui import kpi_card, style_chart
from data_load import expand_to_weekly

#Mengambil data
def render_overview(ctx, fm_all):
    fm, fd, fl = ctx["fm"], ctx["fd"], ctx["fl"]
    dk_hi, prev_dk, end_m_label = ctx["dk_hi"], ctx["prev_dk"], ctx["end_m_label"]
    time_grain = ctx["time_grain"]

    #Menentukan data periode terakhir
    fm_l = fm[fm["date_key"] == dk_hi]
    fm_p = fm_all[(fm_all["date_key"] == prev_dk) & (fm_all["branch_name"].isin(ctx["branches_sel"])) & (fm_all["age_band"].isin(ctx["ages_sel"]))]
    fd_l = fd[fd["date_key"] == dk_hi]
    fl_l = fl[fl["date_key"] == dk_hi]

    #Menghitung indikator yang ditampilkan di dashboard
    act_m = int(fm_l["active_member_count"].sum()) or 1
    prev_act = int(fm_p["active_member_count"].sum()) or 1
    attr_r = 100.0 * int(fm_l["closed_member_count"].sum()) / prev_act
    tot_dep = float(fd_l["deposit_balance_eom"].sum())
    out_l = float(fl_l["loan_balance_eom"].sum())
    del_r = (100.0 * fl_l["delinquent_balance_eom"].sum() / out_l) if out_l else 0.0
    ldr = (100.0 * out_l / tot_dep) if tot_dep else 0.0
    both_s = 100.0 * len(set(fd_l["member_id"]) & set(fl_l.loc[fl_l["loan_balance_eom"] > 0, "member_id"])) / act_m

    #Menampilkan KPI
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1: kpi_card("Active Members", f"{act_m:,}", f"\n", PALETTE["sage"])
    with k2: kpi_card("Total Deposit", f"${tot_dep/1e6:,.2f}M", f"Avg ${tot_dep/act_m:,.0f}/member", PALETTE["teal"])
    with k3: kpi_card("Outstanding Loans", f"${out_l/1e6:,.2f}M", f"\n", PALETTE["sage"])
    with k4: kpi_card("Loan-to-Deposit", f"{ldr:.2f}%", f"\n", PALETTE["teal"])
    with k5: kpi_card("Both Products", f"{both_s:.2f}%", "Deposit + Lending", PALETTE["sage"])

    g_col = "month_label" if time_grain in ("Week", "Month") else "year"
    d_tr = fd.groupby(g_col, as_index=False)["deposit_balance_eom"].sum().assign(dep_m=lambda x: x["deposit_balance_eom"] / 1e6)
    l_tr = fl.groupby(g_col, as_index=False)["loan_balance_eom"].sum().assign(lnd_m=lambda x: x["loan_balance_eom"] / 1e6)
    tr = d_tr.merge(l_tr, on=g_col, how="left").fillna(0)
    if time_grain == "Week":
        tr = expand_to_weekly(tr, ["dep_m", "lnd_m"], is_additive=False)
        x_c = "period_label"
    else:
        tr[g_col] = tr[g_col].astype(str)
        x_c = g_col

    c1, c2 = st.columns([1.9, 1])
    with c1:
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(x=tr[x_c], y=tr["dep_m"], name="Deposit ($M)", fill="tozeroy", line=dict(color=PALETTE["teal"], width=2)))
        fig1.add_trace(go.Scatter(x=tr[x_c], y=tr["lnd_m"], name="Loan ($M)", yaxis="y2", line=dict(color=PALETTE["sage"], width=2)))
        fig1.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False))
        st.plotly_chart(style_chart(fig1, f"Deposit vs Lend Trend ($M) - {time_grain}", 225), use_container_width=True)
    with c2:
        reg_d = fd_l.groupby("region", as_index=False)["deposit_balance_eom"].sum()
        fig2 = px.pie(reg_d, names="region", values="deposit_balance_eom", hole=0.58, color_discrete_sequence=CHART_SEQ)
        fig2.update_traces(textposition="inside", textinfo="percent")
        st.plotly_chart(style_chart(fig2, f"Deposit per Region", 225), use_container_width=True)

    c3, c4 = st.columns(2)
    with c3:
        age_d = fm.groupby("age_band", as_index=False).agg(c=("closed_member_count", "sum"), a=("active_member_count", "sum"))
        age_d["pct"] = 100.0 * age_d["c"] / age_d["a"].replace(0, np.nan)
        fig3 = px.bar(age_d, x="age_band", y="pct", text_auto=".2f", color_discrete_sequence=[PALETTE["coral"]])
        st.plotly_chart(style_chart(fig3, "Member Attrition (%) by Age Band", 215, show_legend=False), use_container_width=True)
    with c4:
        prod_d = fd_l.groupby("product_name", as_index=False)["deposit_balance_eom"].sum().assign(bal_m=lambda x: x["deposit_balance_eom"] / 1e6)
        fig4 = px.bar(prod_d.sort_values("bal_m"), y="product_name", x="bal_m", orientation="h", text_auto=".1f", color_discrete_sequence=[PALETTE["navy"]])
        st.plotly_chart(style_chart(fig4, f"Total Deposit by Product ($M)", 215, show_legend=False), use_container_width=True)