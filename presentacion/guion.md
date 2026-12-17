# Defensa individual · 30 minutos

Presentador: **Eddy Santana Batista**. Abrir la presentación HTML o PDF antes de empezar. Mostrar primero el valor de negocio, después el proceso y por último el código.

| Tiempo | Contenido | Apoyo |
|---|---|---|
| 0–6 min | Pregunta de negocio, volumen frente a dependencia y resultados de ambas provincias | Diapositivas 1–3, 5–7 |
| 6–15 min | Fuentes, muestra, agregación, territorios _AM, denominadores y ML | Diapositivas 4 y 8; notebooks |
| 15–20 min | Demo en directo: mapa, comparativa, segmentos y CSV | App local |
| 20–26 min | Código y pruebas: explicar decisiones y mostrar un test | Diapositivas 9–11 y enlaces al código |
| 26–30 min | Mejoras, límites y preguntas | Diapositiva 12 |

## Demo ensayada

1. Ejecutar ABRIR-WINDOWS.bat y comprobar `http://localhost:8501` antes de exponer.
2. Málaga, laborable, Top 5, umbral 40 %. Mostrar mapa, ranking, dependencia y CSV.
3. Cambiar a domingo y explicar la media sobre dos fechas.
4. Sevilla, Comparativa: elegir Dos Hermanas y enseñar las cuatro observaciones.
5. Machine Learning: explicar las cuatro variables, escalado y candidato seleccionado.
6. Fuentes y método: mostrar municipios de una zona _AM y el manifiesto.
7. Volver al guion y abrir la función de dependencia y su test mediante los enlaces fijos.

Si falla la conexión a Internet, la app, los datos, los notebooks y el PDF siguen disponibles en la copia local. Si falla el proceso de Streamlit, usar el PDF y los CSV como respaldo y reiniciar la app; no presentar el PDF como una demo interactiva.

## Preguntas que conviene preparar

- ¿Son personas, viajes o pasajeros? Viajes estimados oficiales; no personas únicas ni un modo concreto.
- ¿Por qué cuatro días? Muestra histórica deliberada y pequeña. Ampliar antes de generalizar.
- ¿Qué significa _AM? Agrupación territorial; sus viajes no se reparten artificialmente.
- ¿Por qué incluir destinos externos? Para no inflar la dependencia de la capital.
- ¿Por qué ML no supervisado? No hay etiquetas de verdad para clasificar zonas dormitorio.
- ¿Qué significa silueta de 0,31? Separación interna moderada; no 31 % de acierto.
- ¿Qué hizo la IA? Implementación asistida y generación de material; el proceso y su validación están documentados.
- ¿Qué decisión de negocio permite? Priorizar corredores para estudiar servicio; faltan capacidad, horarios, modos y costes para recomendar inversiones.

Los enlaces de código son permanentes a una versión concreta. Explicar el motivo de cada cálculo; no leer la función completa línea por línea.
