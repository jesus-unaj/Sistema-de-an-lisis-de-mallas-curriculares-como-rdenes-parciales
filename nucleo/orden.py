"""Estructura del orden: minimales, maximales, niveles, cadena y anticadena máximas."""


def _bits(m):
    while m:
        b = m & -m
        yield b.bit_length() - 1
        m ^= b


def orden_topologico(ady):
    """Orden topológico de Kahn; None si hay un ciclo."""
    n = len(ady)
    grado = [0] * n
    for vec in ady:
        for v in vec:
            grado[v] += 1
    cola = [i for i in range(n) if grado[i] == 0]
    for u in cola:
        for v in ady[u]:
            grado[v] -= 1
            if grado[v] == 0:
                cola.append(v)
    return cola if len(cola) == n else None


def minimales(ady):
    """Cursos sin prerrequisitos."""
    tiene = [False] * len(ady)
    for vec in ady:
        for v in vec:
            tiene[v] = True
    return [i for i, t in enumerate(tiene) if not t]


def maximales(ady):
    """Cursos que no habilitan a ningún otro."""
    return [i for i, vec in enumerate(ady) if not vec]


def niveles(ady):
    """Semestre más temprano de cada curso: 1 + longitud del camino más largo que lo precede."""
    orden = orden_topologico(ady)
    niv = [1] * len(ady)
    for u in orden:
        for v in ady[u]:
            if niv[u] + 1 > niv[v]:
                niv[v] = niv[u] + 1
    return niv


def cadena_mas_larga(ady):
    """Cadena de mayor número de cursos (ruta crítica); su tamaño es el mínimo de semestres."""
    orden = orden_topologico(ady)
    n = len(ady)
    largo = [1] * n
    previo = [-1] * n
    for u in orden:
        for v in ady[u]:
            if largo[u] + 1 > largo[v]:
                largo[v] = largo[u] + 1
                previo[v] = u
    fin = max(range(n), key=lambda i: largo[i])
    cadena = []
    while fin != -1:
        cadena.append(fin)
        fin = previo[fin]
    return cadena[::-1]


def anticadena_maxima(filas):
    """Anticadena máxima de R+ (cursos sin dependencia mutua).

    Por Dilworth, su tamaño es n - ν, con ν el emparejamiento máximo en el grafo
    bipartito (copia de salida, copia de entrada) con una arista por cada par de R+.
    Se calcula con el algoritmo de Kuhn y se extrae con el teorema de König.
    """
    n = len(filas)
    vec = [list(_bits(f)) for f in filas]
    pareja_der = [-1] * n          # pareja_der[v] = u emparejado con v
    pareja_izq = [-1] * n

    def aumentar(u, visto):
        pila = [(u, iter(vec[u]))]
        camino = []                # pares (u, v) tentativos
        while pila:
            x, it = pila[-1]
            avanzo = False
            for v in it:
                if visto[v]:
                    continue
                visto[v] = True
                if pareja_der[v] == -1:
                    camino.append((x, v))
                    for a, b in camino:
                        pareja_der[b] = a
                        pareja_izq[a] = b
                    return True
                camino.append((x, v))
                pila.append((pareja_der[v], iter(vec[pareja_der[v]])))
                avanzo = True
                break
            if not avanzo:
                pila.pop()
                if camino:
                    camino.pop()
        return False

    nu = 0
    for u in range(n):
        if aumentar(u, [False] * n):
            nu += 1

    # König: Z = vértices alcanzables desde izquierdos libres por caminos alternantes
    zi = [False] * n
    zd = [False] * n
    pila = [u for u in range(n) if pareja_izq[u] == -1]
    for u in pila:
        zi[u] = True
    while pila:
        u = pila.pop()
        for v in vec[u]:
            if not zd[v] and pareja_izq[u] != v:
                zd[v] = True
                w = pareja_der[v]
                if w != -1 and not zi[w]:
                    zi[w] = True
                    pila.append(w)
    # cobertura mínima de vértices = (L \ Z) ∪ (R ∩ Z); la anticadena son los
    # cursos con ninguna de sus dos copias en la cobertura
    anticadena = [v for v in range(n) if zi[v] and not zd[v]]
    return anticadena


def es_orden_parcial(filas):
    """Comprueba que R* = R+ ∪ identidad es reflexiva, antisimétrica y transitiva."""
    n = len(filas)
    rstar = [f | (1 << i) for i, f in enumerate(filas)]
    reflexiva = all((rstar[i] >> i) & 1 for i in range(n))
    antisim = all(not ((rstar[i] >> j) & 1 and (rstar[j] >> i) & 1)
                  for i in range(n) for j in range(i + 1, n))
    trans = all((rstar[j] & ~rstar[i]) == 0
                for i in range(n) for j in _bits(rstar[i]))
    return reflexiva and antisim and trans
