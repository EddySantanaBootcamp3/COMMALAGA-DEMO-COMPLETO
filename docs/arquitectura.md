# Arquitectura y mapa del código

| Parte | Archivo | Qué hace |
|---|---|---|
| Configuración | config.py | Fechas, provincias, capitales y rutas |
| Entrada pipeline | app.py | Ejecuta descargas y procesamiento |
| Adquisición | src/commalaga/acquisition.py | Caché, hashes, SQL, correspondencia territorial y manifiesto |
| Contrato | src/commalaga/validation.py | Tipos, claves, ausentes y valores imposibles |
| Indicadores | src/commalaga/analysis.py | Medias, dependencia, comparación y CSV |
| ML | src/commalaga/clustering.py | Variables, escalado, KMeans/Ward y evaluación interna |
| Mapa | src/commalaga/visualization.py | Contornos y flechas locales, sin servicios externos |
| Aplicación | streamlit_app.py | Controles, tablas, gráficos y descarga |
| Identidad | ui.py y assets | Logo, fotos, tipografía y composición |
| Evidencias | notebooks, informes, tests | EDA, resultados y pruebas ejecutadas |

Se elige una aplicación Python con funciones compartidas, sin base de datos, servidor Node ni API propios. Las dos provincias cambian mediante configuración, sin duplicar la lógica.

La instantánea versionada es el contrato entre pipeline y aplicación. La app la verifica y no descarga archivos nacionales durante la demo. Las bibliotecas de datos no dependen de Streamlit. Las pruebas usan datos de ejemplo claramente separados y una comprobación de integración sobre datos reales.

La entrada streamlit_app.py selecciona una pantalla de views/. Cada pantalla tiene una función render con argumentos explícitos. Las funciones de cálculo permanecen en src/commalaga y no importan Streamlit. ui.py y assets/identity.css concentran los componentes de identidad.
