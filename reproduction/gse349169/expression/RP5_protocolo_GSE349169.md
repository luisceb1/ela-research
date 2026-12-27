# RP5 · Contraste externo en GSE349169
27 de diciembre de 2026 · Proyecto ELA · Luis Cebrián Fraile

Versión 1, fijada tras revisar los metadatos de GEO y ENA y antes de consultar la matriz de expresión, los fragmentos o los recuentos de RP5 de esta serie. Es un plan interno, sin registro público. El filtro se eligió en un análisis exploratorio anterior y queda fijado para esta prueba.

## Pregunta y unidad

¿Aumenta la tasa de fragmentos seleccionados de RP5 al reducir TDP-43 en motoneuronas humanas de cuatro líneas nuevas para este análisis? GSE349169, PRJNA1537506. Cada línea CTRL1, CTRL3, CTRL4 y CTRL5 aporta una biblioteca para cada condición. Comparación primaria TARDBP siRNA frente a Scramble siRNA dentro de línea. Comparaciones secundarias FUS, SFPQ y Untreated frente a Scramble. Conservar todas, sin elegir el control según el resultado. No hay un brazo de estrés oxidativo ni medición separada de soma y neuritas.

## Medición fijada

- Objetivo ENSG00000284707 (RP5-1090P18.1, AC079781.5). Aplicar sin cambios el lector paired.cpp y el criterio v50_no_top del trabajo precedente. Exigir en una lectura del par dos ventanas exactas de 31 bases separadas al menos diez posiciones, específicas de RP5 en los transcriptomas GENCODE 28, 44 y 50. Excluir el par si tiene siquiera una ventana del conjunto de 16 que cruza la unión seleccionada de ENST00000641784 en v44, límite 932. Apartar pares ambiguos. No seleccionar isoformas nuevas.
- Mismo número de pares por biblioteca. Muestrear un millón al inicio y un millón al final de cada una de las cuatro tandas de secuenciación de cada muestra. Ocho millones por biblioteca, 160 millones en total. Agregar los cuatro archivos de cada GSM antes del análisis. La unidad de comparación es la línea, nunca la tanda. Si faltase un archivo, reintentar o recuperar el mismo intervalo mediante otra fuente. Si no se completa la comparación primaria de las cuatro líneas se declara incompleta.
- La selección por posición puede sesgar la medición. Examinar por separado los dos extremos. No reemplazar el análisis principal por otro filtro ni por la matriz publicada. Si hay una imposibilidad técnica se documentará y no se presentará una alternativa como resultado prefijado.

## Regla de decisión

- Medida principal R = media de las cuatro tasas de RP5 por millón en TARDBP dividida por la media de las cuatro tasas en Scramble. Peso igual para cada línea. Sin pseudocuentas. Mostrar también diferencias por línea y R al retirar una línea cada vez. Si el control global es cero o alguna línea carece de coincidencias en ambos brazos, declarar cobertura insuficiente para una réplica consistente.
- Concordancia direccional consistente solo si R > 1, al menos tres de las cuatro diferencias individuales son positivas, y los cuatro cocientes de omisión son calculables y > 1. Si R > 1 sin cumplir lo demás, tendencia frágil. Si R es igual o inferior a 1, no se reproduce el aumento. Los empates no cuentan como aumentos. Esta regla resume estabilidad descriptiva, sin implicar significación.
- Intercambiar las dos etiquetas dentro de cada línea en las 16 combinaciones posibles. Informar la fracción de diferencias medias iguales o superiores a la observada en la dirección prevista y la de diferencias absolutas al menos tan grandes. Con cuatro líneas el mínimo unilateral es 1/16. No afirmar confirmación estadística al 5 %, causalidad o especificidad clínica.
- Aplicar la misma regla a FUS, SFPQ y Untreated frente al mismo control. Comparar TARDBP directamente con FUS y con SFPQ antes de hablar de selectividad. Que otros brazos fallen no demuestra especificidad.
- Sensibilidades descriptivas predefinidas para RP5 con el filtro inicial (all), filtro v50 sin exclusión, no_top sin v50 y solo unión destacada (top2). Informar ASNS por solapamiento. Revisar la reducción del objetivo en la matriz de autores si hay anotación inequívoca. No excluir líneas según esa comprobación.

## Huellas SHA-256 de los insumos fijados
    f3d2d4e0f6eeb1385298375516437cd791680f2cdac2743a8aac776b962efad4  paired.cpp
    1a335298f2b80e98e2005e20d9b1f4d3b696ee744c2d952134953866fe8b0a3b  work/index
    5fbb22a3fd58c4ddc245dc7c01f8206d12740fe77140a3357e78639e68837e61  work/key50
    6f220fc4db5a5ae5515b4c9db4295b3add7968e1830769d086b4198d3fb32d52  work/target
    f45708600bfa28443422d5a88e5ea8100fe8f9c31918747d78c9d4f3951a4245  design.tsv
