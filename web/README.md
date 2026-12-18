# COMMALAGA · Web y defensa de Carol y Eddy

[Abrir la web publicada](https://commalaga-malaga-sevilla-defensa.divinepheasant2.chatgpt.site) · Acceso privado en la cuenta propietaria.

Web estática completa del análisis de movilidad Málaga–Sevilla. Integra la exploración, la documentación y una propuesta de defensa conjunta de 30 minutos. No requiere servidor de datos ni servicios de mapas externos.

## Abrir y presentar

- La versión publicada sirve `dist/index.html`.
- `dist/downloads/COMMALAGA-Proyecto-Completo.html` se puede guardar y abrir directamente, sin conexión. Incluye mapas, datos, imágenes, fuentes, notebooks y 13 descargas pequeñas. Los enlaces a fuentes, GitHub y al paquete Python necesitan Internet.
- El botón **Presentar** abre 12 capítulos, reloj, notas, navegación y acceso directo a la demo. El PDF y el Markdown contienen el mismo guion. Los tiempos se ajustan mediante ensayo.
- El paquete Python incluye la aplicación Streamlit del proyecto; esta web reúne su análisis y defensa.

## Dónde está cada parte

| Ruta | Responsabilidad |
| --- | --- |
| `dist/index.html` | Estructura, controles y secciones |
| `dist/css/site.css` | Identidad, composición y adaptación a pantallas |
| `dist/js/utils.js` | Selección, medias, formatos y CSV |
| `dist/js/maps.js` | Límites DERA, conexiones y navegación SVG |
| `dist/js/charts.js` | Gráficos con unidades y etiquetas |
| `dist/js/app.js` | Estado común, documentación y descargas |
| `dist/js/defense.js` | Guion, presentación y demostraciones |
| `dist/js/data.js` | Instantánea exportada de Python |
| `dist/js/defense-data.js` | Texto y tiempos del guion |
| `dist/downloads/` | HTML autónomo, PDF, CSV, notebooks y paquete Python |
| `scripts/` | Exportación y generación reproducible |
| `tests/` | Contratos de datos, interacción local y estructura |

## Qué muestran los datos

471.893 filas horarias agregadas de Transportes, cuatro fechas de marzo de 2023, 149 zonas y 209 municipios DERA. Las agrupaciones `_AM` se mantienen. La dependencia usa todos los destinos interzonales publicados, incluidos los externos. Los indicadores y horas son medias diarias sobre dos observaciones por tipo de día.

No se infieren personas únicas, modos, billetes, transbordos, rutas ni demanda futura. Los grupos de KMeans y Ward son exploratorios. La versión DERA descargada en 2026 no acredita límites históricos de 2023. Las definiciones, fuentes y SHA-256 están en el manifiesto y en los manuales de la web.

## Regenerar y comprobar

Los archivos preparados ya están incluidos: para abrir la web no hay que instalar dependencias. Para regenerarlos, se utiliza el proyecto Python de la carpeta superior del repositorio. Las cuatro fotografías aprobadas están incluidas; no es necesario recuperar el HTML de referencia.

Dependencias de generación: Python, pandas 2.2.3, numpy 2.3.5, geopandas 1.2.1, scikit-learn 1.8.0, beautifulsoup4 4.14.2, mistune 3.2.0 y reportlab. El exportador admite dependencias locales en `.deps`.

```bash
python scripts/exportar.py
python scripts/crear_guion.py
python scripts/empaquetar.py
node --test tests/datos.test.cjs
python tests/estructura.py
```

La prueba de interacción utiliza un DOM simulado local, sin navegador ni red:

```bash
npm install --prefix .test-deps --no-audit --no-fund jsdom@26.1.0 prettier@3.5.3
node tests/interface.cjs
```

## Validación y límites de la entrega

- Nueve pruebas semánticas de datos: sumas horarias/diarias, filtros, agrupaciones, candidatos ML, CSV y reparto de tiempos.
- Interacciones comprobadas en DOM local tanto para la web modular como para la copia autónoma: provincias, tres mapas, vacío, candidatos, notebooks, manuales, presentación y galería.
- Enlaces locales, integridad de secciones y sintaxis de todos los scripts comprobados.
- Núcleo Python: 27 pruebas y 269/272 sentencias cubiertas (98,9 %) según [el CI del repositorio](https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/actions/runs/50165644099). Esa cifra no cubre toda la web.
- La apertura en el navegador cloud fue bloqueada por la revisión automática de autorización. La inspección visual de esta reconstrucción queda pendiente; las comprobaciones del DOM no la sustituyen.
- Se incluyen medidas de accesibilidad; no se declara una certificación WCAG.

## Identidad y autoría

Referencia visual: el HTML indicado por Eddy. Logotipo original, Manrope, verde lima `#8CCD00`, petróleo `#0F5C5C` y tinta `#0B2836`, fotografías y portada luminosa. Los créditos y licencias están en `dist/assets/ATRIBUCIONES.md` y en la galería.

La implementación es asistida por IA. El guion y el reparto conjunto se proponen para adaptar y ensayar entre Carol y Eddy; no acreditan contribuciones realizadas ni aprobación de Carol. El historial y la defensa deben reflejar aportaciones reales.
