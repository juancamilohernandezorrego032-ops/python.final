"""
Muestra en pantalla las graficas del banco:
  1) Reporte historico (saldo, transferencias, servicios)
  2) Graficos desde la API /v1/eventos (si el servidor esta activo)

Uso:
    python mostrar_graficas_banco.py
"""

import os
import sys

import matplotlib.pyplot as plt
import pandas as pd

from neoapp_api import NEOAPP_API_EVENTOS, obtener_eventos, verificar_conexion

# =====================================================
# DATOS HISTORICOS (mismo origen que ejercicio.py)
# =====================================================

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


def graficas_historicas():
    df = pd.DataFrame(
        DATOS_HISTORICOS,
        columns=["Mes", "Saldo", "Transferencias", "Servicios", "GastosHormiga"],
    )

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle("Reporte bancario historico", fontsize=16, weight="bold")

    axes[0].plot(df["Mes"], df["Saldo"], marker="o", linewidth=2, label="Saldo")
    axes[0].plot(df["Mes"], df["Transferencias"], marker="o", linewidth=2, label="Transferencias")
    axes[0].plot(df["Mes"], df["Servicios"], marker="o", linewidth=2, label="Servicios")
    axes[0].set_title("Evolucion de operaciones")
    axes[0].set_xlabel("Mes")
    axes[0].set_ylabel("Valor (COP)")
    axes[0].tick_params(axis="x", rotation=35)
    axes[0].legend()
    axes[0].grid(True, linestyle="--", alpha=0.4)

    promedios = {
        "Saldo": df["Saldo"].mean(),
        "Transferencias": df["Transferencias"].mean(),
        "Servicios": df["Servicios"].mean(),
        "Gastos Hormiga": df["GastosHormiga"].mean(),
    }
    axes[1].bar(list(promedios.keys()), list(promedios.values()), color="#1565C0")
    axes[1].set_title("Promedio historico")
    axes[1].set_ylabel("COP")
    axes[1].tick_params(axis="x", rotation=20)
    axes[1].grid(axis="y", linestyle="--", alpha=0.4)

    fig.tight_layout()
    return fig


def graficas_api_eventos():
    estado = verificar_conexion()
    if not estado.get("eventos", {}).get("ok"):
        print("API de eventos no disponible. Solo se muestran graficas historicas.")
        return None

    eventos = obtener_eventos()
    if not eventos:
        print("La API no devolvio eventos.")
        return None

    ultimos = eventos[-80:]
    tipos = {}
    origenes = {}
    for e in ultimos:
        tipos[e["tipo"]] = tipos.get(e["tipo"], 0) + 1
        origenes[e["canal"]] = origenes.get(e["canal"], 0) + 1

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))
    fig.suptitle(f"Eventos en vivo — {NEOAPP_API_EVENTOS}", fontsize=14, weight="bold")

    axes[0].bar(tipos.keys(), tipos.values(), color="#2E7D32")
    axes[0].set_title("Eventos por tipo (ultimos 80)")
    axes[0].set_ylabel("Cantidad")
    axes[0].tick_params(axis="x", rotation=30)
    axes[0].grid(axis="y", linestyle="--", alpha=0.4)

    axes[1].bar(origenes.keys(), origenes.values(), color="#EF6C00")
    axes[1].set_title("Eventos por origen")
    axes[1].set_ylabel("Cantidad")
    axes[1].tick_params(axis="x", rotation=25)
    axes[1].grid(axis="y", linestyle="--", alpha=0.4)

    fig.tight_layout()
    print(f"Eventos cargados desde API: {len(eventos)}")
    return fig


def main():
    print("Generando ventanas con graficas del banco...")
    print("Cierra cada ventana para continuar o salir.\n")

    graficas_historicas()

    try:
        graficas_api_eventos()
    except ConnectionError as exc:
        print(f"No se pudieron cargar graficas de API: {exc}")

    plt.show()


if __name__ == "__main__":
    main()
