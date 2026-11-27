"""Komponen chart untuk dashboard OBE."""
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


WARNA_HIJAU = "#2E7D32"
WARNA_MERAH = "#C62828"
WARNA_BIRU = "#1565C0"
WARNA_KUNING = "#F9A825"
WARNA_ABU = "#ECEFF1"
THRESHOLD_COLOR = "rgba(255,100,100,0.3)"


def chart_po_radar(po_df: pd.DataFrame, threshold: float = 60.0) -> go.Figure:
    """Carta radar untuk PO Attainment."""
    if po_df.empty:
        return go.Figure()

    categories = po_df["PO"].tolist() + [po_df["PO"].iloc[0]]
    values = po_df["Attainment_Pct"].tolist() + [po_df["Attainment_Pct"].iloc[0]]
    threshold_vals = [threshold] * len(categories)

    fig = go.Figure()
    fig.add_trace(go.Scatterpolar(
        r=values, theta=categories, fill="toself",
        name="Pencapaian PO", line=dict(color=WARNA_BIRU, width=2),
        fillcolor="rgba(21,101,192,0.2)"
    ))
    fig.add_trace(go.Scatterpolar(
        r=threshold_vals, theta=categories,
        name=f"Threshold ({threshold}%)", line=dict(color=WARNA_MERAH, dash="dash", width=1.5),
        fill="none"
    ))
    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 100])),
        showlegend=True,
        title=dict(text="Pencapaian Program Outcomes (PO)", font=dict(size=14)),
        margin=dict(t=50, b=20, l=20, r=20),
        height=420
    )
    return fig


def chart_po_bar(po_df: pd.DataFrame, threshold: float = 60.0) -> go.Figure:
    """Bar chart PO Attainment dengan warna merah/hijau."""
    if po_df.empty:
        return go.Figure()

    colors = [WARNA_HIJAU if v >= threshold else WARNA_MERAH for v in po_df["Attainment_Pct"]]
    fig = go.Figure(go.Bar(
        x=po_df["PO"], y=po_df["Attainment_Pct"],
        marker_color=colors,
        text=[f"{v:.1f}%" for v in po_df["Attainment_Pct"]],
        textposition="outside",
        hovertemplate="<b>%{x}</b><br>Pencapaian: %{y:.1f}%<extra></extra>"
    ))
    fig.add_hline(
        y=threshold, line_dash="dash", line_color=WARNA_MERAH,
        annotation_text=f"Threshold: {threshold}%",
        annotation_position="top right"
    )
    fig.update_layout(
        title="Pencapaian PO - Bar Chart",
        xaxis_title="Program Outcomes", yaxis_title="Pencapaian (%)",
        yaxis=dict(range=[0, 110]),
        showlegend=False,
        height=400,
        margin=dict(t=50, b=40)
    )
    return fig


def chart_clo_per_kursus(clo_df: pd.DataFrame, threshold: float = 60.0) -> go.Figure:
    """Bar chart CLO Attainment per kursus."""
    if clo_df.empty:
        return go.Figure()

    pivot = clo_df.pivot_table(
        index="Kod_Kursus", columns="CLO", values="Attainment_Pct", aggfunc="mean"
    ).reset_index()

    fig = go.Figure()
    clo_cols = [c for c in pivot.columns if str(c).upper().startswith("CLO")]
    colors_clo = px.colors.qualitative.Set2

    for i, clo in enumerate(clo_cols):
        if clo in pivot.columns:
            fig.add_trace(go.Bar(
                name=clo, x=pivot["Kod_Kursus"], y=pivot[clo],
                marker_color=colors_clo[i % len(colors_clo)],
                text=[f"{v:.0f}%" if pd.notna(v) else "" for v in pivot[clo]],
                textposition="outside"
            ))

    fig.add_hline(
        y=threshold, line_dash="dash", line_color=WARNA_MERAH,
        annotation_text=f"Threshold: {threshold}%"
    )
    fig.update_layout(
        barmode="group", title="Pencapaian CLO per Kursus",
        xaxis_title="Kod Kursus", yaxis_title="Pencapaian (%)",
        yaxis=dict(range=[0, 115]),
        height=430, legend=dict(orientation="h", yanchor="bottom", y=1.02),
        margin=dict(t=70, b=50)
    )
    return fig


def chart_co_po_heatmap(sheets: dict) -> go.Figure:
    """Heatmap matriks CO-PO."""
    matrix_df = sheets.get("CO_PO_Matrix", pd.DataFrame())
    if matrix_df.empty:
        # Data demo
        cos = [f"CO{i}" for i in range(1, 6)]
        pos = [f"PO{i}" for i in range(1, 8)]
        z = [
            [3, 2, 1, 0, 0, 0, 0],
            [2, 3, 2, 1, 0, 0, 0],
            [1, 2, 3, 0, 1, 0, 0],
            [0, 1, 1, 2, 3, 1, 0],
            [0, 0, 2, 1, 2, 3, 1],
        ]
        fig = go.Figure(go.Heatmap(
            z=z, x=pos, y=cos,
            colorscale=[[0, "#FFFFFF"], [0.33, "#90CAF9"], [0.66, "#1565C0"], [1, "#0D2137"]],
            text=[[str(v) if v > 0 else "" for v in row] for row in z],
            texttemplate="%{text}",
            showscale=True,
            colorbar=dict(title="Tahap", tickvals=[0, 1, 2, 3], ticktext=["Tiada", "Rendah", "Sederhana", "Tinggi"])
        ))
    else:
        po_cols = [c for c in matrix_df.columns if str(c).upper().startswith("PO")]
        co_col = matrix_df.columns[0] if len(matrix_df.columns) > 0 else "CO"
        z_data = matrix_df[po_cols].fillna(0).values.tolist()
        cos = matrix_df[co_col].tolist()
        fig = go.Figure(go.Heatmap(
            z=z_data, x=po_cols, y=cos,
            colorscale=[[0, "#FFFFFF"], [0.33, "#90CAF9"], [0.66, "#1565C0"], [1, "#0D2137"]],
            text=[[str(int(v)) if v > 0 else "" for v in row] for row in z_data],
            texttemplate="%{text}", showscale=True
        ))

    fig.update_layout(
        title="Matriks CO-PO (1=Rendah, 2=Sederhana, 3=Tinggi)",
        height=380,
        margin=dict(t=50, b=50)
    )
    return fig


def chart_gauge_overall(avg_attainment: float, threshold: float = 60.0) -> go.Figure:
    """Gauge chart untuk pencapaian keseluruhan PO."""
    color = WARNA_HIJAU if avg_attainment >= threshold else WARNA_MERAH
    fig = go.Figure(go.Indicator(
        mode="gauge+number+delta",
        value=avg_attainment,
        delta={"reference": threshold, "valueformat": ".1f"},
        number={"suffix": "%", "valueformat": ".1f"},
        title={"text": "Purata Pencapaian PO", "font": {"size": 14}},
        gauge={
            "axis": {"range": [0, 100], "tickwidth": 1},
            "bar": {"color": color},
            "steps": [
                {"range": [0, threshold], "color": "#FFEBEE"},
                {"range": [threshold, 100], "color": "#E8F5E9"},
            ],
            "threshold": {
                "line": {"color": WARNA_MERAH, "width": 3},
                "thickness": 0.75,
                "value": threshold
            }
        }
    ))
    fig.update_layout(height=280, margin=dict(t=30, b=20, l=30, r=30))
    return fig


def chart_trend_po(threshold: float = 60.0) -> go.Figure:
    """Carta trend PO Attainment (data demo untuk 3 semester)."""
    semesters = ["Sem 1 2023/24", "Sem 2 2023/24", "Sem 1 2024/25"]
    pos = [f"PO{i}" for i in range(1, 8)]
    # Data demo trend
    import random
    random.seed(42)
    fig = go.Figure()
    for po in pos:
        vals = [round(random.uniform(55, 85), 1) for _ in semesters]
        fig.add_trace(go.Scatter(
            x=semesters, y=vals, mode="lines+markers",
            name=po, line=dict(width=2)
        ))
    fig.add_hline(
        y=threshold, line_dash="dash", line_color=WARNA_MERAH,
        annotation_text=f"Threshold: {threshold}%"
    )
    fig.update_layout(
        title="Trend Pencapaian PO (3 Semester Lepas)",
        xaxis_title="Semester", yaxis_title="Pencapaian (%)",
        yaxis=dict(range=[40, 100]),
        height=380,
        legend=dict(orientation="h", yanchor="bottom", y=1.02),
        margin=dict(t=70, b=40)
    )
    return fig
