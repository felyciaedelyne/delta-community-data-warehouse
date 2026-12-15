import os
import base64
import streamlit as st
from config import PALETTE

#Menampilkan logo dashboard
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

#Membuat KPI card
def kpi_card(label, value, sub="", accent=PALETTE["teal"], sub_color=PALETTE["navy"]):
    st.markdown(f"""
    <div class="kpi-card" style="border-top-color:{accent};">
        <div class="kpi-lbl">{label}</div>
        <div class="kpi-val">{value}</div>
        <div class="kpi-sub" style="color:{sub_color};">{sub}</div>
    </div>
    """, unsafe_allow_html=True)

#Mengatur tampilan grafik dalam dashboard
def style_chart(fig, title, height=225, show_legend=True):
    fig.update_layout(
        title=dict(
            text=title,
            font=dict(size=20, color=PALETTE["navy"]),
            x=0.5,
            xanchor="center",
            y=0.95,
        ),
        height=height,
        margin=dict(l=12, r=12, t=38, b=58 if show_legend else 24),
        plot_bgcolor="white",
        paper_bgcolor="white",
        font=dict(size=10, color=PALETTE["text"]),
        xaxis_title=None,
        yaxis_title=None,
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="top",
            y=-0.28,
            xanchor="center",
            x=0.5,
            font=dict(size=9),
            title_text="",
        ),
    )
    fig.update_xaxes(showgrid=False, linecolor=PALETTE["border"], automargin=True)
    fig.update_yaxes(gridcolor="#F1F5F9", zerolinecolor=PALETTE["border"], automargin=True)
    return fig