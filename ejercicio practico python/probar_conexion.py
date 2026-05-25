"""
Prueba rapida de conexion con la API NeoApp.

Uso:
    python probar_conexion.py
"""

from neoapp_api import (
    NEOAPP_API_BASE,
    NEOAPP_API_EVENTOS,
    obtener_eventos,
    verificar_conexion,
)


def main():
    print("=== Conexion API NeoApp ===\n")
    print(f"Base:    {NEOAPP_API_BASE}")
    print(f"Eventos: {NEOAPP_API_EVENTOS}\n")

    estado = verificar_conexion()
    for nombre, info in estado.items():
        marca = "OK" if info["ok"] else "FALLO"
        print(f"[{marca}] {nombre}")
        print(f"       URL: {info['url']}")
        print(f"       HTTP: {info['status']}")
        if info["error"]:
            print(f"       Error: {info['error']}")
        else:
            print(f"       Registros: {info['cantidad']}")
        print()

    try:
        eventos = obtener_eventos()
        print(f"Eventos normalizados: {len(eventos)}")
        if eventos:
            ultimo = eventos[-1]
            print(
                f"Ultimo evento -> id={ultimo['id']} tipo={ultimo['tipo']} "
                f"accion={ultimo['accion'][:40]}"
            )
        print("\nConexion lista. Ejecuta: python banco_tiempo_real_api.py")
    except ConnectionError as exc:
        print(f"Error al leer eventos: {exc}")


if __name__ == "__main__":
    main()
