"""Prueba de humo de la interfaz: ejecuta app.py completa con un Streamlit simulado.

No sustituye a la prueba manual en el navegador, pero detecta errores de Python
(nombres mal escritos, importaciones rotas, ramas que fallan) sin abrir la interfaz.
"""
import os
import subprocess
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
STUB = Path(__file__).resolve().parent / "stub"

GUION = """
import runpy, sys
sys.argv = ['app.py']
runpy.run_path('app.py', run_name='__main__')
print('APP_OK')
"""


def _correr(modo):
    env = dict(os.environ)
    env["PYTHONPATH"] = os.pathsep.join([str(STUB), str(RAIZ)])
    env["STUB_MODO"] = modo
    return subprocess.run([sys.executable, "-c", GUION], cwd=RAIZ, env=env,
                          capture_output=True, text=True, timeout=300)


def test_app_se_ejecuta_con_valores_por_defecto():
    r = _correr("a")
    assert "APP_OK" in r.stdout, r.stderr[-3000:]


def test_app_se_ejecuta_con_controles_activados():
    """Botones pulsados, casillas marcadas y cursos seleccionados."""
    r = _correr("b")
    assert "APP_OK" in r.stdout, r.stderr[-3000:]
