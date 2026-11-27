"""Halaman Pencapaian CLO per Kursus."""
import streamlit as st
import pandas as pd
import plotly.express as px
from utils.calculations import compute_clo_attainment
from utils.charts import chart_clo_per_kursus, WARNA_HIJAU, WARNA_MERAH


def render(sheets: dict, info: dict, threshold: float):
    st.markdown("## 📘 Pencapaian CLO per Kursus")

    clo_df = compute_clo_attainment(sheets, threshold)

    if clo_df.empty:
        st.warning(
            "⚠️ Tiada data markah ditemui. Sila pastikan sheet **Markah_Pelajar** "
            "dalam fail Excel telah diisi dengan data yang betul."
        )
        _show_demo(threshold)
        return

    # Filter kursus
    kursus_list = ["Semua Kursus"] + sorted(clo_df["Kod_Kursus"].unique().tolist())
    selected = st.selectbox("🔍 Pilih Kursus:", kursus_list)

    if selected != "Semua Kursus":
        clo_df_filtered = clo_df[clo_df["Kod_Kursus"] == selected]
    else:
        clo_df_filtered = clo_df

    # Chart
    st.plotly_chart(chart_clo_per_kursus(clo_df_filtered, threshold), use_container_width=True)

    st.divider()

    # Jadual detail
    st.markdown("### 📋 Jadual Pencapaian CLO")

    def highlight_status(row):
        color = "#E8F5E9" if row["Attainment_Pct"] >= threshold else "#FFEBEE"
        return [f"background-color: {color}"] * len(row)

    display_df = clo_df_filtered[["Kod_Kursus", "CLO", "Attainment_Pct", "Bilangan_Lulus", "Jumlah_Pelajar", "Status"]].copy()
    display_df.columns = ["Kod Kursus", "CLO", "Pencapaian (%)", "Bilangan Lulus", "Jumlah Pelajar", "Status"]
    display_df["Pencapaian (%)"] = display_df["Pencapaian (%)"].map(lambda x: f"{x:.1f}%")

    st.dataframe(
        display_df.style.apply(highlight_status, axis=1),
        use_container_width=True, hide_index=True
    )

    # Ringkasan
    st.divider()
    total = len(clo_df_filtered)
    capai = len(clo_df_filtered[clo_df_filtered["Attainment_Pct"] >= threshold])
    col1, col2, col3 = st.columns(3)
    col1.metric("Jumlah CLO", total)
    col2.metric("CLO Dicapai", capai, delta=f"{capai/total*100:.0f}%" if total > 0 else "0%")
    col3.metric("CLO Tidak Capai", total - capai, delta_color="inverse")


def _show_demo(threshold: float):
    """Papar data demo apabila tiada data Excel."""
    st.info("📊 Paparan di bawah menggunakan **data demonstrasi**.")
    demo = pd.DataFrame([
        {"Kod_Kursus": "DIT1013", "CLO": "CLO1", "Attainment_Pct": 72.0, "Bilangan_Lulus": 18, "Jumlah_Pelajar": 25, "Status": "✅ Capai"},
        {"Kod_Kursus": "DIT1013", "CLO": "CLO2", "Attainment_Pct": 56.0, "Bilangan_Lulus": 14, "Jumlah_Pelajar": 25, "Status": "❌ Tidak Capai"},
        {"Kod_Kursus": "DIT1013", "CLO": "CLO3", "Attainment_Pct": 68.0, "Bilangan_Lulus": 17, "Jumlah_Pelajar": 25, "Status": "✅ Capai"},
        {"Kod_Kursus": "DIT2013", "CLO": "CLO1", "Attainment_Pct": 80.0, "Bilangan_Lulus": 20, "Jumlah_Pelajar": 25, "Status": "✅ Capai"},
        {"Kod_Kursus": "DIT2013", "CLO": "CLO2", "Attainment_Pct": 48.0, "Bilangan_Lulus": 12, "Jumlah_Pelajar": 25, "Status": "❌ Tidak Capai"},
    ])
    st.plotly_chart(chart_clo_per_kursus(demo, threshold), use_container_width=True)
