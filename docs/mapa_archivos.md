# Dónde está cada parte del proyecto

| Pregunta | Archivo para abrir | Qué explica |
|---|---|---|
| ¿Dónde se cambian fechas y capitales? | config.py | Configuración central |
| ¿Cómo descargo y limpio? | app.py y src/commalaga/acquisition.py | Caché, reintentos, agregación y unión DERA |
| ¿Qué datos acepto? | src/commalaga/validation.py | Contrato y errores |
| ¿Cómo calculo la dependencia? | src/commalaga/analysis.py | Denominador, medias y comparación |
| ¿Cómo entreno y evalúo ML? | src/commalaga/clustering.py | Variables, escalado, KMeans/Ward y métricas |
| ¿Cómo dibujo el mapa? | src/commalaga/visualization.py | Contornos y flechas locales |
| ¿Dónde empieza la aplicación? | streamlit_app.py | Carga de datos, controles y elección de pantalla |
| ¿Dónde está cada pantalla? | views/*.py | Explorador, comparación, ML, fuentes y defensa |
| ¿Dónde cambio el aspecto? | ui.py y assets/identity.css | Portada, fuentes y componentes |
| ¿Dónde están los resultados? | informes y notebooks | Tablas, hallazgos y EDA ejecutado |
| ¿Qué demuestra que funciona? | tests y .github/workflows | Casos límite y comprobación remota |
| ¿Cómo preparo la exposición? | presentacion/guion.md | Negocio, proceso, demo, código y preguntas |

Las funciones de análisis no importan Streamlit. Las pantallas solo organizan la presentación de los resultados; no repiten las fórmulas. Los scripts generan documentos desde los mismos datos, evitando editar cifras manualmente.

Para empezar a entender el código: `municipal_metrics` → `compare_days` → `cluster_profiles` → `views/explorer.py` → `streamlit_app.py`. Los enlaces de la presentación abren las funciones en un commit fijo.
