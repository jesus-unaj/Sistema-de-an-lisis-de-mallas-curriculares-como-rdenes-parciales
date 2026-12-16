"""Genera todos los documentos del proyecto.

    python -m docs.generar_todo
"""
from . import (generar_articulo, generar_cuaderno, generar_guion_video,
               generar_informe, generar_manual, generar_memoria)


def main():
    print("Generando documentos en docs/salida/:")
    generar_informe.main()
    generar_manual.main()
    generar_memoria.main()
    generar_cuaderno.main()
    generar_articulo.main()
    generar_guion_video.main()
    print("Listo. Ábralos en Word y actualice los índices con Ctrl+E, F9.")


if __name__ == "__main__":
    main()
