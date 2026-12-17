# Organización de la versión individual

**Responsable único: Eddy Santana Batista**, para las dos provincias y todos los entregables. La distribución conjunta con Carol se conserva en COMMALAGA-SEVILLA; esta copia no cambia aquella planificación ni su Jira.

| Bloque | Rama | Resultado | Dificultad |
|---|---|---|---|
| Descarga, validación y cartografía | datos | Instantánea oficial con trazabilidad | Alta: unidades, fuentes y agrupaciones |
| Indicadores y ML | analisis | Medias, dependencia, comparación y segmentos | Alta: denominadores e interpretación |
| Identidad e interfaz | diseno | Streamlit y portada fieles a COMMALAGA | Media: adaptar composición y controles |
| Pruebas | calidad | Casos aislados, datos reales y recorrido de app | Media/alta: fallos silenciosos |
| Manuales y defensa | documentacion | Dossier, guion, presentación y enlaces | Media: explicar con evidencia |
| Recorrido Málaga | malaga | Fuentes → limpieza → EDA → app → ML → defensa | Misma lógica, 58 zonas |
| Recorrido Sevilla | sevilla | Fuentes → limpieza → EDA → app → ML → defensa | Misma lógica, 91 zonas |
| Entrega | main | Integración comprobada | Revisión final |

Las ramas de bloque conservan su punto de integración; la entrega completa está en main, malaga y sevilla. Los archivos se agrupan por función dentro de las carpetas. No hay ramas «dentro» de otra rama: cada rama apunta a una versión del repositorio completo.

## Tareas y evidencias

Se conservan 8 bloques de Málaga, 8 de Sevilla y 6 transversales. Todos están asignados a Eddy. `tareas.json` contiene identificador, objetivo, responsable, rama y archivo de evidencia; `tareas_jira.csv` facilita una importación voluntaria sin tocar el Jira compartido. Las Issues enlazan la implementación terminada y distinguen la revisión personal que debe hacer el presentador.

La versión de referencia está implementada y probada. Comprenderla y ensayar la defensa no se da por hecho: se documenta como preparación humana para presentar.

## Flujo para cambios posteriores

Elegir una tarea, actualizar main y crear una rama corta a partir de ella. Cambiar una función o pantalla, revisar el diff, ejecutar las pruebas y abrir una PR hacia main. Actualizar la documentación si cambia el significado de una métrica. No se programan commits diarios ni se fabrican fechas.
