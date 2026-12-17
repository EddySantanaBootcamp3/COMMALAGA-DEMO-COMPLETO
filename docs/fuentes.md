# Fuentes, licencias y procedencia

## Viajes y zonificación

Ministerio de Transportes y Movilidad Sostenible, estudio de movilidad con Big Data, matrices municipales v2. Fechas: 2023-03-01, 02, 05 y 12. La app y los informes incluyen atribución. No existe colaboración oficial con el Ministerio ni con otra empresa.

- [Página del estudio](https://www.transportes.gob.es/ministerio/proyectos-singulares/estudios-de-movilidad-con-big-data).
- [Catálogo RSS oficial](https://movilidad-opendata.mitma.es/RSS.xml).
- [Relación INE–MITMA](https://movilidad-opendata.mitma.es/zonificacion/relacion_ine_zonificacionMitma.csv).
- [Nombres de zonas](https://movilidad-opendata.mitma.es/zonificacion/zonificacion_municipios/nombres_municipios.csv).
- [Licencia de datos abiertos MITMA publicada con el conjunto](https://movilidad-opendata.mitma.es/LICENCIA%20de%20datos%20abiertos%20del%20MITMA%2020201203.pdf).

Los enlaces exactos de cada CSV, tamaños y SHA-256 están en `data/processed/manifest.json`. La instantánea es una transformación: selección de ámbito y agregación de dimensiones. No se presenta como el archivo nacional intacto ni como fuente de datos personales.

## Cartografía

IECA / Junta de Andalucía, DERA, capa `g13_01_TerminoMunicipal`.

- [Servicio WFS](https://www.ideandalucia.es/services/DERA_g13_limites_administrativos/wfs?service=WFS&request=GetCapabilities).
- [Catálogo oficial y licencia CC BY 4.0](https://www.juntadeandalucia.es/datosabiertos/portal/dataset/datos-espaciales-de-referencia-andalucia-dera).

Adaptaciones: filtro de ambas provincias, reparación de geometrías, simplificación de 100 m en EPSG:25830 y disolución por zona MITMA. Los polígonos adaptados no sustituyen la delimitación legal. Fecha de descarga: 17 de diciembre de 2026; la cartografía no es una instantánea histórica de 2023.

## Diseño

Los activos proceden del archivo proporcionado por Eddy **COMMALAGA-Streamlit.zip** (17/12/2026). Se conserva el logotipo, Manrope, la paleta y la portada. Las fotos y la tipografía mantienen sus licencias específicas en `assets/ATRIBUCIONES.md` y `assets/OFL-Manrope.txt`. No se añaden logotipos de instituciones o empresas que sugieran patrocinio.

## Avance de Carol

[Repositorio de referencia de Carol](https://github.com/Leneda/andalucia-mobility-flows), revisión de main `85aa686e2f30d1487f708285e200fa9602de833d`. Se consultaron el pipeline y su estructura. Los coeficientes escritos en el código generan flujos; los contornos se generan alrededor de puntos. Se conserva esa aportación como antecedente de prototipo, sin usar sus cifras como observaciones oficiales.

No se ha copiado su implementación, sin una licencia de reutilización visible en la raíz revisada. La nueva implementación es independiente. El enlace Replit no fue accesible por invitación; no se afirma haber probado esa aplicación. Esta copia individual cita ese antecedente; no atribuye a Carol la implementación ni su aprobación.

## Referencia profesional

NOMMON sirve de contexto interno para una presentación centrada en datos espaciales, temporales, validación y utilidad de negocio. No se usan su nombre como marca del producto, datos privados, logotipo ni una relación comercial supuesta.
