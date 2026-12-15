import streamlit as st
from config import OLAP_MAP
from components.ui import get_logo_html


def reset_filters():
    st.session_state["f_grain"] = "Month"
    st.session_state["f_period"] = "All Years"
    st.session_state["f_reg"] = "All Regions"
    st.session_state["f_br"] = "All Branches"
    st.session_state["f_cat"] = "All Categories"
    st.session_state["f_age"] = "All Ages"


def render_header(selected_nav, page):
    st.markdown(f"""
    <div class="top-bar">
        <div style="display:flex;align-items:center;gap:10px;">
            {get_logo_html(32)}
            <div>
                <div class="top-title">Delta Community Credit Union — {selected_nav}</div>
                <div class="top-sub">Single View of Member | Executive BI Dashboard</div>
            </div>
        </div>
        <div class="olap-pill">{OLAP_MAP[page]}</div>
    </div>
    """, unsafe_allow_html=True)


def render_filters_and_slice(dim_date, dim_branch, dim_product, dim_member, fm_all, fd_all, fl_all):
    f1, f2, f3, f4, f5, f6, f7 = st.columns([0.85, 1.05, 1.0, 1.15, 1.1, 0.85, 0.65])
    with f1:
        time_grain = st.selectbox("Granularitas", ["Month", "Week", "Year"], index=0, key="f_grain")
    with f2:
        if time_grain == "Week":
            months_opt = dim_date["month_label"].tolist()
            if st.session_state.get("f_period") not in months_opt:
                st.session_state["f_period"] = months_opt[-1]
            sel_period = st.selectbox("Bulan (W1–W4)", months_opt, key="f_period")
        else:
            years_opt = ["All Years"] + [str(y) for y in sorted(dim_date["year"].unique())]
            if st.session_state.get("f_period") not in years_opt:
                st.session_state["f_period"] = "All Years"
            sel_period = st.selectbox("Tahun", years_opt, key="f_period")
    with f3:
        sel_reg = st.selectbox("Region", ["All Regions"] + sorted(dim_branch["region"].unique().tolist()), index=0, key="f_reg")
    with f4:
        br_pool = dim_branch if sel_reg == "All Regions" else dim_branch[dim_branch["region"] == sel_reg]
        br_opt = ["All Branches"] + sorted(br_pool["branch_name"].unique().tolist())
        if st.session_state.get("f_br") not in br_opt:
            st.session_state["f_br"] = "All Branches"
        sel_br = st.selectbox("Cabang", br_opt, key="f_br")
    with f5:
        sel_cat = st.selectbox("Kategori", ["All Categories"] + sorted(dim_product["product_category"].unique().tolist()), index=0, key="f_cat")
    with f6:
        sel_age = st.selectbox("Age Band", ["All Ages"] + sorted(dim_member["age_band"].unique().tolist()), index=0, key="f_age")
    with f7:
        st.button("Reset", on_click=reset_filters, use_container_width=True)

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

    return {
        "time_grain": time_grain,
        "sel_period": sel_period,
        "dk_hi": dk_hi,
        "end_m_label": end_m_label,
        "prev_dk": prev_dk,
        "branches_sel": branches_sel,
        "ages_sel": ages_sel,
        "fm": fm,
        "fd": fd,
        "fl": fl,
    }