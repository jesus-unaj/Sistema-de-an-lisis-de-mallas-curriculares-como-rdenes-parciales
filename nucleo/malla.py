"""Carga de la malla desde CSV y representación como matriz y grafo dirigido."""
import csv
import re
from dataclasses import dataclass


class MallaError(ValueError):
    """Error de formato o de consistencia en la malla."""


@dataclass
class Malla:
    nombre: str
    codigos: list          # codigos[i] = código del curso i
    nombres: dict          # código -> nombre del curso
    ciclos: dict           # código -> ciclo (semestre nominal)
    prereq: dict           # código -> lista de códigos prerrequisito directos

    def __post_init__(self):
        self.idx = {c: i for i, c in enumerate(self.codigos)}

    @property
    def n(self):
        return len(self.codigos)

    def aristas(self):
        """Pares (i, j): el curso i es prerrequisito directo del curso j."""
        return [(self.idx[p], self.idx[c])
                for c in self.codigos for p in self.prereq[c]]

    def ady(self):
        """Lista de adyacencia: ady[i] = cursos que tienen a i como prerrequisito."""
        g = [[] for _ in range(self.n)]
        for i, j in self.aristas():
            g[i].append(j)
        return g

    def pred(self):
        """pred[j] = prerrequisitos directos del curso j."""
        g = [[] for _ in range(self.n)]
        for i, j in self.aristas():
            g[j].append(i)
        return g

    def matriz(self):
        """Matriz booleana A (lista de listas de 0/1): A[i][j] = 1 si (i, j) está en R."""
        A = [[0] * self.n for _ in range(self.n)]
        for i, j in self.aristas():
            A[i][j] = 1
        return A

    def advertencias(self):
        """Prerrequisitos cuyo ciclo nominal no es anterior al del curso."""
        av = []
        for c in self.codigos:
            for p in self.prereq[c]:
                if self.ciclos[p] >= self.ciclos[c]:
                    av.append(f"{p} (ciclo {self.ciclos[p]}) es prerrequisito de "
                              f"{c} (ciclo {self.ciclos[c]})")
        return av

    @staticmethod
    def desde_aristas(n, aristas, nombre="grafo"):
        """Malla sintética con n cursos v0..v(n-1) y las aristas dadas."""
        cods = [f"v{i}" for i in range(n)]
        prereq = {c: [] for c in cods}
        for i, j in aristas:
            prereq[cods[j]].append(cods[i])
        return Malla(nombre, cods, {c: c for c in cods}, {c: 1 for c in cods}, prereq)


_SEP = re.compile(r"[;|/,]")
COLUMNAS = ("curso", "nombre", "ciclo", "prerrequisitos")


def cargar_csv(ruta, nombre=None):
    """Lee una malla con columnas: curso, nombre, ciclo, prerrequisitos.

    Los prerrequisitos se separan con ';' (también se aceptan '|', '/' y ',').
    Si un curso tiene varios, se toman todos (conjunción).
    """
    with open(ruta, newline="", encoding="utf-8-sig") as f:
        lector = csv.DictReader(f)
        faltan = [c for c in COLUMNAS if c not in (lector.fieldnames or [])]
        if faltan:
            raise MallaError(f"Faltan columnas en el CSV: {', '.join(faltan)}")
        filas = list(lector)
    if not filas:
        raise MallaError("El CSV no contiene cursos.")
    codigos, nombres, ciclos, prereq = [], {}, {}, {}
    for k, fila in enumerate(filas, start=2):
        cod = (fila["curso"] or "").strip()
        if not cod:
            raise MallaError(f"Línea {k}: código de curso vacío.")
        if cod in prereq:
            raise MallaError(f"Línea {k}: curso duplicado '{cod}'.")
        try:
            ciclos[cod] = int(fila["ciclo"])
        except (TypeError, ValueError):
            raise MallaError(f"Línea {k}: ciclo no numérico para '{cod}'.")
        nombres[cod] = (fila["nombre"] or cod).strip()
        prereq[cod] = [p.strip() for p in _SEP.split(fila["prerrequisitos"] or "")
                       if p.strip()]
        codigos.append(cod)
    for c in codigos:
        vistos = []
        for p in prereq[c]:
            if p not in prereq:
                raise MallaError(f"'{c}' exige '{p}', que no existe en la malla.")
            if p == c:
                raise MallaError(f"'{c}' se exige a sí mismo (relación no irreflexiva).")
            if p not in vistos:
                vistos.append(p)
        prereq[c] = vistos
    return Malla(nombre or str(ruta), codigos, nombres, ciclos, prereq)
