"""
Skrip untuk menjana template Excel OBE bagi program DIT JTMK PSMZA.
Jalankan sekali: python create_template.py
"""
import openpyxl
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from openpyxl.utils import get_column_letter

HEADER_FILL = PatternFill("solid", fgColor="1F4E79")
HEADER_FONT = Font(color="FFFFFF", bold=True, size=11)
SUBHEADER_FILL = PatternFill("solid", fgColor="2E75B6")
SUBHEADER_FONT = Font(color="FFFFFF", bold=True)
YELLOW_FILL = PatternFill("solid", fgColor="FFF2CC")
GREEN_FILL = PatternFill("solid", fgColor="E2EFDA")
THIN = Border(
    left=Side(style="thin"), right=Side(style="thin"),
    top=Side(style="thin"), bottom=Side(style="thin")
)

def style_header(cell, fill=None, font=None, align="center"):
    cell.fill = fill or HEADER_FILL
    cell.font = font or HEADER_FONT
    cell.alignment = Alignment(horizontal=align, vertical="center", wrap_text=True)
    cell.border = THIN

def style_cell(cell, fill=None, align="center"):
    if fill:
        cell.fill = fill
    cell.alignment = Alignment(horizontal=align, vertical="center", wrap_text=True)
    cell.border = THIN


def create_program_info(wb):
    ws = wb.create_sheet("Program_Info")
    ws.column_dimensions["A"].width = 35
    ws.column_dimensions["B"].width = 40

    data = [
        ("MAKLUMAT PROGRAM OBE", ""),
        ("Nama Program", "Diploma Teknologi Maklumat"),
        ("Kod Program", "DIT"),
        ("Jabatan", "Jabatan Teknologi Maklumat & Komunikasi (JTMK)"),
        ("Institusi", "Politeknik Sultan Mizan Zainal Abidin (PSMZA)"),
        ("Sesi Akademik", "2024/2025"),
        ("Semester", "1"),
        ("Kohort", "2024"),
        ("Threshold CLO/CO (%)", "60"),
        ("Threshold PO (%)", "60"),
        ("Penyelaras OBE", ""),
        ("Tarikh Kemaskini", ""),
    ]
    for r, (label, value) in enumerate(data, 1):
        ws.cell(r, 1, label)
        ws.cell(r, 2, value)
        if r == 1:
            style_header(ws.cell(r, 1))
            style_header(ws.cell(r, 2))
            ws.merge_cells(f"A1:B1")
            ws.cell(r, 1).alignment = Alignment(horizontal="center", vertical="center")
        else:
            style_cell(ws.cell(r, 1), YELLOW_FILL, "left")
            style_cell(ws.cell(r, 2), GREEN_FILL, "left")
    ws.row_dimensions[1].height = 25


def create_po_sheet(wb):
    ws = wb.create_sheet("Program_Outcomes")
    ws.column_dimensions["A"].width = 8
    ws.column_dimensions["B"].width = 35
    ws.column_dimensions["C"].width = 55

    headers = ["Kod PO", "Nama PO", "Penerangan"]
    for c, h in enumerate(headers, 1):
        style_header(ws.cell(1, c))
        ws.cell(1, c, h)

    pos = [
        ("PO1", "Pengetahuan", "Menguasai pengetahuan asas dalam bidang teknologi maklumat"),
        ("PO2", "Kemahiran Teknikal", "Mengaplikasikan kemahiran teknikal dan praktikal dalam IT"),
        ("PO3", "Penyelesaian Masalah", "Mengenal pasti dan menyelesaikan masalah berkaitan IT"),
        ("PO4", "Komunikasi", "Berkomunikasi secara efektif dalam persekitaran profesional"),
        ("PO5", "Kerja Berpasukan", "Bekerja secara berkesan dalam pasukan pelbagai disiplin"),
        ("PO6", "Etika Profesional", "Mengamalkan etika dan tanggungjawab profesional"),
        ("PO7", "Pembelajaran Berterusan", "Menunjukkan kesedaran terhadap pembelajaran sepanjang hayat"),
    ]
    for r, (kod, nama, hurai) in enumerate(pos, 2):
        ws.cell(r, 1, kod); style_cell(ws.cell(r, 1))
        ws.cell(r, 2, nama); style_cell(ws.cell(r, 2), align="left")
        ws.cell(r, 3, hurai); style_cell(ws.cell(r, 3), align="left")


def create_kursus_sheet(wb):
    ws = wb.create_sheet("Senarai_Kursus")
    ws.column_dimensions["A"].width = 15
    ws.column_dimensions["B"].width = 40
    ws.column_dimensions["C"].width = 10
    ws.column_dimensions["D"].width = 12
    ws.column_dimensions["E"].width = 20

    headers = ["Kod Kursus", "Nama Kursus", "Kredit", "Semester", "Pensyarah"]
    for c, h in enumerate(headers, 1):
        style_header(ws.cell(1, c))
        ws.cell(1, c, h)

    kursus = [
        ("DIT1013", "Asas Pengaturcaraan", 3, 1, ""),
        ("DIT1023", "Sistem Komputer", 3, 1, ""),
        ("DIT1033", "Matematik Diskret", 3, 1, ""),
        ("DIT1043", "Asas Rangkaian Komputer", 3, 1, ""),
        ("DIT2013", "Pengaturcaraan Berorientasi Objek", 3, 2, ""),
        ("DIT2023", "Pangkalan Data", 3, 2, ""),
        ("DIT2033", "Pembangunan Web", 3, 2, ""),
        ("DIT2043", "Keselamatan Maklumat", 3, 2, ""),
        ("DIT3013", "Pembangunan Aplikasi Mudah Alih", 3, 3, ""),
        ("DIT3023", "Pengkomputeran Awan", 3, 3, ""),
    ]
    for r, row in enumerate(kursus, 2):
        for c, val in enumerate(row, 1):
            ws.cell(r, c, val)
            style_cell(ws.cell(r, c), GREEN_FILL if r % 2 == 0 else None, "left" if c == 2 or c == 5 else "center")


def create_co_po_matrix(wb):
    ws = wb.create_sheet("CO_PO_Matrix")
    pos = [f"PO{i}" for i in range(1, 8)]
    ws.column_dimensions["A"].width = 15
    ws.column_dimensions["B"].width = 35
    for i in range(len(pos)):
        ws.column_dimensions[get_column_letter(i + 3)].width = 8

    ws.cell(1, 1, "Kod CO"); style_header(ws.cell(1, 1))
    ws.cell(1, 2, "Penerangan CO"); style_header(ws.cell(1, 2))
    for i, po in enumerate(pos):
        ws.cell(1, i + 3, po); style_header(ws.cell(1, i + 3))

    note = ws.cell(10, 1, "Skala: 1=Rendah  2=Sederhana  3=Tinggi  (kosong=tiada kaitan)")
    note.font = Font(italic=True, color="595959")
    ws.merge_cells("A10:J10")

    sample_co = [
        ("CO1", "Menerangkan konsep asas IT"),
        ("CO2", "Membina aplikasi menggunakan bahasa pengaturcaraan"),
        ("CO3", "Mereka bentuk pangkalan data"),
        ("CO4", "Membangun aplikasi web"),
        ("CO5", "Menganalisis isu keselamatan maklumat"),
    ]
    for r, (cod, desc) in enumerate(sample_co, 2):
        ws.cell(r, 1, cod); style_cell(ws.cell(r, 1))
        ws.cell(r, 2, desc); style_cell(ws.cell(r, 2), align="left")
        for c in range(3, 10):
            style_cell(ws.cell(r, c), YELLOW_FILL)


def create_markah_sheet(wb):
    ws = wb.create_sheet("Markah_Pelajar")
    headers = ["No. Pelajar", "Nama Pelajar", "Kod Kursus", "CLO1 (%)", "CLO2 (%)", "CLO3 (%)", "CLO4 (%)", "CLO5 (%)"]
    ws.column_dimensions["A"].width = 15
    ws.column_dimensions["B"].width = 30
    ws.column_dimensions["C"].width = 15
    for i in range(5, 10):
        ws.column_dimensions[get_column_letter(i)].width = 12

    for c, h in enumerate(headers, 1):
        style_header(ws.cell(1, c))
        ws.cell(1, c, h)

    for r in range(2, 12):
        ws.cell(r, 1, f"D{r-1:03d}2401"); style_cell(ws.cell(r, 1))
        ws.cell(r, 2, f"Pelajar {r-1}"); style_cell(ws.cell(r, 2), align="left")
        ws.cell(r, 3, "DIT1013"); style_cell(ws.cell(r, 3))
        for c in range(4, 9):
            ws.cell(r, c, ""); style_cell(ws.cell(r, c), YELLOW_FILL)


def create_clo_weightage(wb):
    ws = wb.create_sheet("CLO_Wajaran")
    headers = ["Kod Kursus", "CLO", "Penerangan CLO", "Jenis Assessment", "Wajaran (%)"]
    widths = [15, 8, 40, 25, 15]
    for c, (h, w) in enumerate(zip(headers, widths), 1):
        style_header(ws.cell(1, c))
        ws.cell(1, c, h)
        ws.column_dimensions[get_column_letter(c)].width = w

    sample = [
        ("DIT1013", "CLO1", "Menerangkan konsep pengaturcaraan", "Peperiksaan", 40),
        ("DIT1013", "CLO2", "Menulis kod program asas", "Kerja Kursus", 30),
        ("DIT1013", "CLO3", "Membina program penyelesaian masalah", "Projek", 30),
    ]
    for r, row in enumerate(sample, 2):
        for c, val in enumerate(row, 1):
            ws.cell(r, c, val)
            style_cell(ws.cell(r, c), GREEN_FILL if r % 2 == 0 else None, "left" if c == 3 or c == 4 else "center")


def create_ci_sheet(wb):
    ws = wb.create_sheet("CI_Records")
    headers = ["Kursus", "CO/PO Berkaitan", "Isu Dikenal Pasti", "Tindakan CI", "Penanggung Jawab", "Tarikh Sasaran", "Status"]
    widths = [15, 15, 40, 40, 20, 15, 15]
    for c, (h, w) in enumerate(zip(headers, widths), 1):
        style_header(ws.cell(1, c))
        ws.cell(1, c, h)
        ws.column_dimensions[get_column_letter(c)].width = w

    for r in range(2, 7):
        for c in range(1, 8):
            style_cell(ws.cell(r, c), YELLOW_FILL)


def main():
    wb = openpyxl.Workbook()
    wb.remove(wb.active)
    create_program_info(wb)
    create_po_sheet(wb)
    create_kursus_sheet(wb)
    create_co_po_matrix(wb)
    create_markah_sheet(wb)
    create_clo_weightage(wb)
    create_ci_sheet(wb)
    path = "data/OBE_DIT_PSMZA_Template.xlsx"
    wb.save(path)
    print(f"✅ Template Excel berjaya dijana: {path}")


if __name__ == "__main__":
    main()
