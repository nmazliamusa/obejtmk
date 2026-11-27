"""Halaman Eksport Laporan."""
import streamlit as st
import pandas as pd
import io
from utils.calculations import (
    compute_clo_attainment, compute_po_attainment,
    compute_overall_summary, get_gap_analysis
)


def render(sheets: dict, info: dict, threshold: float):
    st.markdown("## 📄 Eksport Laporan OBE")
    st.markdown(
        "Muat turun laporan OBE dalam format **Excel** untuk tujuan penyemakan, "
        "audit, atau penyerahan kepada JPPKK."
    )

    clo_df = compute_clo_attainment(sheets, threshold)
    po_df = compute_po_attainment(sheets, clo_df, threshold)
    summary = compute_overall_summary(po_df, clo_df, threshold)

    # Pratonton ringkasan
    st.markdown("### 📊 Pratonton Laporan")
    col1, col2 = st.columns(2)
    with col1:
        st.markdown("**Maklumat Program:**")
        info_display = {
            "Nama Program": info.get("Nama Program", "Diploma Teknologi Maklumat"),
            "Kod Program": info.get("Kod Program", "DIT"),
            "Jabatan": info.get("Jabatan", "JTMK"),
            "Institusi": info.get("Institusi", "PSMZA"),
            "Sesi Akademik": info.get("Sesi Akademik", "-"),
            "Semester": info.get("Semester", "-"),
            "Threshold (%)": threshold,
        }
        st.table(pd.DataFrame(list(info_display.items()), columns=["Perkara", "Maklumat"]))

    with col2:
        st.markdown("**Ringkasan Pencapaian:**")
        summary_display = {
            "Jumlah PO": summary["total_po"],
            "PO Dicapai": f"{summary['capai_po']}/{summary['total_po']}",
            "Purata PO Attainment": f"{summary['avg_po_attainment']}%",
            "Jumlah Kursus": summary["total_kursus"],
            "CLO Dicapai": f"{summary['capai_clo']}/{summary['total_clo']}",
            "% CLO Dicapai": f"{summary['pct_capai_clo']}%",
        }
        st.table(pd.DataFrame(list(summary_display.items()), columns=["Perkara", "Nilai"]))

    st.divider()

    # Butang eksport
    st.markdown("### 💾 Muat Turun Laporan")

    if st.button("📥 Jana & Muat Turun Laporan Excel", type="primary", use_container_width=True):
        excel_bytes = _generate_excel_report(info, po_df, clo_df, summary, threshold)
        nama_program = info.get("Kod Program", "DIT")
        sesi = info.get("Sesi Akademik", "2024").replace("/", "-")
        filename = f"Laporan_OBE_{nama_program}_{sesi}.xlsx"
        st.download_button(
            label="⬇️ Klik di sini untuk muat turun",
            data=excel_bytes,
            file_name=filename,
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )
        st.success(f"✅ Laporan **{filename}** berjaya dijana!")

    st.divider()
    with st.expander("ℹ️ Kandungan Laporan Excel"):
        st.markdown("""
Laporan Excel yang dijana mengandungi:
- **Sheet 1 - Maklumat Program**: Butiran program dan threshold
- **Sheet 2 - PO Attainment**: Pencapaian semua Program Outcomes
- **Sheet 3 - CLO Attainment**: Pencapaian CLO per kursus
- **Sheet 4 - Gap Analysis**: Senarai PO dan CLO yang tidak dicapai
- **Sheet 5 - Ringkasan Eksekutif**: Rumusan keseluruhan untuk pengurusan
        """)


def _generate_excel_report(info, po_df, clo_df, summary, threshold):
    """Jana laporan Excel OBE."""
    import openpyxl
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    from openpyxl.utils import get_column_letter

    wb = openpyxl.Workbook()
    HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
    HEADER_FONT = Font(color="FFFFFF", bold=True)
    GREEN_FILL = PatternFill("solid", fgColor="E2EFDA")
    RED_FILL = PatternFill("solid", fgColor="FFCCCC")
    THIN = Border(
        left=Side(style="thin"), right=Side(style="thin"),
        top=Side(style="thin"), bottom=Side(style="thin")
    )

    def hdr(cell, text):
        cell.value = text
        cell.fill = HEADER_FILL
        cell.font = HEADER_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN

    def cel(cell, text, fill=None, bold=False):
        cell.value = text
        if fill:
            cell.fill = fill
        cell.font = Font(bold=bold)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.border = THIN

    # Sheet 1: Maklumat Program
    ws1 = wb.active
    ws1.title = "Maklumat Program"
    ws1.column_dimensions["A"].width = 30
    ws1.column_dimensions["B"].width = 40
    rows = [("Perkara", "Maklumat")] + list({
        "Nama Program": info.get("Nama Program", "Diploma Teknologi Maklumat"),
        "Kod Program": info.get("Kod Program", "DIT"),
        "Jabatan": info.get("Jabatan", "JTMK PSMZA"),
        "Sesi Akademik": info.get("Sesi Akademik", "-"),
        "Semester": info.get("Semester", "-"),
        f"Threshold Pencapaian (%)": str(threshold),
    }.items())
    for r, (a, b) in enumerate(rows, 1):
        if r == 1:
            hdr(ws1.cell(r, 1), a); hdr(ws1.cell(r, 2), b)
        else:
            cel(ws1.cell(r, 1), a)
            cel(ws1.cell(r, 2), b)

    # Sheet 2: PO Attainment
    ws2 = wb.create_sheet("PO Attainment")
    ws2.column_dimensions["A"].width = 10
    ws2.column_dimensions["B"].width = 30
    ws2.column_dimensions["C"].width = 20
    ws2.column_dimensions["D"].width = 15
    for c, h in enumerate(["Kod PO", "Nama PO", "Pencapaian (%)", "Status"], 1):
        hdr(ws2.cell(1, c), h)
    if not po_df.empty:
        for r, row in enumerate(po_df.itertuples(), 2):
            attain = row.Attainment_Pct
            fill = GREEN_FILL if attain >= threshold else RED_FILL
            cel(ws2.cell(r, 1), row.PO, fill)
            cel(ws2.cell(r, 2), row.PO_Nama, fill)
            cel(ws2.cell(r, 3), f"{attain:.1f}%", fill)
            cel(ws2.cell(r, 4), row.Status, fill)

    # Sheet 3: CLO Attainment
    ws3 = wb.create_sheet("CLO Attainment")
    for c, h in enumerate(["Kod Kursus", "CLO", "Pencapaian (%)", "Bilangan Lulus", "Jumlah Pelajar", "Status"], 1):
        hdr(ws3.cell(1, c), h)
        ws3.column_dimensions[get_column_letter(c)].width = 18
    if not clo_df.empty:
        for r, row in enumerate(clo_df.itertuples(), 2):
            attain = row.Attainment_Pct
            fill = GREEN_FILL if attain >= threshold else RED_FILL
            cel(ws3.cell(r, 1), row.Kod_Kursus, fill)
            cel(ws3.cell(r, 2), row.CLO, fill)
            cel(ws3.cell(r, 3), f"{attain:.1f}%", fill)
            cel(ws3.cell(r, 4), row.Bilangan_Lulus, fill)
            cel(ws3.cell(r, 5), row.Jumlah_Pelajar, fill)
            cel(ws3.cell(r, 6), row.Status, fill)

    # Sheet 4: Gap Analysis
    ws4 = wb.create_sheet("Gap Analysis")
    ws4.column_dimensions["A"].width = 12
    ws4.column_dimensions["B"].width = 30
    ws4.column_dimensions["C"].width = 20
    ws4.column_dimensions["D"].width = 20
    hdr(ws4.cell(1, 1), "Jenis")
    hdr(ws4.cell(1, 2), "Perkara")
    hdr(ws4.cell(1, 3), "Pencapaian (%)")
    hdr(ws4.cell(1, 4), "Jurang (%)")
    r = 2
    if not po_df.empty:
        gagal_po = po_df[po_df["Attainment_Pct"] < threshold]
        for _, row in gagal_po.iterrows():
            cel(ws4.cell(r, 1), "PO", RED_FILL)
            cel(ws4.cell(r, 2), f"{row['PO']} - {row['PO_Nama']}", RED_FILL)
            cel(ws4.cell(r, 3), f"{row['Attainment_Pct']:.1f}%", RED_FILL)
            cel(ws4.cell(r, 4), f"{threshold - row['Attainment_Pct']:.1f}%", RED_FILL)
            r += 1
    if not clo_df.empty:
        gagal_clo = clo_df[clo_df["Attainment_Pct"] < threshold]
        for _, row in gagal_clo.iterrows():
            cel(ws4.cell(r, 1), "CLO", RED_FILL)
            cel(ws4.cell(r, 2), f"{row['Kod_Kursus']} - {row['CLO']}", RED_FILL)
            cel(ws4.cell(r, 3), f"{row['Attainment_Pct']:.1f}%", RED_FILL)
            cel(ws4.cell(r, 4), f"{threshold - row['Attainment_Pct']:.1f}%", RED_FILL)
            r += 1

    # Simpan ke bytes
    output = io.BytesIO()
    wb.save(output)
    output.seek(0)
    return output.getvalue()
