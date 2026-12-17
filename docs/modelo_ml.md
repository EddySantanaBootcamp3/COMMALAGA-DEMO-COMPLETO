# Ficha de los modelos exploratorios

## Objetivo

Agrupar zonas con patrones de movilidad parecidos para formular preguntas de planificación. No se predice demanda futura ni se clasifica una zona como dormitorio con una verdad observada.

## Unidad y variables

Cada fila es una zona MITMA distinta de la capital. Se usan dependencia de la capital en laborable, cambio porcentual de salidas en domingo, relación entradas/salidas laborable y log(1 + salidas laborables). Las variables se estandarizan con StandardScaler. Se excluyen filas incompletas; no se imputan viajes inexistentes.

## Ajuste y comparación

KMeans: k de 2 a 5, n_init=20, random_state=42. Ward: los mismos valores de k, distancia euclídea sobre los datos estandarizados. Se elige el candidato con mayor silueta, y ante empate se prefiere k menor. El codo, Davies–Bouldin y ARI complementan esa lectura; no son métricas de precisión predictiva.

La estabilidad de KMeans compara las etiquetas del ajuste principal con semillas 7, 21 y 84, n_init=10. ARI mide acuerdo entre particiones, no estabilidad entre años. Ward no depende de una semilla y deja ARI e inercia sin calcular.

## Resultado de esta instantánea

| Provincia | Zonas completas | Candidato | Grupos | Silueta |
|---|---:|---|---:|---:|
| Málaga | 57 | KMeans | 2 | 0,320 |
| Sevilla | 90 | Ward | 5 | 0,311 |

Las etiquetas numéricas solo identifican grupos dentro de cada provincia. El grupo 1 de Málaga no equivale al grupo 1 de Sevilla. Las medianas de variables ayudan a describir cada perfil sin inventar nombres socioeconómicos.

## Validación y límites

Es evaluación interna sobre el mismo conjunto con el que se ajusta. Elegir k por silueta introduce optimismo; no se trata como prueba externa. La muestra contiene cuatro fechas históricas y zonas de tamaños distintos. El siguiente paso es comprobar estabilidad con más periodos y utilidad con personal de planificación y operadores.

Los CSV de informes conservan todos los candidatos y segmentos. El notebook reproduce el ajuste y la app calcula con el mismo código; no hace falta guardar un objeto binario opaco. Las versiones y semillas están fijadas para que el resultado se pueda reconstruir.
