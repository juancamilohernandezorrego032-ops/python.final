"""
Reporte final de analisis de datos del banco (Proyecto Integrador).

Consume la API NeoApp, genera graficas con Matplotlib y Plotly,
y exporta un reporte HTML listo para entregar.

Uso:
    python reporte_final_api.py

Salida en carpeta: entregable/
"""

from __future__ import annotations

import json
import os
from collections import Counter
from datetime import datetime
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import plotly.express as px
import plotly.io as pio
from fpdf import FPDF

from neoapp_api import NEOAPP_API_BASE, NEOAPP_API_EVENTOS, obtener_eventos, verificar_conexion

CARPETA_SALIDA = Path(__file__).resolve().parent / "entregable"
CARPETA_SALIDA.mkdir(exist_ok=True)

DATOS_HISTORICOS = [
    ["Enero", 5000000, 200000, 150000, 12000],
    ["Febrero", 5200000, 300000, 180000, 15000],
    ["Marzo", 5400000, 250000, 200000, 17000],
    ["Abril", 5300000, 350000, 210000, 22000],
    ["Mayo", 5600000, 400000, 230000, 25000],
    ["Junio", 5900000, 450000, 240000, 28000],
    ["Julio", 6100000, 500000, 260000, 30000],
    ["Agosto", 6300000, 550000, 270000, 33000],
    ["Septiembre", 6500000, 600000, 290000, 35000],
    ["Octubre", 6800000, 700000, 300000, 40000],
    ["Noviembre", 7100000, 750000, 320000, 45000],
    ["Diciembre", 7500000, 800000, 350000, 50000],
]


def grafico_historico_matplotlib(df: pd.DataFrame) -> tuple[Path, Path]:
    ruta_evol = CARPETA_SALIDA / "grafico_evolucion_banco.png"
    ruta_prom = CARPETA_SALIDA / "grafico_promedios_banco.png"

    plt.figure(figsize=(12, 6))
    plt.plot(df["Mes"], df["Saldo"], marker="o", linewidth=2, label="Saldo")
    plt.plot(df["Mes"], df["Transferencias"], marker="o", linewidth=2, label="Transferencias")
    plt.plot(df["Mes"], df["Servicios"], marker="o", linewidth=2, label="Servicios")
    plt.title("Evolucion de operaciones bancarias (historico)")
    plt.xlabel("Mes")
    plt.ylabel("Valor (COP)")
    plt.legend()
    plt.grid(True, linestyle="--", alpha=0.4)
    plt.savefig(ruta_evol, bbox_inches="tight")
    plt.close()

    promedios = {
        "Saldo": df["Saldo"].mean(),
        "Transferencias": df["Transferencias"].mean(),
        "Servicios": df["Servicios"].mean(),
        "Gastos Hormiga": df["GastosHormiga"].mean(),
    }
    plt.figure(figsize=(10, 6))
    plt.bar(list(promedios.keys()), list(promedios.values()), color="#1565C0")
    plt.title("Promedio historico de operaciones")
    plt.ylabel("COP")
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.savefig(ruta_prom, bbox_inches="tight")
    plt.close()

    return ruta_evol, ruta_prom


def graficos_api_matplotlib(df_eventos: pd.DataFrame) -> tuple[Path | None, Path | None]:
    if df_eventos.empty:
        return None, None

    ruta_tipo = CARPETA_SALIDA / "grafico_api_tipos.png"
    ruta_origen = CARPETA_SALIDA / "grafico_api_origenes.png"

    conteo_tipo = df_eventos["tipo"].value_counts()
    plt.figure(figsize=(10, 6))
    conteo_tipo.plot(kind="bar", color="#2E7D32")
    plt.title("Eventos del banco por tipo (API)")
    plt.xlabel("Tipo")
    plt.ylabel("Cantidad")
    plt.xticks(rotation=30)
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(ruta_tipo, bbox_inches="tight")
    plt.close()

    conteo_origen = df_eventos["canal"].value_counts()
    plt.figure(figsize=(10, 6))
    conteo_origen.plot(kind="bar", color="#EF6C00")
    plt.title("Eventos del banco por origen (API)")
    plt.xlabel("Origen")
    plt.ylabel("Cantidad")
    plt.xticks(rotation=25)
    plt.grid(axis="y", linestyle="--", alpha=0.4)
    plt.tight_layout()
    plt.savefig(ruta_origen, bbox_inches="tight")
    plt.close()

    return ruta_tipo, ruta_origen


def graficos_plotly_html(df_eventos: pd.DataFrame) -> str:
    if df_eventos.empty:
        return "<p>No hay eventos en la API para graficos Plotly.</p>"

    fig_tipo = px.bar(
        df_eventos["tipo"].value_counts().reset_index(),
        x="tipo",
        y="count",
        title="Plotly: eventos por tipo",
        labels={"tipo": "Tipo", "count": "Cantidad"},
        color="tipo",
    )
    fig_origen = px.pie(
        df_eventos,
        names="canal",
        title="Plotly: distribucion por origen",
    )
    df_fecha = df_eventos.copy()
    df_fecha["dia"] = pd.to_datetime(df_fecha["fecha"], errors="coerce").dt.date.astype(str)
    serie = df_fecha.groupby("dia").size().reset_index(name="eventos")
    fig_linea = px.line(
        serie,
        x="dia",
        y="eventos",
        title="Plotly: actividad por dia",
        markers=True,
    )

    partes = [
        pio.to_html(fig_tipo, include_plotlyjs="cdn", full_html=False),
        pio.to_html(fig_origen, include_plotlyjs=False, full_html=False),
        pio.to_html(fig_linea, include_plotlyjs=False, full_html=False),
    ]
    return "\n".join(partes)


def generar_html(
    df_hist: pd.DataFrame,
    df_eventos: pd.DataFrame,
    rutas_img: dict[str, str | None],
    plotly_html: str,
    estado_api: dict,
) -> Path:
    ahora = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    tabla_hist = df_hist.to_html(index=False, classes="tabla")
    tabla_eventos = (
        df_eventos.head(25).to_html(index=False, classes="tabla")
        if not df_eventos.empty
        else "<p>Sin eventos en la API.</p>"
    )

    resumen_api = "<ul>"
    for nombre, info in estado_api.items():
        ok = "OK" if info["ok"] else "Error"
        resumen_api += f"<li><b>{nombre}</b>: {ok} — {info['url']} ({info['cantidad']} registros)</li>"
    resumen_api += "</ul>"

    bloques_img = ""
    for titulo, archivo in rutas_img.items():
        if archivo:
            bloques_img += f"""
            <h2>{titulo}</h2>
            <img src="{Path(archivo).name}" alt="{titulo}" width="900">
            """

    html = f"""<!DOCTYPE html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <title>Reporte Final Banco - Proyecto Integrador</title>
  <style>
    body {{ font-family: Arial, sans-serif; background: #eef2f7; margin: 0; padding: 24px; }}
    .contenedor {{ max-width: 1100px; margin: auto; background: white; padding: 32px;
                  border-radius: 8px; box-shadow: 0 2px 8px rgba(0,0,0,.08); }}
    h1, h2 {{ color: #003366; }}
    h1 {{ text-align: center; }}
    .tabla {{ border-collapse: collapse; width: 100%; margin: 16px 0; }}
    .tabla th {{ background: #003366; color: white; padding: 10px; }}
    .tabla td {{ border: 1px solid #ddd; padding: 8px; text-align: center; }}
    .tabla tr:nth-child(even) {{ background: #f5f9ff; }}
    img {{ display: block; margin: 16px auto; max-width: 100%; }}
    .plotly {{ margin: 24px 0; }}
    .meta {{ color: #555; font-size: 14px; text-align: center; }}
  </style>
</head>
<body>
  <div class="contenedor">
    <h1>Reporte Final de Analisis de Datos Bancarios</h1>
    <p class="meta">Generado: {ahora} | API: {NEOAPP_API_EVENTOS}</p>

    <h2>1. Conexion con la API</h2>
    {resumen_api}

    <h2>2. Resumen financiero historico</h2>
    {tabla_hist}
    {bloques_img}

    <h2>3. Datos en tiempo real (eventos API)</h2>
    <p>Total eventos analizados: <b>{len(df_eventos)}</b></p>
    {tabla_eventos}

    <h2>4. Visualizaciones interactivas (Plotly)</h2>
    <div class="plotly">{plotly_html}</div>
  </div>
</body>
</html>
"""

    ruta = CARPETA_SALIDA / "reporte_final_banco.html"
    ruta.write_text(html, encoding="utf-8")
    return ruta


def generar_pdf(rutas: list[Path]) -> Path | None:
    imgs = [p for p in rutas if p and p.exists()]
    if not imgs:
        return None

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "REPORTE FINAL BANCO - API", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.ln(6)
    pdf.set_font("Helvetica", "", 11)
    pdf.multi_cell(0, 8, f"Fuente API: {NEOAPP_API_EVENTOS}")

    for i, img in enumerate(imgs[:4]):
        if i > 0 and i % 2 == 0:
            pdf.add_page()
        pdf.ln(4)
        pdf.image(str(img), x=10, w=190)

    ruta = CARPETA_SALIDA / "Reporte_Final_Banco.pdf"
    pdf.output(str(ruta))
    return ruta


def main():
    print("=== Reporte final banco (API + graficas) ===\n")

    df_hist = pd.DataFrame(
        DATOS_HISTORICOS,
        columns=["Mes", "Saldo", "Transferencias", "Servicios", "GastosHormiga"],
    )

    estado = verificar_conexion()
    eventos = []
    try:
        eventos = obtener_eventos()
        print(f"Eventos desde API: {len(eventos)}")
    except ConnectionError as exc:
        print(f"Advertencia API: {exc}")

    df_eventos = pd.DataFrame(eventos) if eventos else pd.DataFrame()

    evol, prom = grafico_historico_matplotlib(df_hist)
    tipo_api, origen_api = graficos_api_matplotlib(df_eventos)

    plotly_html = graficos_plotly_html(df_eventos)

    rutas_rel = {
        "Evolucion historica (Matplotlib)": evol.name if evol else None,
        "Promedios historicos (Matplotlib)": prom.name if prom else None,
        "Eventos por tipo - API (Matplotlib)": tipo_api.name if tipo_api else None,
        "Eventos por origen - API (Matplotlib)": origen_api.name if origen_api else None,
    }

    ruta_html = generar_html(df_hist, df_eventos, rutas_rel, plotly_html, estado)

    meta = {
        "generado": datetime.now().isoformat(),
        "api_base": NEOAPP_API_BASE,
        "api_eventos": NEOAPP_API_EVENTOS,
        "total_eventos": len(df_eventos),
        "archivos": [p.name for p in CARPETA_SALIDA.iterdir() if p.is_file()],
    }
    (CARPETA_SALIDA / "datos_reporte.json").write_text(
        json.dumps(meta, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )

    todas = [evol, prom, tipo_api, origen_api]
    ruta_pdf = generar_pdf([p for p in todas if p])

    print(f"\nCarpeta de entrega: {CARPETA_SALIDA}")
    print(f"  HTML: {ruta_html.name}")
    if ruta_pdf:
        print(f"  PDF:  {ruta_pdf.name}")
    for f in sorted(CARPETA_SALIDA.glob("*.png")):
        print(f"  PNG:  {f.name}")
    print("\nListo para entregar el proyecto integrador.")


if __name__ == "__main__":
    main()
