# Método y criterios de negocio

## Preguntas

1. ¿Qué zonas concentran más viajes hacia la capital y merecen un estudio de servicio?
2. ¿Qué proporción de las salidas interzonales de cada zona termina en la capital?
3. ¿Cómo cambian esas medias entre los laborables y domingos observados?
4. ¿Qué perfiles similares se pueden agrupar para plantear estudios diferenciados?

Los usuarios previstos son analistas y planificadores de movilidad. La utilidad es **priorizar investigaciones**, no decidir frecuencias, inversiones o rutas sin costes, capacidad, horarios ni modo de transporte.

## Datos

Fuente: matrices Viajes municipales v2 de Transportes. Se descargan cuatro archivos nacionales y se suman los segmentos de distancia, actividad, residencia, renta, edad y sexo a nivel fecha–origen–destino–hora. Son segmentos legítimos: no se eliminan por compartir la misma clave reducida.

Se conservan filas cuyo origen o destino tiene prefijo 29 o 41. Así se dispone de todas las salidas nacionales y de las entradas a las zonas estudiadas. Las salidas intrazonales se excluyen del denominador de dependencia. El dato publicado no es una persona única ni permite inferir modo o motivo laboral de todos los viajes.

## Territorio

DERA aporta los límites oficiales de los 209 municipios. La relación INE–MITMA vincula cada municipio con su zona observacional. Se disuelven los polígonos de municipios de una misma zona y se conservan sus miembros. No se elimina el sufijo `_AM`, no se reparte el flujo por población y no se asigna a un municipio aislado la dependencia de su grupo.

Para visualización se simplifica a **100 metros en EPSG:25830**, preservando topología, y se exporta en EPSG:4326. Los flujos parten de puntos interiores representativos. Las conexiones rectas no son trayectos por carretera. El mapa no depende de OpenStreetMap, teselas o un servicio de rutas y sigue visible sin Internet.

## Cálculos

- Salidas diarias medias: suma de viajes a otras zonas / número de fechas observadas del tipo elegido.
- Hacia la capital: suma de viajes a la capital desde otra zona / mismas fechas.
- Dependencia: 100 × hacia capital / salidas interzonales hacia **todos** los destinos, incluidos externos a la provincia.
- Regla de candidatos dormitorio: dependencia ≥ umbral elegido. Es una heurística descriptiva, no una clasificación laboral oficial.
- Cambio: 100 × (media domingo − media laborable) / media laborable.
- Si un denominador es cero, el porcentaje es ausente, no cero ni infinito.
- El ranking usa medias diarias y no sumas de periodos de longitud distinta. Los empates comparten posición mínima.

## Muestra y límites

Dos laborables (1 y 2 de marzo de 2023) y dos domingos (5 y 12). La etiqueta «Festivo / domingo» identifica domingos, no todos los festivos autonómicos, locales o nacionales. No se infieren calendarios de cada municipio.

Es una muestra histórica acotada para una demo reproducible, no una descripción de diciembre de 2026. La cartografía y las tablas territoriales se descargaron en diciembre de 2026; no se dispone de una versión histórica DERA de marzo de 2023. El manifiesto declara esa diferencia. No se mezclan las metodologías previas y posteriores a julio de 2025.

Cuatro días no permiten estimar estacionalidad ni causalidad. Las cifras no están validadas con aforos externos. Viajes no equivale a demanda de autobús: no se calculan billetes, transbordos, ahorro económico, emisiones ni tiempos de viaje inventados.

## ML

Se compara KMeans con Ward para k=2…5, sobre dependencia laboral, cambio de todas las salidas, entradas/salidas y log(1+salidas). La capital y las filas incompletas se excluyen. StandardScaler evita que el volumen domine por su escala.

Se selecciona mayor silueta y se documentan Davies–Bouldin, codo de KMeans y ARI entre semillas. No hay etiquetas objetivo: se ajustan agrupamientos exploratorios, no se comunica accuracy ni se simula un train/test supervisado. La silueta seleccionada sobre la propia muestra tiene optimismo de selección; la estabilidad ARI no sustituye validación temporal o de negocio. La siguiente mejora es repetir con semanas y estaciones independientes y contrastar los perfiles con operadores.

El ranking depende del volumen; la dependencia, de una proporción. Se muestran ambos para que una zona pequeña y dependiente no se confunda con un corredor de gran demanda.
