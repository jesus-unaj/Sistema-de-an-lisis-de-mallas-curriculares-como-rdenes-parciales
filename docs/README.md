# Documentos del proyecto

Todos los documentos se generan a partir de los resultados reales del software,
de modo que no hay cifras transcritas a mano. Si cambian los datos o se vuelven
a ejecutar los experimentos, basta regenerarlos.

```bash
python -m experimentos.run_todo   # 1) recalcula resultados/ y figuras/
python -m docs.generar_todo       # 2) rehace los documentos con esas cifras
python -m docs.generar_poster     # 3) rehace el póster (necesita python-pptx)
```

| Script | Salida | Entregable |
|---|---|---|
| `generar_informe.py` | `Informe_academico_final.docx` | 2. Informe académico final |
| `generar_manual.py` | `Manual_de_usuario.docx` | 3. Manual de usuario |
| `generar_memoria.py` | `Memoria_descriptiva.docx` | 4. Memoria descriptiva |
| `generar_poster.py` | `Poster.pptx` | 5. Póster |
| `generar_cuaderno.py` | `Cuaderno_validacion_experimentos.docx` | 6. Cuaderno de validación |
| `generar_articulo.py` | `Articulo_IEEE.docx` | 7. Artículo |

Los documentos salen a `docs/salida/`.

## Después de generar

1. Ábralos en Word y actualice los índices: Ctrl+E y luego F9.
2. Busque los textos **en rojo y entre corchetes dobles**: son los datos que debe
   completar el equipo (nombres, enlaces, capturas, entorno de ejecución).
3. Exporte a PDF los que el enunciado pide en ese formato.
