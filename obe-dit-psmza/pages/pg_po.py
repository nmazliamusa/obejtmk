"""Halaman PO Attainment Keseluruhan."""
import streamlit as st
import pandas as pd
from utils.calculations import compute_po_attainment, compute_clo_attainment
from utils.charts import chart_po_radar, chart_po_bar


def render(sheets: dict, info: dict, threshold: float):
    st.markdown("## 🎯 Pencapaian Program Outcomes (PO)")

    clo_df = compute_clo_attainment(sheets, threshold)
    po_df = compute_po_attainment(sheets, clo_df, threshold)

    # Dua chart: radar + bar
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(chart_po_radar(po_df, threshold), use_container_width=True)
    with col2:
        st.plotly_chart(chart_po_bar(po_df, threshold), use_container_width=True)

    st.divider()

    # Jadual PO Attainment
    st.markdown("### 📋 Jadual Pencapaian PO")

    def highlight_row(row):
        color = "#E8F5E9" if row["Pencapaian (%)"] >= threshold else "#FFEBEE"
        return [f"background-color: {color}"] * len(row)

    display_df = po_df.copy()
    display_df["Jurang (%)"] = display_df["Attainment_Pct"].apply(
        lambda x: f"+{x - threshold:.1f}%" if x >= threshold else f"{x - threshold:.1f}%"
    )
    display_df = display_df.rename(columns={
        "PO": "Kod PO", "PO_Nama": "Nama PO",
        "Attainment_Pct": "Pencapaian (%)", "Status": "Status"
    })
    display_df["Pencapaian (%)"] = display_df["Pencapaian (%)"].map(lambda x: f"{x:.1f}%")

    show_cols = ["Kod PO", "Nama PO", "Pencapaian (%)", "Jurang (%)", "Status"]
    st.dataframe(
        display_df[show_cols].style.apply(highlight_row, axis=1),
        use_container_width=True, hide_index=True
    )

    st.divider()

    # Interpretasi
    capai = po_df[po_df["Attainment_Pct"] >= threshold]
    gagal = po_df[po_df["Attainment_Pct"] < threshold]
    pct = len(capai) / len(po_df) * 100 if len(po_df) > 0 else 0

    st.markdown("### 📝 Interpretasi Pencapaian")
    if pct == 100:
        st.success(f"🏆 **Cemerlang!** Semua {len(po_df)} PO telah mencapai threshold {threshold}%.")
    elif pct >= 70:
        st.info(f"✅ **Baik.** {len(capai)} daripada {len(po_df)} PO ({pct:.0f}%) telah dicapai.")
    else:
        st.warning(
            f"⚠️ **Perlu Penambahbaikan.** Hanya {len(capai)} daripada {len(po_df)} PO ({pct:.0f}%) dicapai. "
            f"{len(gagal)} PO memerlukan tindakan CI segera."
        )
