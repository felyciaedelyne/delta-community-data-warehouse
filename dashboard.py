import streamlit as st
from config import inject_styles
from data_load import load_dw
from components.sidebar import render_sidebar
from components.filters import render_header, render_filters_and_slice
from views.overview import render_overview
from views.membership import render_membership
from views.deposit import render_deposit
from views.lending import render_lending
from views.cross_subject import render_cross_subject

#Konfigurasi halaman
st.set_page_config(
    page_title="Delta Community CU | Executive BI Dashboard",
    page_icon="",
    layout="wide",
    initial_sidebar_state="expanded")

#Menerapkan design dashboard
inject_styles()

#Memuat data dari DW
dim_date, dim_branch, dim_product, dim_member, fm_all, fd_all, fl_all, dim_account = load_dw()

#Menampilkan navigasi dan header
page, selected_nav = render_sidebar()
render_header(selected_nav, page)
ctx = render_filters_and_slice(dim_date, dim_branch, dim_product, dim_member, fm_all, fd_all, fl_all)

#Menentukan halaman yang ditampilkan
if page == "Overview":
    render_overview(ctx, fm_all)
elif page == "Membership":
    render_membership(ctx)
elif page == "Deposit":
    render_deposit(ctx)
elif page == "Business Lending":
    render_lending(ctx)
elif page == "Cross-Subject":
    render_cross_subject(ctx)