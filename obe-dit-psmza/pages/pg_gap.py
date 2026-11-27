"""Halaman Gap Analysis & Cadangan CI."""
import streamlit as st
import pandas as pd
from utils.calculations import compute_clo_attainment, compute_po_attainment, get_gap_analysis


def render(sheets: dict, info: dict, threshold: float):
    st.markdown("## ⚠️ Analisis Jurang (Gap Analysis)")
    st.markdown(
        "Panel ini menunjukkan **CLO dan PO yang tidak mencapai threshold** "
        f"yang ditetapkan iaitu **{threshold}%**."
    )

    clo_df = compute_clo_attainment(sheets, threshold)
    po_df = compute_po_attainment(sheets, clo_df, threshold)
    gap = get_gap_analysis(po_df, clo_df, threshold)

    # PO Gap
    st.markdown("### 🔴 Program Outcomes (PO) yang Tidak Dicapai")
    po_gagal = gap.get("po_gagal", pd.DataFrame())
    if po_gagal is not None and not po_gagal.empty:
        for _, row in po_gagal.iterrows():
            jurang = threshold - row["Attainment_Pct"]
            st.error(
                f"**{row['PO']} - {row['PO_Nama']}** | "
                f"Pencapaian: **{row['Attainment_Pct']:.1f}%** | "
                f"Jurang: **{jurang:.1f}%**"
            )
    else:
        st.success("✅ Semua PO telah mencapai threshold!")

    st.divider()

    # CLO Gap
    st.markdown("### 🟡 CLO yang Tidak Dicapai (per Kursus)")
    kursus_gagal = gap.get("kursus_gagal", pd.DataFrame())
    if kursus_gagal is not None and not kursus_gagal.empty:
        kursus_list = kursus_gagal["Kod_Kursus"].unique().tolist()
        for kursus in kursus_list:
            subset = kursus_gagal[kursus_gagal["Kod_Kursus"] == kursus]
            with st.expander(f"📌 {kursus} — {len(subset)} CLO tidak dicapai"):
                for _, row in subset.iterrows():
                    jurang = threshold - row["Attainment_Pct"]
                    st.warning(
                        f"**{row['CLO']}**: {row['Attainment_Pct']:.1f}% "
                        f"(Jurang: {jurang:.1f}% | "
                        f"{row['Bilangan_Lulus']}/{row['Jumlah_Pelajar']} pelajar lulus)"
                    )
    else:
        st.success("✅ Semua CLO telah mencapai threshold!")

    st.divider()

    # Cadangan tindakan
    st.markdown("### 💡 Cadangan Tindakan Penambahbaikan")
    cadangan = {
        "Kaedah Pengajaran": "Semak semula strategi PdP — gunakan pendekatan lebih interaktif (flipped classroom, PBL)",
        "Bahan Pengajaran": "Kemaskini nota, tambah contoh praktikal dan latihan tambahan",
        "Penilaian": "Semak semula instrumen penilaian — pastikan alignment dengan CLO yang lemah",
        "Sokongan Pelajar": "Adakan sesi tutoran/remedi untuk pelajar yang memerlukan bantuan",
        "Semak CO-PO Mapping": "Pastikan pemetaan CO-PO masih relevan dan selaras dengan keperluan industri",
    }
    for tindakan, hurai in cadangan.items():
        st.info(f"**{tindakan}**: {hurai}")
