# python.final — Análisis bancario y API NeoApp

Proyecto integrador: scripts en Python que consumen la API del banco, generan gráficas (Matplotlib / Plotly) y reportes HTML/PDF.

## Requisitos

- Python 3.10+
- Backend NeoApp en `http://localhost:8080`

## Instalación

```bash
cd "ejercicio practico python"
pip install -r requirements.txt
```

## Scripts principales

| Script | Descripción |
|--------|-------------|
| `probar_conexion.py` | Prueba la API |
| `reporte_final_api.py` | Genera entregable en `entregable/` |
| `ejercicio.py` | Reporte histórico (PNG, HTML, PDF) |
| `banco_tiempo_real_api.py` | Dashboard en vivo |
| `mostrar_graficas_banco.py` | Muestra gráficas en ventanas |
| `neoapp_api.py` | Cliente HTTP reutilizable |

## API

- Base: `http://localhost:8080/neoappapi`
- Eventos: `http://localhost:8080/neoappapi/v1/eventos`

## Ecosistema completo

Este repositorio es el módulo **Python**. La app web React (**dechifrom-corregido**) y el backend Java comparten la misma API. Ver documentación ampliada en el README del proyecto React si lo tienes en el mismo equipo.

## Equipo

Proyecto académico — NeoApp / banca simulada.
