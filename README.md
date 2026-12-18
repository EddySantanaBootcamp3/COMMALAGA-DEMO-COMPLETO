# COMMALAGA · Movilidad Málaga–Sevilla

<img src="assets/logo.svg" alt="COMMALAGA" width="290">

**Eddy Santana Batista · Versión individual completa · Python + Streamlit**

Un observatorio para localizar corredores hacia las capitales, medir dependencia territorial y explorar perfiles de movilidad con datos abiertos. Identidad original COMMALAGA: Manrope, verde lima, petróleo y fotografía luminosa.

**Empieza por [EMPEZAR-AQUI.html](EMPEZAR-AQUI.html)** en la copia descargada: reúne aplicación, resultados, presentación y manuales. En GitHub se muestra su código fuente; ábrelo desde tu ordenador para ver la portada.

## Web completa y defensa conjunta

La [web publicada](https://commalaga-malaga-sevilla-defensa.divinepheasant2.chatgpt.site) integra mapas, gráficos, filtros, ML, fuentes, notebooks, manuales y el guion propuesto de **Carol y Eddy**. Su publicación actual es privada en la cuenta propietaria.

La carpeta [web](web) contiene todos sus archivos y pruebas. Para verla sin conexión, abre [COMMALAGA-Proyecto-Completo.html](web/dist/downloads/COMMALAGA-Proyecto-Completo.html) desde la copia descargada, o ejecuta [ABRIR-WEB.cmd](web/ABRIR-WEB.cmd). En GitHub los HTML se muestran como código fuente.

[Guion conjunto PDF](web/dist/downloads/Guion-Carol-Eddy.pdf) · [Guion editable](web/dist/downloads/Guion-Carol-Eddy.md) · [Manual y estructura de la web](web/README.md).

El guion conjunto es una propuesta para ensayar y adaptar entre ambos. La autoría de esta implementación individual permanece en Eddy; no se atribuyen a Carol tareas realizadas ni aprobación.

## Abrir la aplicación

En Windows, instala Python 3.11 o 3.12 de 64 bits y haz doble clic en **ABRIR-WINDOWS.bat**. La primera instalación necesita Internet; las siguientes aperturas usan los datos locales.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -e ".[dev]"
streamlit run streamlit_app.py
```

Streamlit se abre en `http://localhost:8501`. La web explicativa y de defensa tiene el enlace privado indicado arriba.

## Entregables y navegación

| Qué necesitas | Archivo |
|---|---|
| Aplicación | [streamlit_app.py](streamlit_app.py) y [pantallas](views) |
| Descarga, limpieza y cartografía | [app.py](app.py), [config.py](config.py), [acquisition.py](src/commalaga/acquisition.py) |
| Datos oficiales y SHA-256 | [data/processed](data/processed) |
| EDA ejecutado de cada provincia | [notebooks](notebooks) |
| Resultados y modelos | [informes/resultados.md](informes/resultados.md) |
| Tests y alcance de validación | [tests](tests), [informes/validacion.md](informes/validacion.md) |
| Manual de usuario | [docs/manual_usuario.md](docs/manual_usuario.md) |
| Diseño y accesibilidad | [docs/manual_diseno.md](docs/manual_diseno.md), [docs/accesibilidad.md](docs/accesibilidad.md) |
| Fuentes y diccionario | [docs/fuentes.md](docs/fuentes.md), [docs/diccionario_datos.csv](docs/diccionario_datos.csv) |
| Organización y tareas | [docs/reparto.md](docs/reparto.md), [Issues](https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/issues?q=is%3Aissue) |
| Dossier de entrega | [docs/plan_distribucion.pdf](docs/plan_distribucion.pdf) |
| Presentación con copia PDF | [presentacion](presentacion) |
| Explicación del código | [docs/mapa_archivos.md](docs/mapa_archivos.md), [enlaces de defensa](presentacion/enlaces_codigo.md) |

## Qué muestran los datos

**471.893 filas horarias agregadas**, cuatro fechas de marzo de 2023: 1 y 2, laborables; 5 y 12, domingos. **209 municipios DERA en 149 zonas MITMA**: 58 de Málaga y 91 de Sevilla. Las zonas `_AM` conservan sus municipios agrupados.

| Origen que encabeza su provincia | Hacia la capital en laborable | Dependencia |
|---|---:|---:|
| Alhaurín de la Torre | 43.999,8 viajes/día | 64,7 % |
| Dos Hermanas | 77.582,5 viajes/día | 49,8 % |

Los viajes son estimaciones oficiales publicadas, no personas únicas ni pasajeros de un modo concreto. La dependencia usa **todas las salidas interzonales nacionales**, incluidos los destinos externos. La muestra histórica y las siluetas moderadas del ML requieren contrastes adicionales antes de recomendar inversiones. [Método y límites](docs/metodologia.md).

## Ramas y tareas

`main` contiene la entrega integrada. `datos`, `analisis`, `diseno`, `calidad` y `documentacion` conservan los puntos de integración de sus bloques. `malaga` y `sevilla` permiten continuar cada recorrido provincial desde la entrega completa. Todas pertenecen al trabajo individual de Eddy; las ramas son líneas de desarrollo, no carpetas.

Cada commit incorpora archivos o correcciones reales. El historial registra la construcción de esta copia con asistencia de IA, sin simular jornadas. [Guía Git](docs/guia_git.md) · [Uso de IA y procedencia](docs/uso_ia.md).

## Reproducir el trabajo

```bash
python app.py                         # Reconstruir desde fuentes oficiales
python app.py --offline               # Usar las fuentes ya descargadas
python scripts/generar_informes.py
python scripts/generar_notebooks.py
pytest --cov=commalaga --cov-report=term-missing
```

Reconstruir las descargas nacionales requiere unos 476 MB comprimidos y espacio temporal adicional. La demo incluida no necesita descargarlos. Las dependencias principales tienen versiones fijadas; las pruebas también se ejecutan en [GitHub Actions](https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/actions).

## Carpeta del ordenador

Destino solicitado: `C:\Users\PC\Documents\COMMALAGA-SEVILLA\COMMALAGA-DEMO-COMPLETO`.

El [instalador de Windows](scripts/instalar_en_windows.ps1) prepara esa copia y conserva cualquier destino que ya tenga archivos. Este entorno de ejecución no está conectado al disco C:; la escritura allí y el ensayo de la demo en Windows requieren ejecutar el instalador en ese ordenador.

## Procedencia

Deriva de la [referencia conjunta COMMALAGA-SEVILLA](https://github.com/EddySantanaBootcamp3/COMMALAGA-SEVILLA). El [prototipo de Carol](https://github.com/Leneda/andalucia-mobility-flows) se consultó como antecedente y no se copió su implementación. Esta versión individual conserva esos créditos sin atribuir a Carol su desarrollo ni aprobación. Fuentes, fotos y tipografía mantienen sus atribuciones.

Entrega indicada en el contexto del proyecto: **27 de enero de 2027**. Guion individual de **30 minutos**. La revisión de pantalla, teclado, zoom y defensa corresponde al presentador; no se declara certificación WCAG.

Validación comprobada: **27 pruebas aprobadas y 98,90 % de cobertura del núcleo Python**, también en [GitHub Actions](https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/actions/runs/50165644099). Las 22 tareas implementadas están registradas y cerradas con su evidencia.
