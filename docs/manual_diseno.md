# Manual de diseño COMMALAGA

## Origen y conservación

Referencia maestra: COMMALAGA-Streamlit.zip, proporcionado por Eddy y recuperado de sus archivos guardados. Se extraen el SVG original, Manrope Regular/Bold y dos fotografías de la galería. No se redibuja el logo ni se sustituyen los retratos. La app recupera composición de portada con texto a la izquierda, fotografía a la derecha y fotografía luminosa con degradado blanco y diagonales translúcidas, según las últimas reglas del prototipo.

La aplicación analítica usa componentes nativos de Streamlit para filtros y resultados. Mantiene la identidad original, pero su distribución no reproduce cada interacción del HTML de demostración: los módulos simulados de billetes, transbordos y proximidad se sustituyen por resultados verificables del briefing. La comparación visual exacta en el navegador de Windows sigue siendo una revisión humana antes de entregar.

## Paleta

| Color | Hex | Uso |
|---|---|---|
| Lima | #8CCD00 | Logo y fondo de llamada principal, con texto oscuro |
| Petróleo | #0F5C5C | Gráficos, títulos secundarios y controles |
| Oscuro | #0B2836 | Mapa, superficies de apoyo y versión negativa |
| Tinta | #112B39 | Texto principal |
| Naranja | #FFB400 | Marcadores sobre mapa oscuro |
| Fondo | #F6FAFB | Superficie principal |
| Fondo alternativo | #EDF4F5 | Barra lateral y secciones |

El lima sobre blanco tiene contraste insuficiente para texto normal. Se conserva como acento y se usa texto oscuro sobre lima. Para series sobre fondo blanco se emplea petróleo o marrón oscuro #8B4F00 con etiquetas, manteniendo el naranja original como acento. Los ratios calculados están en informes/contraste.csv.

## Tipografía y componentes

Manrope original, sin descargar Google Fonts durante la demo. Títulos con peso 700 y cuerpo regular. Botones de al menos 44 px y foco visible azul. Esquinas moderadamente redondeadas, espacio en blanco y bordes suaves. Fotografías decorativas, con atribución visible y texto fuera de la imagen.

Los gráficos explican unidades y fechas. La tabla y el CSV proporcionan una alternativa al mapa. En el dossier, azul identifica Málaga y rojo Sevilla; son provincias, ambas bajo responsabilidad de Eddy. La identificación textual acompaña al color.

## Qué no debe cambiarse sin acuerdo

Trazado y proporciones del logotipo, paleta, Manrope y atribuciones. No se añaden marcas de NOMMON ni de organismos que sugieran colaboración. No se introducen imágenes generadas para representar mapas o datos.

## Archivos

- assets/logo.svg: trazado original.
- assets/Manrope-*.ttf: tipografías locales.
- assets/hero_0.jpg y hero_1.jpg: fotografías adaptadas y sus atribuciones.
- assets/identity.css: estilos de aplicación.
- ui.py: portada y carga de identidad.

## Portada de la versión individual

Cabecera clara, fotografía original con brillo y saturación del último prototipo, transición blanca hacia el texto, Manrope 700 y botones verdes oscuros con texto blanco. El verde lima permanece en el logotipo y acentos. La portada local y la presentación usan los mismos activos. No se añaden animaciones automáticas que dificulten la demo.
