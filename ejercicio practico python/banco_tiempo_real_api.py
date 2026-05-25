"""
Dashboard bancario en tiempo real conectado a NeoApp API.

Por defecto usa:
  - http://localhost:8080/neoappapi/v1/eventos

La raiz /neoappapi puede devolver error 500; los eventos en /v1/eventos son la fuente principal.

Variables de entorno:
  NEOAPP_API_BASE      -> http://localhost:8080/neoappapi
  NEOAPP_API_EVENTOS   -> URL completa de eventos
  BANCO_INTERVALO_MS   -> milisegundos entre actualizaciones (default 3000)

Ejemplo PowerShell:
    cd "ejercicio practico python"
    .\.venv\Scripts\Activate.ps1
    python probar_conexion.py
    python banco_tiempo_real_api.py
"""

from collections import Counter, deque

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

from neoapp_api import NEOAPP_API_BASE, NEOAPP_API_EVENTOS, obtener_eventos
import os

INTERVALO_MS = int(os.getenv("BANCO_INTERVALO_MS", "3000"))
MAX_EVENTOS = int(os.getenv("BANCO_MAX_EVENTOS", "120"))
CARGA_INICIAL_MAX = int(os.getenv("BANCO_CARGA_INICIAL", "50"))

eventos_guardados = deque(maxlen=MAX_EVENTOS)
mensajes_estado = deque(maxlen=5)
ids_vistos: set[int] = set()
ultimos_nuevos = 0
primera_sincronizacion = True


def agregar_estado(mensaje: str) -> None:
    from datetime import datetime

    hora = datetime.now().strftime("%H:%M:%S")
    mensajes_estado.appendleft(f"{hora} - {mensaje}")


def sincronizar_eventos() -> int:
    """Trae eventos de la API y agrega solo los que aun no se habian visto."""
    global ultimos_nuevos, primera_sincronizacion

    todos = obtener_eventos()

    if primera_sincronizacion:
        for evento in todos:
            ids_vistos.add(evento["id"])
        visibles = todos[-CARGA_INICIAL_MAX:] if len(todos) > CARGA_INICIAL_MAX else todos
        for evento in visibles:
            eventos_guardados.append(evento)
        ultimos_nuevos = len(visibles)
        primera_sincronizacion = False
        agregar_estado(
            f"Carga inicial: {len(todos)} en API, mostrando {len(visibles)}"
        )
        return len(visibles)

    nuevos = []
    for evento in todos:
        if evento["id"] in ids_vistos:
            continue
        ids_vistos.add(evento["id"])
        nuevos.append(evento)

    for evento in nuevos:
        eventos_guardados.append(evento)

    ultimos_nuevos = len(nuevos)
    return len(nuevos)


def actualizar(_frame):
    try:
        cantidad = sincronizar_eventos()
        if cantidad:
            agregar_estado(f"API OK: {cantidad} evento(s) nuevo(s)")
        else:
            agregar_estado("API OK: sin eventos nuevos")
    except ConnectionError as exc:
        agregar_estado(f"Error API: {exc}")
    except Exception as exc:
        agregar_estado(f"Error inesperado: {exc.__class__.__name__}")

    ax_barras.clear()
    ax_linea.clear()
    ax_tabla.clear()
    ax_metricas.clear()

    tipos = Counter(e["tipo"] for e in eventos_guardados)
    nombres = list(tipos.keys()) or ["Sin datos"]
    cantidades = list(tipos.values()) or [0]

    ax_barras.bar(nombres, cantidades, color="#1565C0")
    ax_barras.set_title("Eventos por tipo (HTTP, UI, CLICK...)")
    ax_barras.set_ylabel("Cantidad")
    ax_barras.tick_params(axis="x", rotation=25)
    ax_barras.grid(axis="y", linestyle="--", alpha=0.35)

    ultimos = list(eventos_guardados)[-30:]
    eje_x = list(range(1, len(ultimos) + 1))
    serie = list(range(1, len(ultimos) + 1))
    acumulado = []
    suma = 0
    for _ in ultimos:
        suma += 1
        acumulado.append(suma)

    ax_linea.plot(eje_x, serie, marker="o", color="#2E7D32", label="Eventos")
    ax_linea.plot(eje_x, acumulado, color="#EF6C00", linewidth=2, label="Acumulado")
    ax_linea.set_title("Actividad reciente en el banco")
    ax_linea.set_xlabel("Ultimos eventos")
    ax_linea.set_ylabel("Conteo")
    ax_linea.legend(loc="upper left")
    ax_linea.grid(True, linestyle="--", alpha=0.35)

    ax_tabla.axis("off")
    filas = [
        [e["fecha"], e["tipo"], e["accion"], e["canal"]]
        for e in list(eventos_guardados)[-8:][::-1]
    ]
    if not filas:
        filas = [["-", "Sin datos", "-", "-"]]

    tabla = ax_tabla.table(
        cellText=filas,
        colLabels=["Fecha", "Tipo", "Accion", "Origen"],
        loc="center",
        cellLoc="center",
    )
    tabla.auto_set_font_size(False)
    tabla.set_fontsize(8)
    tabla.scale(1, 1.45)
    ax_tabla.set_title("Ultimos eventos desde la API")

    total = len(eventos_guardados)
    origenes = Counter(e["canal"] for e in eventos_guardados)
    origen_top = origenes.most_common(1)[0][0] if origenes else "-"

    ax_metricas.axis("off")
    ax_metricas.text(0.02, 0.90, "Dashboard NeoApp en tiempo real", fontsize=15, weight="bold")
    ax_metricas.text(0.02, 0.76, f"Base API: {NEOAPP_API_BASE}", fontsize=8)
    ax_metricas.text(0.02, 0.68, f"Eventos: {NEOAPP_API_EVENTOS}", fontsize=8)
    ax_metricas.text(0.02, 0.54, f"Eventos en pantalla: {total}", fontsize=12)
    ax_metricas.text(0.02, 0.40, f"Nuevos en ultima lectura: {ultimos_nuevos}", fontsize=12)
    ax_metricas.text(0.02, 0.26, f"IDs unicos vistos: {len(ids_vistos)}", fontsize=12)
    ax_metricas.text(0.02, 0.12, f"Origen mas frecuente: {origen_top}", fontsize=12)

    y = 0.02
    for mensaje in list(mensajes_estado)[:3]:
        ax_metricas.text(0.02, y, mensaje[:95], fontsize=8, color="#555555")
        y -= 0.06

    fig.suptitle("Eventos del banco — NeoApp API", fontsize=18, weight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.94])


if __name__ == "__main__":
    agregar_estado("Iniciando dashboard NeoApp")
    fig = plt.figure(figsize=(14, 8))
    grid = fig.add_gridspec(2, 2, height_ratios=[1.05, 1])
    ax_barras = fig.add_subplot(grid[0, 0])
    ax_linea = fig.add_subplot(grid[0, 1])
    ax_tabla = fig.add_subplot(grid[1, 0])
    ax_metricas = fig.add_subplot(grid[1, 1])

    FuncAnimation(fig, actualizar, interval=INTERVALO_MS, cache_frame_data=False)
    plt.show()
