# Accesibilidad: criterios, evidencias y límites

Objetivo de diseño: criterios relevantes de WCAG 2.2 AA, con referencia al marco EN 301 549 para servicios TIC. No se declara certificación ni cumplimiento legal integral. La aplicabilidad de una norma depende del servicio y del responsable de su publicación.

Fuentes oficiales:

- W3C, [WCAG 2.2](https://www.w3.org/TR/WCAG22/).
- W3C, [contraste mínimo 1.4.3](https://www.w3.org/WAI/WCAG22/Understanding/contrast-minimum.html).
- ETSI, [EN 301 549 V3.2.1](https://www.etsi.org/deliver/etsi_en/301500_301599/301549/03.02.01_60/en_301549v030201p.pdf), referencia que incorpora criterios WCAG 2.1 para contenido web. No se confunde esa versión con WCAG 2.2.

## Evidencias implementadas

| Aspecto | Implementación | Verificación |
|---|---|---|
| Contraste textual | Texto oscuro sobre fondos claros y botones con texto claro sobre verde oscuro | Fórmula de luminancia relativa, informes/contraste.csv |
| Uso del color | Unidades, etiquetas, formas y tablas acompañan al color | Inspección de configuración y contenido |
| Acceso a datos | Tablas y CSV para mapa, comparativa y segmentos | Tests de exportación y recorrido Streamlit |
| Foco | Borde visible en enlaces, botones e inputs | CSS; comprobación manual pendiente en navegador del equipo real |
| Controles | Nombres visibles, botones de al menos 44 px | Código y AppTest |
| Movimiento | Sin animaciones automáticas y respeto a reduced-motion | CSS |
| Errores | Mensajes claros por integridad o ausencia, sin trazas al usuario | AppTest y casos de validación |
| Reflujo | Portada adaptada por media query; columnas nativas Streamlit | Implementación revisada, ensayo visual 390 px/200 % pendiente |

Para texto normal se usa el umbral 4,5:1 y para texto grande 3:1. El contraste no es el brillo del monitor. No se obliga al usuario a modificar su pantalla para leer el contenido.

## Revisión que debe hacerse antes de entregar

Recorrer todo con Tab, Shift+Tab, Enter y flechas. Comprobar foco y orden. Probar zoom al 200 %, ventana estrecha y lector de pantalla en las tablas. Los gráficos Plotly complejos pueden necesitar ayuda del lector, por lo que la tabla constituye la alternativa de consulta.

No se ha podido abrir el servidor de este entorno en el navegador remoto: conexión rechazada en la sesión de referencia. Por tanto no se afirma una auditoría visual en ese navegador ni una prueba completa con tecnologías de apoyo. Las pruebas automatizadas de Streamlit comprueban ejecución, pero no sustituyen esa comprobación.
