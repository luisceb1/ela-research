# AARS1, SYNE1 y BEAN1 · Contraste en GSE349169
27 de diciembre de 2026 · Proyecto ELA · Versión 1

Plan interno guardado antes de calcular los resultados de estos tres candidatos. No hay registro público. El equipo ya analizó RP5 en estas bibliotecas y conoce la bajada de TARDBP y STMN2 en la matriz. Los listados previos de coincidencias contienen BEAN1 como objetivo auxiliar. No se trata de un estudio ciego. No se usarán datos clínicos privados.

## Diseño

Comparar TARDBP siRNA con Scramble dentro de CTRL1, CTRL3, CTRL4 y CTRL5. Los brazos FUS, SFPQ y sin tratar se comparan por separado con Scramble, sin elegir controles por resultado. Comparar TARDBP con FUS y con SFPQ como descripción. Los 80 archivos SRR representan 20 muestras GSM y cuatro líneas. Reunir por muestra el primer y último millón de pares de cada uno de sus cuatro archivos, ocho millones por muestra. Analizar los extremos por separado como sensibilidad. Anotar ausencias y ceros por separado. Sin descartar líneas por el resultado.

## Medidas

1. **AARS1.** Buscar las dos uniones crípticas AL y AR y la canónica AB del evento AARS_2. Mostrar (AL+AR)/(AL+AR+2AB). Para hablar de señal bilateral robusta dentro de una muestra exigir al menos dos pares en cada borde, AB ≥100 y canónica de STMN2 SB ≥30. Para el contraste direccional de la fracción, exigir esa cobertura de AB y SB en ambos brazos de cada línea. Señalar si el apoyo bilateral aparece en al menos tres líneas tratadas con aumento de fracción. El control positivo de respuesta será la fracción de STMN2 S0/(S0+SB). Una reducción experimental no reproduce por sí sola el subgrupo lumbar de pacientes sin S0. Mostrar también cuántos pares distintos respaldan AL o AR y cuántos ambos.
2. **SYNE1.** Para el contraste local y distal usar L=(A+B+B2)/2 y log2[(L+0,5)/(D+0,5)]. Exigir A, B o B2 (al menos una de estas dos últimas) y D conjuntamente en cada muestra de la comparación. Si falla la cobertura de cualquier línea, limitar el resultado a factibilidad y recuentos, sin estimar un efecto de grupo. Si es evaluable, mostrar el cambio medio emparejado en escala log2, recuentos locales y distales por separado y comprobar si la dirección es positiva. No implica que las uniones estén en una misma molécula.
3. **BEAN1.** Hipótesis de descenso en célula completa, según la referencia de Dargan. Medida principal, pares específicos del gen en GENCODE 28, 44 y 50 recuperados de los listados del estudio precedente. Exigir recuento positivo en ambos brazos por línea. Sensibilidad con 28 y 44, por extremo y con suma de regiones exónicas de la matriz publicada. No permite probar redistribución, identidad de isoforma ni efecto en neuritas.

Uniones GRCh38 en events.tsv, intrones inclusivos de una base de origen. Se buscarán coincidencias exactas con al menos 16 bases a cada lado en un mismo extremo, ambas orientaciones, un voto por par y unión. Sensibilidad con 12 bases por lado. Comprobar si las firmas principales tienen una coincidencia continua en el genoma. Una coincidencia de secuencia no equivale a un alineamiento único ni acredita por sí sola un transcrito completo.

## Interpretación

Para cada medida evaluable, dirección consistente si el cambio agregado va en la dirección esperada, al menos tres de cuatro líneas concuerdan y se mantiene al retirar cualquiera. Para BEAN1 usar el cociente de medias de tasas. Para AARS1 y SYNE1 la media de diferencias emparejadas. Indicar las 16 inversiones de etiquetas con diferencias tan extremas como la observada en la dirección prevista y en valor absoluto. Son descripciones sin ajuste por selección previa ni multiplicidad. Con cuatro líneas no cabe alcanzar el 5 % unilateral exacto. Ninguna alternativa sustituirá a la prueba principal. Contrastar como auxiliares los recuentos exónicos de los tres genes y de los controles mediante mediana de cocientes y por total. No inferir causalidad, utilidad clínica ni especificidad de enfermedad.
