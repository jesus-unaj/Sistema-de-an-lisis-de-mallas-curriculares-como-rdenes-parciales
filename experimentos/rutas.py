from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DATOS = RAIZ / "datos"
MALLAS = DATOS / "mallas"          # mallas reales transcritas por el equipo
EJEMPLO = DATOS / "ejemplo"        # malla ficticia de demostración
RESULTADOS = RAIZ / "resultados"
FIGURAS = RAIZ / "figuras"


def csv_de_mallas():
    """Mallas reales si existen; si no, la malla ficticia (y se avisa)."""
    reales = sorted(MALLAS.glob("*.csv"))
    if reales:
        return reales, True
    return sorted(EJEMPLO.glob("*.csv")), False
