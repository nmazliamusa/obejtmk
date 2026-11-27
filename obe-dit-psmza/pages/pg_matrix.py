"""Halaman Matriks CO-PO."""
import streamlit as st
import pandas as pd
from utils.charts import chart_co_po_heatmap


def render(sheets: dict, info: dict, threshold: float):
    st.markdown("## 🔗 Matriks CO-PO")
    st.markdown(
        "Peta hubungan antara **Course Outcomes (CO)** dengan **Programme Outcomes (PO)**. "
        "Skala: **1** = Hubungan Rendah, **2** = Sederhana, **3** = Tinggi."
    )

    st.plotly_chart(chart_co_po_heatmap(sheets), use_container_width=True)
    st.divider()

    po_df = sheets.get("Program_Outcomes", pd.DataFrame())
    if not po_df.empty:
        st.markdown("### 📋 Senarai Program Outcomes (PO)")
        st.dataframe(po_df, use_container_width=True, hide_index=True)

    matrix_df = sheets.get("CO_PO_Matrix", pd.DataFrame())
    if not matrix_df.empty:
        st.markdown("### 📋 Data Matriks CO-PO")
        po_cols = [c for c in matrix_df.columns if str(c).upper().startswith("PO")]
        co_col = matrix_df.columns[0] if len(matrix_df.columns) > 0 else "CO"
        desc_col = matrix_df.columns[1] if len(matrix_df.columns) > 1 else None

        def color_matrix(val):
            try:
                v = int(float(val))
                if v == 3:
                    return "background-color: #1565C0; color: white"
                elif v == 2:
                    return "background-color: #42A5F5; color: white"
                elif v == 1:
                    return "background-color: #BBDEFB"
                else:
                    return ""
            except (ValueError, TypeError):
                return ""

        display_cols = [co_col] + ([desc_col] if desc_col else []) + po_cols
        display_df = matrix_df[[c for c in display_cols if c in matrix_df.columns]]
        st.dataframe(
            display_df.style.applymap(color_matrix, subset=po_cols),
            use_container_width=True, hide_index=True
        )
    else:
        st.info("ℹ️ Sila kemaskini sheet **CO_PO_Matrix** dalam fail Excel dan muat naik semula.")

    with st.expander("📖 Panduan Mengisi Matriks CO-PO"):
        st.markdown("""
**Cara Mengisi:**
- **1 (Rendah)**: CO ada hubungan kecil dengan PO
- **2 (Sederhana)**: CO menyumbang secara sederhana kepada PO
- **3 (Tinggi)**: CO menyumbang secara langsung dan kuat kepada PO
- **Kosong/0**: Tiada hubungan

**Panduan Am:**
- Setiap CO hendaklah dipetakan kepada sekurang-kurangnya **1 PO**
- Setiap PO hendaklah disokong oleh sekurang-kurangnya **2 CO**
        """)
