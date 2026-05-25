import pandas as pd
import matplotlib.pyplot as plt
from fpdf import FPDF

# =====================================================
# DATOS DEL BANCO
# =====================================================

datos = [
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
    ["Diciembre", 7500000, 800000, 350000, 50000]
]

df = pd.DataFrame(
    datos,
    columns=[
        "Mes",
        "Saldo",
        "Transferencias",
        "Servicios",
        "GastosHormiga"
    ]
)

# =====================================================
# GRAFICO 1
# =====================================================

plt.figure(figsize=(12,6))

plt.plot(
    df["Mes"],
    df["Saldo"],
    marker="o",
    linewidth=3,
    label="Saldo"
)

plt.plot(
    df["Mes"],
    df["Transferencias"],
    marker="o",
    linewidth=3,
    label="Transferencias"
)

plt.plot(
    df["Mes"],
    df["Servicios"],
    marker="o",
    linewidth=3,
    label="Pagos Servicios"
)

plt.title("Evolución de Operaciones Bancarias")
plt.xlabel("Mes")
plt.ylabel("Valor (COP)")
plt.legend()
plt.grid(True)

plt.savefig(
    "grafico_evolucion_banco.png",
    bbox_inches="tight"
)

plt.close()

# =====================================================
# GRAFICO 2
# =====================================================

promedios = {
    "Saldo": df["Saldo"].mean(),
    "Transferencias": df["Transferencias"].mean(),
    "Servicios": df["Servicios"].mean(),
    "Gastos Hormiga": df["GastosHormiga"].mean()
}

plt.figure(figsize=(10,6))

plt.bar(
    list(promedios.keys()),
    list(promedios.values())
)

plt.title("Promedio Histórico de Operaciones")
plt.xlabel("Concepto")
plt.ylabel("Valor Promedio")

plt.savefig(
    "grafico_promedios_banco.png",
    bbox_inches="tight"
)

plt.close()

# =====================================================
# HTML
# =====================================================

html = f"""
<html>

<head>

<title>Reporte Bancario</title>

<style>

body {{
    font-family: Arial;
    background-color: #eef2f7;
    padding: 30px;
}}

h1 {{
    text-align: center;
    color: #003366;
}}

h2 {{
    text-align: center;
    color: #003366;
}}

table {{
    border-collapse: collapse;
    width: 90%;
    margin: auto;
    background-color: white;
}}

th {{
    background-color: #003366;
    color: white;
    padding: 12px;
}}

td {{
    border: 1px solid #ddd;
    padding: 10px;
    text-align: center;
}}

tr:nth-child(even) {{
    background-color: #f5f9ff;
}}

img {{
    display: block;
    margin: auto;
}}

</style>

</head>

<body>

<h1>Reporte Bancario de Operaciones</h1>

<h2>Resumen Financiero</h2>

{df.to_html(index=False)}

<br><br>

<h2>Gráfico de Evolución</h2>

<center>
<img src="grafico_evolucion_banco.png" width="800">
</center>

<br><br>

<h2>Gráfico de Promedios</h2>

<center>
<img src="grafico_promedios_banco.png" width="800">
</center>

</body>

</html>
"""

with open(
    "reporte_bancario.html",
    "w",
    encoding="utf-8"
) as archivo:

    archivo.write(html)

# =====================================================
# PDF
# =====================================================

pdf = FPDF()

pdf.add_page()

pdf.set_font(
    "Arial",
    "B",
    18
)

pdf.cell(
    0,
    10,
    "REPORTE BANCARIO",
    ln=True,
    align="C"
)

pdf.ln(10)

pdf.set_font(
    "Arial",
    "",
    12
)

pdf.multi_cell(
    0,
    8,
    "Informe financiero con operaciones bancarias, "
    "transferencias, pagos de servicios y gastos hormiga."
)

pdf.ln(5)

pdf.set_font(
    "Arial",
    "B",
    14
)

pdf.cell(
    0,
    10,
    "1. Evolucion de Operaciones Bancarias",
    ln=True
)

pdf.image(
    "grafico_evolucion_banco.png",
    x=10,
    w=180
)

pdf.add_page()

pdf.cell(
    0,
    10,
    "2. Promedio Historico de Operaciones",
    ln=True
)

pdf.image(
    "grafico_promedios_banco.png",
    x=10,
    w=180
)

pdf.ln(10)

pdf.set_font(
    "Arial",
    "",
    11
)

pdf.multi_cell(
    0,
    8,
    f"""
Saldo Promedio: ${df['Saldo'].mean():,.0f}
Transferencias Promedio: ${df['Transferencias'].mean():,.0f}
Servicios Promedio: ${df['Servicios'].mean():,.0f}
Gastos Hormiga Promedio: ${df['GastosHormiga'].mean():,.0f}
"""
)

pdf.output(
    "Reporte_Bancario.pdf"
)

# =====================================================
# MENSAJES
# =====================================================

print("Proceso completado correctamente")
print("HTML generado")
print("PDF generado")
print("Gráficos generados")