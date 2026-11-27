"""Halaman Rekod Continuous Improvement (CI)."""
import streamlit as st
import pandas as pd
from datetime import date


def render(sheets: dict, info: dict, threshold: float):
    st.markdown("## 🔄 Rekod Continuous Improvement (CI)")
    st.markdown(
        "Rekodkan dan pantau tindakan penambahbaikan berdasarkan analisis OBE. "
        "Data disimpan dalam sheet **CI_Records** pada fail Excel."
    )

    ci_df = sheets.get("CI_Records", pd.DataFrame())

    # Papar rekod sedia ada
    if not ci_df.empty and len(ci_df.dropna(how="all")) > 0:
        ci_df = ci_df.dropna(how="all")
        st.markdown("### 📋 Rekod CI Semasa")

        def style_status(val):
            if str(val).lower() in ["selesai", "completed", "done"]:
                return "background-color: #E8F5E9; color: #2E7D32"
            elif str(val).lower() in ["dalam proses", "in progress", "sedang berjalan"]:
                return "background-color: #FFF8E1; color: #F57F17"
            elif str(val).lower() in ["belum mula", "pending", "belum"]:
                return "background-color: #FFEBEE; color: #C62828"
            return ""

        status_col = None
        for c in ci_df.columns:
            if "status" in str(c).lower():
                status_col = c
                break

        if status_col:
            st.dataframe(
                ci_df.style.applymap(style_status, subset=[status_col]),
                use_container_width=True, hide_index=True
            )
        else:
            st.dataframe(ci_df, use_container_width=True, hide_index=True)

        # Statistik CI
        st.divider()
        st.markdown("### 📊 Statistik Tindakan CI")
        total_ci = len(ci_df)
        col1, col2, col3 = st.columns(3)
        col1.metric("Jumlah Rekod CI", total_ci)

        if status_col:
            selesai = ci_df[ci_df[status_col].str.lower().isin(
                ["selesai", "completed", "done"]
            )]
            col2.metric("Selesai", len(selesai), delta=f"{len(selesai)/total_ci*100:.0f}%" if total_ci > 0 else "0%")
            col3.metric("Belum Selesai", total_ci - len(selesai))
    else:
        st.info(
            "ℹ️ Tiada rekod CI ditemui. "
            "Sila isi sheet **CI_Records** dalam fail Excel untuk memaparkan rekod di sini."
        )
        _show_demo_ci()

    st.divider()

    # Panduan
    with st.expander("📖 Panduan Merekod Tindakan CI"):
        st.markdown("""
**Langkah-langkah:**
1. Buka fail Excel OBE dan pergi ke sheet **CI_Records**
2. Isi maklumat berikut untuk setiap tindakan:
   - **Kursus**: Kod kursus yang berkaitan
   - **CO/PO Berkaitan**: CO atau PO yang perlu diperbaiki
   - **Isu Dikenal Pasti**: Huraikan masalah yang dikenal pasti
   - **Tindakan CI**: Langkah penambahbaikan yang diambil
   - **Penanggung Jawab**: Nama pensyarah/penyelaras
   - **Tarikh Sasaran**: Tarikh tindakan perlu diselesaikan
   - **Status**: Belum Mula / Dalam Proses / Selesai

**Status yang diterima:**
- `Selesai` / `Completed` / `Done`
- `Dalam Proses` / `In Progress`
- `Belum Mula` / `Pending`
        """)


def _show_demo_ci():
    """Papar rekod CI demonstrasi."""
    demo = pd.DataFrame([
        {"Kursus": "DIT1013", "CO/PO": "CO2 / PO2", "Isu": "CLO2 tidak capai threshold (56%)",
         "Tindakan": "Tambah latihan amali dan tutorial mingguan", "PJ": "Pensyarah A",
         "Sasaran": "2025-03-01", "Status": "Dalam Proses"},
        {"Kursus": "DIT2013", "CO/PO": "CO2 / PO3", "Isu": "CLO2 tidak capai threshold (48%)",
         "Tindakan": "Semak semula soalan penilaian dan kaedah PdP", "PJ": "Pensyarah B",
         "Sasaran": "2025-02-15", "Status": "Belum Mula"},
    ])
    st.caption("📌 Contoh rekod CI:")
    st.dataframe(demo, use_container_width=True, hide_index=True)
