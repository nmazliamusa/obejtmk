"""
Dashboard OBE - Diploma Teknologi Maklumat (DIT)
Jabatan Teknologi Maklumat & Komunikasi (JTMK)
Politeknik Sultan Mizan Zainal Abidin (PSMZA)
"""
import streamlit as st
import pandas as pd
import sys
import os

# Pastikan path utils tersedia
sys.path.insert(0, os.path.dirname(__file__))

from utils.calculations import load_excel_data, get_program_info
from pages import pg_ringkasan, pg_clo, pg_matrix, pg_po, pg_gap, pg_ci, pg_eksport

# ─── Konfigurasi halaman ───────────────────────────────────────────────────────
st.set_page_config(
    page_title="Dashboard OBE DIT | JTMK PSMZA",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ─── CSS tersuai ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
    /* Header utama */
    .main-header {
        background: linear-gradient(135deg, #1F4E79, #2E75B6);
        color: white;
        padding: 1.2rem 2rem;
        border-radius: 10px;
        margin-bottom: 1rem;
        text-align: center;
    }
    .main-header h1 { margin: 0; font-size: 1.6rem; }
    .main-header p { margin: 0.3rem 0 0; font-size: 0.9rem; opacity: 0.85; }

    /* Sidebar */
    [data-testid="stSidebar"] {
        background-color: #F0F4F8;
    }

    /* Metric cards */
    [data-testid="metric-container"] {
        background-color: #F7F9FB;
        border: 1px solid #D0E4F5;
        border-radius: 8px;
        padding: 0.5rem;
    }

    /* Divider */
    hr { border-color: #D0E4F5; }

    /* Tambah sedikit ruang di bawah */
    .block-container { padding-bottom: 2rem; }
</style>
""", unsafe_allow_html=True)

# ─── Header utama ─────────────────────────────────────────────────────────────
st.markdown("""
<div class="main-header">
    <h1>🎓 Dashboard OBE | Diploma Teknologi Maklumat (DIT)</h1>
    <p>Jabatan Teknologi Maklumat & Komunikasi (JTMK) &nbsp;|&nbsp; PSMZA &nbsp;|&nbsp; JPPKK</p>
</div>
""", unsafe_allow_html=True)

# ─── Sidebar: Muat naik data & tetapan ────────────────────────────────────────
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/5/5b/Logo_PSMZA.png/120px-Logo_PSMZA.png",
             use_container_width=False, width=80) if False else None  # logo placeholder

    st.markdown("## ⚙️ Tetapan Dashboard")
    st.markdown("---")

    # Muat naik fail Excel
    st.markdown("### 📂 Muat Naik Data Excel")
    uploaded_file = st.file_uploader(
        "Pilih fail Excel OBE (.xlsx)",
        type=["xlsx"],
        help="Gunakan template yang disediakan: OBE_DIT_PSMZA_Template.xlsx"
    )

    st.markdown("---")

    # Threshold
    st.markdown("### 🎯 Threshold Pencapaian")
    threshold = st.slider(
        "Threshold (%)", min_value=40, max_value=80, value=60, step=5,
        help="Tahap minimum pencapaian CLO/CO/PO yang diterima"
    )

    st.markdown("---")
    st.markdown("### 📥 Template Excel")
    st.markdown(
        "Muat turun template Excel untuk input data OBE:"
    )
    if st.button("📋 Jana Template Excel", use_container_width=True):
        try:
            import subprocess
            subprocess.run(["python", "create_template.py"], check=True, cwd=os.path.dirname(__file__))
            with open(os.path.join(os.path.dirname(__file__), "data", "OBE_DIT_PSMZA_Template.xlsx"), "rb") as f:
                st.download_button(
                    "⬇️ Muat Turun Template",
                    f.read(),
                    "OBE_DIT_PSMZA_Template.xlsx",
                    "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )
        except Exception as e:
            st.error(f"Ralat: {e}")

    st.markdown("---")
    st.caption("**Dibina oleh:** Penyelaras OBE JTMK PSMZA")
    st.caption("**Versi:** 1.0.0")

# ─── Muatkan data ─────────────────────────────────────────────────────────────
sheets = {}
info = {}

if uploaded_file is not None:
    try:
        sheets = load_excel_data(uploaded_file)
        info = get_program_info(sheets)
        st.sidebar.success(f"✅ Fail dimuat: **{uploaded_file.name}**")
    except Exception as e:
        st.sidebar.error(f"❌ Ralat membaca fail: {e}")
        sheets = {}
        info = {}
else:
    st.sidebar.info("ℹ️ Tiada fail dimuat. Paparan menggunakan **data demonstrasi**.")
    info = {
        "Nama Program": "Diploma Teknologi Maklumat",
        "Kod Program": "DIT",
        "Jabatan": "Jabatan Teknologi Maklumat & Komunikasi (JTMK)",
        "Institusi": "Politeknik Sultan Mizan Zainal Abidin (PSMZA)",
        "Sesi Akademik": "2024/2025",
        "Semester": "1",
    }

# ─── Navigasi halaman ─────────────────────────────────────────────────────────
st.sidebar.markdown("---")
st.sidebar.markdown("### 🗂️ Navigasi")

PAGES = {
    "🏠 Ringkasan Program": pg_ringkasan,
    "📘 Pencapaian CLO": pg_clo,
    "🔗 Matriks CO-PO": pg_matrix,
    "🎯 PO Attainment": pg_po,
    "⚠️ Gap Analysis": pg_gap,
    "🔄 Rekod CI": pg_ci,
    "📄 Eksport Laporan": pg_eksport,
}

selected_page = st.sidebar.radio(
    "Pilih Halaman:", list(PAGES.keys()), label_visibility="collapsed"
)

# ─── Render halaman yang dipilih ──────────────────────────────────────────────
PAGES[selected_page].render(sheets, info, float(threshold))

# ─── Footer ───────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center; color:#888; font-size:0.8rem;'>"
    "Dashboard OBE DIT &nbsp;|&nbsp; JTMK PSMZA JPPKK &nbsp;|&nbsp; "
    "Dibangunkan menggunakan Python + Streamlit"
    "</div>",
    unsafe_allow_html=True
)
