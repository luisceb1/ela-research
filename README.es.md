# ELA Research — investigación computacional reproducible

[English](README.md) · [Explorador público](https://www.cebr.xyz/ela) · [Hallazgos](https://www.cebr.xyz/ela/hallazgos) · [Hitos](docs/MILESTONES.md)

Proyecto independiente dirigido por Luis Cebrián Fraile, asistido por IA, dedicado a las consecuencias transcriptómicas de la pérdida de función nuclear de TDP-43, con especial atención a STMN2 y UNC13A. Utiliza fuentes públicas y preserva los resultados negativos y sus limitaciones. No se ha demostrado una nueva diana terapéutica, rescate neuronal funcional o beneficio clínico.

## Situación a 30 de diciembre de 2026

- STMN2: reproducción técnica de seis bibliotecas de un único experimento; un control contrastado en otro servidor.
- STMN2 y UNC13A: auditoría de 16 bibliotecas de un estudio publicado, con soporte de las uniones crípticas y limitaciones de cobertura e independencia.
- Cinco genes: análisis descriptivo de STMN2, UNC13A, KALRN, RAP1GAP y SYT7 en tejido y modelos celulares. La respuesta parcial de determinadas uniones a una intervención experimental no prueba rescate funcional ni restauración de TDP-43.
- MATR3: resultados de perturbación controlada y resultados negativos en la comparación tisular estudiada.
- AARS1: el [análisis completo de GSE349169](reproduction/gse349169/REPORT.md) encontró soporte de ambos bordes crípticos en cuatro líneas neuronales con reducción de TDP-43; cinco registros de pares abarcaron ambos bordes en tres líneas. Una línea quedó por debajo del umbral canónico fijado (99/100), por lo que no se estimó el efecto primario de las cuatro líneas. El evento ya estaba publicado y estos cultivos no son una validación independiente en pacientes.
- La [auditoría de proteína AARS1](reports/aars1-protein-20261230/REPORT.md) observó descensos de abundancia total en tablas publicadas, sin identificar por ello una proteína críptica ni demostrar el mecanismo. En una comparación seleccionada, exigir una disminución habría excluido HDGFL2, pese a la evidencia publicada de péptidos crípticos; las tablas no verifican independientemente la identidad de los fragmentos.
- Tras la pausa del 17 de diciembre, el propietario solicitó estos análisis concretos. Las vías previamente cerradas mantienen sus condiciones; no se programa ningún experimento, gasto o contacto por esta actualización.

Consulta [evidencia vigente](docs/CURRENT_FINDINGS.md), [hitos](docs/MILESTONES.md), [guía de reproducción](docs/ENGLISH_GUIDE.md), [arquitectura](docs/ARCHITECTURE.md) y [catálogo de experimentos](research/catalog/README.md). El [plan de publicación](publications/RELEASE_PLAN.md) distingue entre resultados internos, candidatos editoriales y publicaciones aprobadas.

Como referencia metodológica para una posible fase futura de diseño molecular, véase el [preprint oncológico de Shuravin](https://doi.org/10.5281/zenodo.25833927). Sus moléculas son predicciones para dianas oncológicas, sin evidencia aportada aquí de eficacia en ELA. Una simulación o un filtro de propiedades no demuestra actividad biológica ni llegada al cerebro. El proyecto emplea una licencia restrictiva que debe revisarse antes de reutilizar código, estructuras o datos.

Los informes históricos originales no se han modificado. No es una guía de tratamiento ni una herramienta diagnóstica.

[Versión histórica española anterior a esta consolidación](https://github.com/luisceb1/ela-research/blob/7acf2c8e8a2af724c7fb074789249a76c8751948/README.es.md).
