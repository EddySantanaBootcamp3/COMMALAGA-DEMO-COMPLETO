# Manual de usuario

1. Instalar según README y ejecutar `streamlit run streamlit_app.py`.
2. Elegir **Málaga** o **Sevilla** en la barra lateral.
3. Elegir laborable o festivo/domingo. Las fechas efectivas aparecen bajo la portada.
4. En **Explorador**, ajustar Top N y dependencia mínima. Mapa, ranking, tabla y descarga de selección utilizan las mismas zonas seleccionadas.
5. Leer la flecha como origen → capital y el grosor como volumen relativo. El mapa no muestra una carretera.
6. La tabla permite consultar los municipios que componen cada zona agrupada.
7. El perfil horario representa todos los orígenes de la provincia, no solo el Top N. Su leyenda lo indica.
8. En **Comparativa**, ver todos los orígenes para evitar que un filtro de umbral sesgue la comparación. Elegir una zona para estudiar las cuatro fechas reales. Descargar la tabla comparativa.
9. En **Machine Learning**, consultar algoritmo, número de grupos, silueta, codo y perfiles. Descargar segmentos. Un grupo no es una calificación de calidad ni una recomendación automática.
10. En **Fuentes y método**, revisar diccionario, miembros, fechas, hashes y restricciones.
11. En **Autor y defensa**, consultar reparto y guion.

## Si algo no aparece

- Sin candidatos: bajar el umbral; no implica que la provincia carezca de viajes.
- Porcentaje vacío: no existe base positiva o se trata de la capital; no debe interpretarse como cero.
- Error de integridad: recuperar los archivos versionados o ejecutar `python app.py`; no editar el manifiesto para ocultar el error.
- Falta la instantánea: ejecutar el pipeline con conexión. `--offline` solo funciona si data/raw conserva todas las descargas originales.
- Sin Internet: la demo de la instantánea funciona; los enlaces externos a fuentes y GitHub no abrirán.

## Acceso desde otro equipo

`localhost:8501` solo funciona en el ordenador que ejecuta la app. Cada participante puede clonar y ejecutar su copia. El repositorio incluye instrucciones para despliegue opcional en `docs/instalacion.md`; este trabajo no publica una web externa.

## Navegar por la entrega

EMPEZAR-AQUI.html reúne la presentación, el dossier, manuales y resultados. Es una portada local de navegación; la aplicación analítica es Streamlit. La pantalla Autor y defensa contiene el guion individual y los enlaces al código.
