from nucleo import (es_reflexiva, es_simetrica, es_antisimetrica, es_transitiva,
                    es_irreflexiva, detectar_ciclo)


def test_propiedades_casos_conocidos():
    cadena = [[0, 1, 0], [0, 0, 1], [0, 0, 0]]       # 0->1->2
    assert es_irreflexiva(cadena) and es_antisimetrica(cadena)
    assert not es_transitiva(cadena) and not es_reflexiva(cadena)
    cerrada = [[0, 1, 1], [0, 0, 1], [0, 0, 0]]
    assert es_transitiva(cerrada)
    sim = [[1, 1], [1, 1]]
    assert es_simetrica(sim) and es_reflexiva(sim) and not es_antisimetrica(sim)


def test_detectar_ciclo():
    assert detectar_ciclo([[1], [2], []]) is None
    c = detectar_ciclo([[1], [2], [0]])
    assert c is not None and c[0] == c[-1] and len(c) == 4
    assert detectar_ciclo([[0]]) == [0, 0]               # lazo
