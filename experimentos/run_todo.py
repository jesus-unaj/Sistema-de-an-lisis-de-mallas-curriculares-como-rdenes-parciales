"""Un solo comando que regenera todas las tablas (CSV) y figuras (PNG, 300 dpi):

    python -m experimentos.run_todo
"""
from . import run_experimentos as ex
from . import figuras as fg
from .rutas import FIGURAS, RESULTADOS


def main():
    FIGURAS.mkdir(exist_ok=True)
    RESULTADOS.mkdir(exist_ok=True)
    r = ex.ejecutar_todo()
    if not r["h2"]["datos_reales"]:
        print("AVISO: no hay mallas reales en datos/mallas/; se usó la malla FICTICIA de ejemplo.")
    m, res = r["mallas"][0]          # primera malla: Hasse y Warshall
    fg.figura_warshall(m)
    fg.figura_hasse(m, res)
    fg.figura_ordenes(r["ordenes"])
    fg.figura_tiempos(r["barrido_n"])
    fg.figura_densidad(r["barrido_densidad"])
    v = r["validacion"]
    print(f"Validación: {int(v['coincide'].sum())}/{len(v)} casos coinciden.")
    print("Tablas en resultados/ y figuras en figuras/.")


if __name__ == "__main__":
    main()
