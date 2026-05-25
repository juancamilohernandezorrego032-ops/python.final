"""
Cliente HTTP para la API NeoApp del banco.

URLs por defecto:
  - Base:    http://localhost:8080/neoappapi
  - Eventos: http://localhost:8080/neoappapi/v1/eventos

Variables de entorno:
  NEOAPP_API_BASE     -> URL base (sin barra final)
  NEOAPP_API_EVENTOS  -> URL completa de eventos (opcional)
"""

from __future__ import annotations

import os
from datetime import datetime
from typing import Any

import requests

NEOAPP_API_BASE = os.getenv("NEOAPP_API_BASE", "http://localhost:8080/neoappapi").rstrip("/")
NEOAPP_API_EVENTOS = os.getenv(
    "NEOAPP_API_EVENTOS",
    f"{NEOAPP_API_BASE}/v1/eventos",
).rstrip("/")

TIMEOUT_SEGUNDOS = float(os.getenv("NEOAPP_API_TIMEOUT", "8"))

CLAVES_LISTA = (
    "data",
    "datos",
    "movimientos",
    "transacciones",
    "transactions",
    "results",
    "items",
    "value",
    "eventos",
)


def _extraer_lista(payload: Any) -> list:
    if isinstance(payload, list):
        return payload

    if isinstance(payload, dict):
        for clave in CLAVES_LISTA:
            valor = payload.get(clave)
            if isinstance(valor, list):
                return valor

        for valor in payload.values():
            if isinstance(valor, list):
                return valor

        return [payload]

    return []


def _formatear_fecha(valor: Any) -> str:
    texto = str(valor or "").strip()
    if not texto:
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    limpio = texto.replace("Z", "+00:00")
    try:
        dt = datetime.fromisoformat(limpio)
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    except ValueError:
        return texto[:19] if len(texto) >= 19 else texto


def _recortar(texto: str, maximo: int = 42) -> str:
    texto = (texto or "").strip()
    if len(texto) <= maximo:
        return texto or "-"
    return texto[: maximo - 3] + "..."


def normalizar_evento(item: dict) -> dict | None:
    """Adapta un evento de /v1/eventos al formato usado por el dashboard."""
    if not isinstance(item, dict):
        return None

    evento_id = item.get("id")
    if evento_id is None:
        return None

    return {
        "id": int(evento_id),
        "tipo": str(item.get("tipo") or "EVENTO").strip().upper(),
        "accion": _recortar(str(item.get("accion") or "Sin accion"), 50),
        "fecha": _formatear_fecha(item.get("fechaEvento")),
        "canal": str(item.get("origen") or "API").strip(),
        "ruta": _recortar(str(item.get("ruta") or "/"), 30),
        "usuario": str(item.get("usuario") or "-").strip() or "-",
        "metodo": str(item.get("metodoHttp") or "-").strip(),
        "detalle": _recortar(str(item.get("detalle") or ""), 60),
        "valor": 1.0,
        "recibido": datetime.now(),
    }


def consultar_url(url: str) -> tuple[int | None, Any | None, str | None]:
    """GET a una URL. Devuelve (status_code, json, error)."""
    try:
        respuesta = requests.get(url, timeout=TIMEOUT_SEGUNDOS)
        status = respuesta.status_code
        if status >= 400:
            return status, None, f"HTTP {status}"

        try:
            return status, respuesta.json(), None
        except ValueError:
            return status, None, "Respuesta no es JSON valido"
    except requests.exceptions.RequestException as exc:
        return None, None, str(exc)


def verificar_conexion() -> dict[str, dict]:
    """Comprueba base y eventos; util para probar_conexion.py."""
    rutas = {
        "base": NEOAPP_API_BASE,
        "eventos": NEOAPP_API_EVENTOS,
        "gastos": f"{NEOAPP_API_BASE}/v1/gastos",
        "usuarios": f"{NEOAPP_API_BASE}/v1/usuarios",
    }

    resultado = {}
    for nombre, url in rutas.items():
        status, payload, error = consultar_url(url)
        items = _extraer_lista(payload) if payload is not None else []
        resultado[nombre] = {
            "url": url,
            "ok": status == 200 and error is None,
            "status": status,
            "error": error,
            "cantidad": len(items) if isinstance(items, list) else 0,
        }
    return resultado


def obtener_eventos() -> list[dict]:
    """Obtiene y normaliza todos los eventos desde /v1/eventos."""
    status, payload, error = consultar_url(NEOAPP_API_EVENTOS)
    if error or payload is None:
        raise ConnectionError(
            f"No se pudo leer eventos ({NEOAPP_API_EVENTOS}): {error or 'sin datos'}"
        )
    if status != 200:
        raise ConnectionError(f"Eventos respondio HTTP {status}")

    items = _extraer_lista(payload)
    eventos = []
    for item in items:
        normalizado = normalizar_evento(item)
        if normalizado:
            eventos.append(normalizado)

    eventos.sort(key=lambda e: (e["fecha"], e["id"]))
    return eventos
