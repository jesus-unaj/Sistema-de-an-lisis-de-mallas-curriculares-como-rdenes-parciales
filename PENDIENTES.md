# Lo que falta hacer a mano

Todo lo demás del Proyecto 4 está hecho. Esta lista es lo que el equipo debe
completar, porque son datos que el software no puede inventar.

## 1. Mallas reales — HECHO, falta verificarlas

Ya hay cinco mallas reales transcritas en `datos/mallas/`, con sus fuentes y los
criterios de transcripción en `datos/mallas/FUENTES.md`.

**Lo que falta es comprobarlas contra el PDF oficial**: que no falte ningún
curso, que los ciclos coincidan y que cada prerrequisito esté bien asignado. El
software detecta inconsistencias internas, no un dato mal copiado. En FUENTES.md
están anotadas las incidencias ya detectadas (códigos repetidos en la UNAC,
numeración de ciclos en la UNSLG, orden del PDF en la UNSCH).

Si añaden o corrigen alguna malla, vuelvan al paso 2.

## 2. Regenerar resultados y documentos

```bash
python -m experimentos.run_todo    # recalcula tablas y figuras (2-3 min)
python -m docs.generar_todo        # rehace los cinco documentos
python -m docs.generar_poster      # rehace el póster
```

Las cifras de los documentos salen de los archivos de `resultados/`, así que
después de esto todo queda coherente entre sí. **Los tiempos dependen de la
máquina**: los que hay ahora son los de la máquina donde se desarrolló.

## 3. Datos del equipo

Abran cada documento en Word y busquen `[[` con Ctrl+B. Son **85 marcadores en
rojo** repartidos así: artículo 24, informe 24, manual 21, cuaderno 9 y memoria 7.
Cubren:

- Nombres, apellidos, rol y correo institucional de los cuatro integrantes
  (informe, artículo, manual, memoria, póster).
- URL del repositorio y del video.
- Entorno de ejecución: procesador, memoria, sistema operativo y versiones
  (informe § IV, artículo § IV-D, cuaderno § 2).
- Declaración de uso de IA: qué herramienta, para qué y quién revisó cada parte
  (informe, anexo C; artículo, sección final).

## 4. Capturas de pantalla

El manual de usuario tiene **15 huecos** marcados para capturas, y el póster uno. Ejecuten `streamlit run app.py` y capturen cada pantalla indicada.

## 5. Repositorio y video

- Suban el proyecto a GitHub o GitLab con commits de **todos** los integrantes.
- Fijen las versiones que faltan en `requirements.txt` con `pip freeze`.
- Graben el video de demostración (máximo 5 minutos): funcionalidades
  principales, un caso de validación mínima y la ejecución de un experimento.
- El archivo en Zenodo con DOI es opcional y suma en la rúbrica.

## 6. Antes de entregar

- Abran cada documento en Word y actualicen los índices: Ctrl+E, luego F9.
- Exporten a PDF los que el enunciado pide así (informe, manual, memoria,
  cuaderno, póster y artículo).
- **Confirmen el tamaño del póster con el docente**: el enunciado dice A0
  (84,1 × 118,9 cm) en un punto y 90 × 120 cm en otro; la plantilla es de
  90 × 120.
- Verifiquen que `pytest` pasa y que la interfaz funciona en la computadora que
  usarán en la sustentación.
- Repasen que cada integrante pueda explicar cualquier fórmula y cualquier
  función del código: el docente puede preguntarle a cualquiera.
