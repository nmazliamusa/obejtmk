"""Halaman Utama - Ringkasan Dashboard OBE."""
import streamlit as st
import pandas as pd
from utils.calculations import compute_overall_summary, compute_po_attainment, compute_clo_attainment
from utils.charts import chart_gauge_overall, chart_po_bar, chart_trend_po


def render(sheets: dict, info: dict, threshold: float):
    st.markdown("## 🏠 Ringkasan Program OBE")

    # Maklumat program
    col1, col2, col3 = st.columns(3)
    with col1:
        st.info(f"**Program:** {info.get('Nama Program', 'Diploma Teknologi Maklumat')}")
    with col2:
        st.info(f"**Kod Program:** {info.get('Kod Program', 'DIT')}")
    with col3:
        st.info(f"**Sesi:** {info.get('Sesi Akademik', '-')}  |  **Sem:** {info.get('Semester', '-')}")

    st.divider()

    # Kira data
    clo_df = compute_clo_attainment(sheets, threshold)
    po_df = compute_po_attainment(sheets, clo_df, threshold)
    summary = compute_overall_summary(po_df, clo_df, threshold)

    # KPI Cards
    st.markdown("### 📊 Petunjuk Prestasi Utama (KPI)")
    k1, k2, k3, k4, k5 = st.columns(5)

    with k1:
        st.metric("Jumlah PO", summary["total_po"])
    with k2:
        delta_po = summary["capai_po"] - summary["total_po"]
        st.metric(
            "PO Dicapai", f"{summary['capai_po']}/{summary['total_po']}",
            delta=f"{summary['capai_po']/summary['total_po']*100:.0f}%",
            delta_color="normal"
        )
    with k3:
        st.metric("Purata PO Attainment", f"{summary['avg_po_attainment']}%")
    with k4:
        st.metric("Jumlah Kursus", summary["total_kursus"])
    with k5:
        st.metric(
            "CLO Dicapai", f"{summary['capai_clo']}/{summary['total_clo']}",
            delta=f"{summary['pct_capai_clo']}%",
            delta_color="normal"
        )

    st.divider()

    # Gauge + Bar PO
    col_g, col_b = st.columns([1, 2])
    with col_g:
        st.plotly_chart(chart_gauge_overall(summary["avg_po_attainment"], threshold), use_container_width=True)
    with col_b:
        st.plotly_chart(chart_po_bar(po_df, threshold), use_container_width=True)

    st.divider()

    # Trend PO
    st.markdown("### 📈 Trend Pencapaian PO")
    st.caption("⚠️ Data trend adalah demonstrasi — akan dikemaskini apabila data sebenar dimuatkan.")
    st.plotly_chart(chart_trend_po(threshold), use_container_width=True)

    # Status ringkas
    st.divider()
    st.markdown("### 🔴 PO yang Perlu Perhatian")
    gagal = po_df[po_df["Attainment_Pct"] < threshold]
    if gagal.empty:
        st.success("✅ Semua Program Outcomes (PO) telah mencapai threshold yang ditetapkan!")
    else:
        for _, row in gagal.iterrows():
            gap = threshold - row["Attainment_Pct"]
            st.warning(
                f"**{row['PO']} - {row['PO_Nama']}**: "
                f"{row['Attainment_Pct']:.1f}% (Jurang: **{gap:.1f}%** di bawah threshold)"
            )
