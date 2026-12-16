# Fuentes de las mallas reales

Seis programas de Ingeniería de Sistemas y de Software de universidades
nacionales peruanas, incluida la propia UNAJ.
Estos datos van en el informe y en el artículo.

| Archivo | Universidad | Documento | Enlace | Consultado |
|---|---|---|---|---|
| `UNAP_Puno_Ing_Sistemas_2023.csv` | Universidad Nacional del Altiplano (Puno) | Plan de estudios de Ingeniería de Sistemas | https://transparencia.unap.edu.pe/web/wp-content/uploads/2023/12/PLAN-DE-ESTUDIOS-INGENIERIA-DE-SISTEMAS.pdf | 2026-12-15 |
| `UNAJ_Juliaca_Ing_Software_Sistemas.csv` | Universidad Nacional de Juliaca | Plan de estudios de Ingeniería de Software y Sistemas, currícula 02 (vigente) | Portal académico de la UNAJ (consulta del plan por ciclos) | 2026-12-16 |
| `UNI_Lima_Ing_Sistemas_2018.csv` | Universidad Nacional de Ingeniería (Lima) | Plan de estudios de Ingeniería de Sistemas 2018, v01 | https://www.fiis.uni.edu.pe/images/contenidos/esc-ingenieria-sistemas/documentos/PLAN-ESTUDIOS-INGENIERIA-SISTEMAS-2018-v01_-_VERSION_01-pages-1-4.pdf | 2026-12-15 |
| `UNAC_Callao_Ing_Sistemas_2023.csv` | Universidad Nacional del Callao | Plan curricular P13 del programa de Ingeniería de Sistemas, 2023 | https://unac.edu.pe/wp-content/uploads/documentos/dugac/mallas_curriculares/pregrado/2023/P13%20-%20PLAN%20CURRICULAR%20DEL%20PROGRAMA%20DE%20ESTUDIOS%20DE%20INGENIER%C3%8DA%20DE%20SISTEMAS_.pdf | 2026-12-15 |
| `UNSCH_Huamanga_Ing_Sistemas.csv` | Universidad Nacional de San Cristóbal de Huamanga (Ayacucho) | Currículo P35 de Ingeniería de Sistemas | https://enlinea.unsch.edu.pe/licenciamiento/MV1.%20Curr%C3%ADculo%20P35%20Ing%20de%20Sistemas.pdf | 2026-12-15 |
| `UNSLG_Ica_Ing_Sistemas_2021.csv` | Universidad Nacional San Luis Gonzaga (Ica) | Plan de estudios P35, 2021 | https://unica.edu.pe/sistemas/info/estudios/2021/P35%20-%20Plan%202021.pdf | 2026-12-15 |

## Criterios aplicados en la transcripción

El mismo criterio en las cinco mallas; descríbalo así en el informe.

1. **Fuente de los prerrequisitos:** la tabla de requisitos del plan de estudios
   oficial. Un curso sin requisito declarado se transcribe sin prerrequisitos.
2. **Códigos:** los del propio plan de estudios.
3. **Electivos:** se incluyen como cursos del ciclo en que aparecen, con sus
   prerrequisitos declarados. Van marcados con «(E)» o «(electivo)» en el nombre.
4. **Requisitos por créditos acumulados** (por ejemplo «más de 100 créditos»):
   **no se representan**, porque el modelo relaciona cursos con cursos. Afecta a
   UNSCH (IS246, IS453, AD451, IS543, IS546) y a UNI (SI901, que además exige
   160 créditos).
5. **Requisitos con varios cursos:** se tratan como conjunción, es decir, todos
   obligatorios. En la UNI el plan los separa con «/» y aquí se interpretan como
   «y».
6. **Prerrequisitos alternativos («A o B»):** no se encontró ninguno en estas
   cinco mallas.
7. **Referencias a cursos inexistentes:** se omiten. En la UNI, el plan cita
   `GE807` y `SI905` como prerrequisitos de `SI085` y `SI095`, pero esos códigos
   no figuran como asignaturas; se conservó solo el prerrequisito válido.

## Verificación pendiente del equipo

Las transcripciones se hicieron leyendo los PDF oficiales. **Compruébelas contra
el documento fuente antes de entregar**: que no falte ningún curso, que los
ciclos coincidan y que cada prerrequisito esté bien asignado. El software
detecta inconsistencias internas (códigos inexistentes, ciclos imposibles,
prerrequisitos circulares), pero no puede saber si un dato se copió mal.

Incidencias ya detectadas al transcribir, que conviene revisar en la fuente:

- **UNAC:** el documento usa el código `ISEE402` para dos asignaturas distintas
  en la tabla de horas (Programación Orientada a Objetos II y Base de Datos II).
  Aquí se usó `ISEE401` para POO II, siguiendo la tabla del plan curricular.
  Además, el plan declara 58 asignaturas y la transcripción tiene 66, porque
  incluye los doce electivos E1 a E4.
- **UNSLG (Ica):** el plan tiene errores de numeración de ciclos en la tabla de
  prerrequisitos (el ciclo VII aparece dos veces).
- **UNAJ:** se usa la **currícula 02**, la vigente, que es la que contiene
  Estructuras Discretas I (070234). El portal también publica la currícula 01,
  anterior, que no debe confundirse con esta. Los códigos de los electivos
  llevan en el portal un sufijo de ciclo (`0702E1|7`); aquí se conserva solo el
  código (`0702E1`) y el ciclo va en su propia columna.
- **UNSCH:** la malla aparece desordenada en el PDF; los ciclos se dedujeron de
  la serie del código (100 impar = I, 100 par = II, etc.).
