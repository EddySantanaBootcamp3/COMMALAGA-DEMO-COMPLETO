# Auditoría de la versión individual

Comprobación del 17 de diciembre de 2026. Entorno: Python 3.12.16, Linux.

## Resultado comprobado

- **27 pruebas aprobadas**, incluidas ambas provincias y todas las pantallas de Streamlit.
- **98,90 % de cobertura de sentencias del núcleo Python**: 269 de 272 sentencias. Umbral configurado: 85 %.
- Casos aislados: tipos y ausentes, fechas, horas, duplicados, destinos externos, base cero, caché y descargas fallidas, agregación y agrupaciones territoriales, comparación, mapa y ML.
- Regresión del calendario: reordenar fechas no invierte laborables y domingos.
- Aplicación: provincia, día, Top N, selección vacía con umbral 100 y cinco pantallas, con la instantánea real.
- Dos notebooks ejecutados con siete celdas de código y tres figuras por provincia; salidas reales de IPython en proceso, sin servidor Jupyter.
- 471.893 filas, cuatro fechas, 209 municipios y 149 zonas MITMA. SHA-256 verificados; sin zonas locales de flujo sin cartografía.
- Formato del código comprobado con Black. Enlaces locales, ejecución de notebooks y números de páginas PDF comprobados por scripts/comprobar_entrega.py.
- Dossier de tres páginas y presentación PDF de doce páginas renderizados e inspeccionados; identidad, fuentes y resultados coherentes.

La cobertura se limita a src/commalaga. No mide CSS, todos los scripts ni conformidad WCAG. AppTest comprueba ejecución; no certifica apariencia, zoom o lector de pantalla. Se conserva una advertencia de deprecación de anyio/pytest del entorno, sin fallo de pruebas.

## Validación remota

**GitHub Actions aprobado:** [ejecución 50165644099](https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/actions/runs/50165644099) sobre el commit `ab90a5021019ca65cb8bc58f84b231b6e879c88d`. Instalación limpia, Black, 27 pruebas, cobertura del 98,90 % y comprobación de entregables correctos. Los metadatos están en `ci_github.json`. La actualización posterior solo registra la evidencia y las tareas; conserva el código verificado.

## Límites materiales

1. Cuatro fechas históricas no permiten estimar movilidad actual ni todos los festivos o estaciones.
2. Cartografía y relaciones territoriales descargadas en 2026, sin réplica histórica DERA de 2023.
3. ML con siluetas moderadas, sin validación externa. ARI entre semillas no demuestra estabilidad temporal.
4. No se ha completado una auditoría de navegador o tecnologías de apoyo sobre esta interfaz. Revisar teclado, zoom, pantalla estrecha y lectura de tablas en el equipo de presentación.
5. No se ha ejecutado Windows ni escrito en C: desde este entorno. El instalador prepara el destino autorizado sin sobrescribir una carpeta con archivos.
6. No se ha publicado una app externa; Streamlit y la presentación se abren en la copia local. No se atribuye a Carol participación ni aprobación de esta versión individual.

## Repetir las comprobaciones

```bash
pytest --cov=commalaga --cov-report=term-missing
python -m black --check src views tests scripts app.py config.py streamlit_app.py ui.py
python scripts/comprobar_entrega.py
```

La defensa requiere comprender los supuestos y ensayar el cambio entre presentación, app y código. Los límites de la muestra y de las verificaciones forman parte del resultado, no se ocultan.
