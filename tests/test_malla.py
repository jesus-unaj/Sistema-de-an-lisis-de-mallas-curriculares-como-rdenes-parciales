import os
import tempfile

import pytest

from nucleo import cargar_csv, MallaError

EJEMPLO = os.path.join(os.path.dirname(__file__), "..", "datos", "ejemplo",
                       "malla_ejemplo_ficticia.csv")


def _csv(texto):
    f = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False, encoding="utf-8")
    f.write(texto)
    f.close()
    return f.name


def test_carga_ejemplo():
    m = cargar_csv(EJEMPLO)
    assert m.n == 48
    assert m.advertencias() == []
    A = m.matriz()
    assert len(A) == m.n and sum(map(sum, A)) == len(m.aristas())


def test_prerrequisito_inexistente():
    with pytest.raises(MallaError):
        cargar_csv(_csv("curso,nombre,ciclo,prerrequisitos\nA,A,1,\nB,B,2,Z\n"))


def test_curso_duplicado():
    with pytest.raises(MallaError):
        cargar_csv(_csv("curso,nombre,ciclo,prerrequisitos\nA,A,1,\nA,A,2,\n"))


def test_autoprerrequisito():
    with pytest.raises(MallaError):
        cargar_csv(_csv("curso,nombre,ciclo,prerrequisitos\nA,A,1,A\n"))


def test_columnas_faltantes():
    with pytest.raises(MallaError):
        cargar_csv(_csv("curso,ciclo\nA,1\n"))
