# Requisitos y criterios de aceptación

Origen: briefing «Análisis de Movilidad — Sevilla & Málaga», notas dictadas por Eddy de los consejos de David y decisiones de Eddy para esta copia individual. Entrega indicada: 27/01/2027.

| ID | Origen | Requisito | Evidencia y aceptación |
|---|---|---|---|
| B01 | Briefing | Pipeline Python con datos reales de origen-destino | app.py descarga matrices oficiales, valida y genera manifiesto |
| B02 | Briefing | Configurar fechas y provincias | config.py concentra fechas y capitales |
| B03 | Briefing | Selección Málaga/Sevilla | Control Provincia; recorrido probado en ambas |
| B04 | Briefing | Selección laborable/festivo y comparación | Tipo de día y sección Comparativa; fechas explícitas |
| B05 | Briefing | Top N ajustable | Slider y ranking ordenado por media diaria |
| B06 | Briefing | Umbral dormitorio ajustable | Dependencia mínima; regla y denominador documentados |
| B07 | Briefing | Mapa con flechas proporcionales | Contornos DERA, flechas hacia capital y volumen por grosor |
| B08 | Briefing | Ranking de viajes a capital | Barras, tabla y CSV con la misma selección |
| B09 | Briefing | Porcentajes y tarjetas | Métricas superiores, porcentajes y candidatos en tabla |
| B10 | Briefing | Dispersión y cambios de ranking | Comparativa, línea de igualdad y posiciones |
| B11 | Briefing | Exportación CSV | Descargas por selección, horas, comparación y segmentos |
| B12 | Briefing | App Streamlit | streamlit run streamlit_app.py |
| D01 | Consejos David | Orientación a resultados y negocio | informes/resultados.md y metodología distinguen uso y límites |
| D02 | Consejos David | Machine Learning justificable | KMeans/Ward, silueta, codo, Davies–Bouldin y ARI |
| D03 | Consejos David | Tests aislados y cobertura | tests e informes/cobertura.json; mínimo configurado 85 % del núcleo |
| D04 | Consejos David | Código sencillo y documentado | Módulos pequeños, comentarios en español y mapa de archivos |
| D05 | Consejos David | Diccionario y fuentes enlazadas | docs/diccionario_datos.csv, fuentes.md y manifiesto |
| D06 | Consejos David | Manuales de usuario y diseño | docs/manual_usuario.md y manual_diseno.md |
| D07 | Consejos David | Accesibilidad documentada | docs/accesibilidad.md; comprobaciones y límites sin certificar cumplimiento total |
| D08 | Consejos David | Demo estable y cambio en directo | Instantánea local y protocolo en presentacion/guion.md |
| D09 | Consejos David | Negocio, proceso y explicación del código | Guion y enlaces permanentes de defensa |
| D10 | Adaptación individual | 30 minutos | 26 min de explicación de Eddy y 4 min de preguntas |
| P01 | Decisión Eddy | Identidad visual original | Logo SVG, Manrope, paleta y fotos recuperados del ZIP original |
| P02 | Decisión Eddy | Recorridos por provincia bajo un responsable | docs/reparto.md, Issues y ramas malaga/sevilla/main |
| P03 | Decisión Eddy | Referencia y futura copia | docs/copia_aprendizaje.md; no atribución de historial ficticio |
| P04 | Decisión Eddy | Sin commits diarios programados | No hay workflow programado ni automatización de commits |

## Cambios de alcance corregidos

SIMA, librería Andalucía Quick Data, proximidad a hospitales/colegios, tiempos de viaje, transbordos y app móvil no son obligaciones de este briefing. No se incluyen cifras ficticias para esas funciones. La referencia de NOMMON orienta la calidad y utilidad, sin afirmar patrocinio ni candidatura en el producto.

## Revisión humana final

Eddy debe revisar la interpretación de «festivo» usando los domingos observados, el tamaño de muestra, la atribución visual y la demostración en el equipo real. El código no sustituye esa revisión ni certifica aprobación de David.
