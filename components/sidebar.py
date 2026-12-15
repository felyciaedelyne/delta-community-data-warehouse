import streamlit as st
from config import NAV_MAP
from components.ui import get_logo_html

#Menampilkan menu sidebar
def render_sidebar():
    #Tampilan awal akan dimulai dari overview
    if "page" not in st.session_state:
        st.session_state.page = "Overview"
    #Membuat sidebar
    with st.sidebar:
        st.markdown(f"""
        <div style="display:flex;align-items:center;gap:10px;padding-bottom:10px;border-bottom:1px solid #E2E8F0;margin-bottom:12px;">
            {get_logo_html(36)}
            <div>
                <div style="font-size:25px;font-weight:800;color:#1B2A4A;line-height:1.15;">Delta Community</div>
                <div style="font-size:18px;color:#1E4DB7;font-weight:700;">Credit Union BI</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        #Membuat tombol navigasi
        for label, target in NAV_MAP.items():
            is_active = st.session_state.page == target
            if st.button(label, key=f"nav_{target}", use_container_width=True, type="primary" if is_active else "secondary"):
                st.session_state.page = target
                st.rerun()

    #Mengembalikan halaman aktif sesuai menu yang dipilih
    page = st.session_state.page
    selected_nav = [k for k, v in NAV_MAP.items() if v == page][0]
    return page, selected_nav