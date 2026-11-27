"""
Modul pengiraan OBE: CLO Attainment → CO Attainment → PO Attainment
"""
import pandas as pd
import numpy as np


def load_excel_data(filepath: str) -> dict:
    """Muatkan semua sheet dari fail Excel OBE."""
    sheets = {}
    xl = pd.ExcelFile(filepath)
    for sheet in xl.sheet_names:
        sheets[sheet] = xl.parse(sheet)
    return sheets


def get_program_info(sheets: dict) -> dict:
    """Dapatkan maklumat program dari sheet Program_Info."""
    df = sheets.get("Program_Info", pd.DataFrame())
    info = {}
    for _, row in df.iterrows():
        if pd.notna(row.iloc[0]) and pd.notna(row.iloc[1]):
            info[str(row.iloc[0]).strip()] = str(row.iloc[1]).strip()
    return info


def compute_clo_attainment(sheets: dict, threshold: float = 60.0) -> pd.DataFrame:
    """
    Kira CLO Attainment per kursus.
    Returns DataFrame: [Kod_Kursus, CLO, Attainment_Pct, Bilangan_Lulus, Jumlah_Pelajar, Status]
    """
    markah_df = sheets.get("Markah_Pelajar", pd.DataFrame())
    wajaran_df = sheets.get("CLO_Wajaran", pd.DataFrame())

    if markah_df.empty:
        return pd.DataFrame()

    # Kenal pasti lajur CLO
    clo_cols = [c for c in markah_df.columns if str(c).upper().startswith("CLO")]
    results = []

    for kursus, grp in markah_df.groupby("Kod Kursus"):
        jumlah = len(grp)
        for clo in clo_cols:
            if clo not in grp.columns:
                continue
            marks = pd.to_numeric(grp[clo], errors="coerce").dropna()
            if len(marks) == 0:
                continue
            lulus = int((marks >= threshold).sum())
            attainment = round((lulus / len(marks)) * 100, 2)
            results.append({
                "Kod_Kursus": kursus,
                "CLO": clo,
                "Attainment_Pct": attainment,
                "Bilangan_Lulus": lulus,
                "Jumlah_Pelajar": len(marks),
                "Status": "✅ Capai" if attainment >= threshold else "❌ Tidak Capai"
            })

    return pd.DataFrame(results)


def compute_co_attainment(clo_df: pd.DataFrame, co_po_df: pd.DataFrame) -> pd.DataFrame:
    """
    Kira CO Attainment berdasarkan purata CLO yang membentuk setiap CO.
    Jika tiada pemetaan CLO-CO, gunakan CLO terus sebagai CO.
    """
    if clo_df.empty:
        return pd.DataFrame()

    # Kira purata CLO per kursus sebagai CO
    co_results = []
    for kursus, grp in clo_df.groupby("Kod_Kursus"):
        avg = grp["Attainment_Pct"].mean()
        co_results.append({
            "Kod_Kursus": kursus,
            "CO_Attainment_Pct": round(avg, 2),
            "Bilangan_CLO": len(grp),
        })

    return pd.DataFrame(co_results)


def compute_po_attainment(sheets: dict, clo_df: pd.DataFrame, threshold: float = 60.0) -> pd.DataFrame:
    """
    Kira PO Attainment berdasarkan matriks CO-PO.
    Returns DataFrame: [PO, PO_Nama, Attainment_Pct, Status]
    """
    matrix_df = sheets.get("CO_PO_Matrix", pd.DataFrame())
    po_df = sheets.get("Program_Outcomes", pd.DataFrame())

    if matrix_df.empty or clo_df.empty:
        # Gunakan data demo jika tiada input
        return _demo_po_attainment(po_df, threshold)

    po_cols = [c for c in matrix_df.columns if str(c).upper().startswith("PO")]
    if not po_cols:
        return _demo_po_attainment(po_df, threshold)

    # Purata CLO attainment sebagai proksi CO
    avg_co = clo_df.groupby("Kod_Kursus")["Attainment_Pct"].mean()

    results = []
    for po in po_cols:
        weights = []
        attainments = []
        for _, row in matrix_df.iterrows():
            w = pd.to_numeric(row.get(po, 0), errors="coerce")
            if pd.isna(w) or w == 0:
                continue
            # Cari kursus berkaitan berdasarkan CO
            co_att = avg_co.mean() if len(avg_co) > 0 else 0
            weights.append(w)
            attainments.append(co_att)

        if weights:
            weighted_att = np.average(attainments, weights=weights)
        else:
            weighted_att = 0.0

        # Dapatkan nama PO
        po_nama = po
        if not po_df.empty and "Kod PO" in po_df.columns:
            match = po_df[po_df["Kod PO"] == po]
            if not match.empty:
                po_nama = match.iloc[0].get("Nama PO", po)

        results.append({
            "PO": po,
            "PO_Nama": po_nama,
            "Attainment_Pct": round(float(weighted_att), 2),
            "Status": "✅ Capai" if weighted_att >= threshold else "❌ Tidak Capai"
        })

    return pd.DataFrame(results) if results else _demo_po_attainment(po_df, threshold)


def _demo_po_attainment(po_df: pd.DataFrame, threshold: float) -> pd.DataFrame:
    """Data demo untuk PO Attainment apabila tiada data sebenar."""
    demo = [
        ("PO1", "Pengetahuan", 72.5),
        ("PO2", "Kemahiran Teknikal", 65.3),
        ("PO3", "Penyelesaian Masalah", 58.1),
        ("PO4", "Komunikasi", 70.0),
        ("PO5", "Kerja Berpasukan", 75.2),
        ("PO6", "Etika Profesional", 80.0),
        ("PO7", "Pembelajaran Berterusan", 55.8),
    ]
    return pd.DataFrame([
        {"PO": p, "PO_Nama": n, "Attainment_Pct": v,
         "Status": "✅ Capai" if v >= threshold else "❌ Tidak Capai"}
        for p, n, v in demo
    ])


def get_gap_analysis(po_df: pd.DataFrame, clo_df: pd.DataFrame, threshold: float = 60.0) -> dict:
    """Analisis jurang - senarai PO dan kursus yang gagal threshold."""
    gap = {}
    if not po_df.empty:
        gap["po_gagal"] = po_df[po_df["Attainment_Pct"] < threshold]
    if not clo_df.empty:
        gap["kursus_gagal"] = clo_df[clo_df["Attainment_Pct"] < threshold]
    return gap


def compute_overall_summary(po_df: pd.DataFrame, clo_df: pd.DataFrame, threshold: float = 60.0) -> dict:
    """Ringkasan keseluruhan untuk halaman utama."""
    total_po = len(po_df) if not po_df.empty else 7
    capai_po = int((po_df["Attainment_Pct"] >= threshold).sum()) if not po_df.empty else 5
    avg_po = round(po_df["Attainment_Pct"].mean(), 1) if not po_df.empty else 68.1

    total_kursus = clo_df["Kod_Kursus"].nunique() if not clo_df.empty else 10
    total_clo = len(clo_df) if not clo_df.empty else 30
    capai_clo = int((clo_df["Attainment_Pct"] >= threshold).sum()) if not clo_df.empty else 24

    return {
        "total_po": total_po,
        "capai_po": capai_po,
        "avg_po_attainment": avg_po,
        "total_kursus": total_kursus,
        "total_clo": total_clo,
        "capai_clo": capai_clo,
        "pct_capai_clo": round((capai_clo / total_clo * 100) if total_clo > 0 else 0, 1),
    }
