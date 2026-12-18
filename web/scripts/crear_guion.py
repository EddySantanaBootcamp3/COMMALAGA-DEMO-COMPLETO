"""Genera una única versión del guion: web, Markdown y PDF imprimible."""

import json
from pathlib import Path
from html import escape
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    PageBreak,
    KeepTogether,
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

ROOT = Path(__file__).resolve().parents[1]
CHAPTERS = []


def chapter(id, speaker, minutes, title, stage, visual, action, cue, speech):
    start = sum(c["minutes"] for c in CHAPTERS)
    CHAPTERS.append(
        dict(
            id=id,
            speaker=speaker,
            minutes=minutes,
            title=title,
            stage=stage,
            visual=visual,
            action=action,
            cue=cue,
            speech=speech.strip(),
            start=start,
            end=start + minutes,
        )
    )


chapter(
    "apertura",
    "Eddy",
    2,
    "De los desplazamientos a una pregunta útil",
    "Introducción compartida",
    "cover",
    "overview",
    "Mostrar la portada. Plantear el problema antes de recorrer la aplicación.",
    """Buenos días. Somos Carol y Eddy y presentamos COMMALAGA: un análisis de movilidad de Málaga y Sevilla. Nuestra pregunta de partida es sencilla: ¿qué zonas se conectan más con sus capitales y cuáles dependen en mayor proporción de esa conexión? Son dos preguntas distintas. Un volumen elevado puede señalar un corredor importante; una proporción elevada puede señalar una relación territorial especialmente concentrada.

Queremos que un equipo de planificación pueda localizar esos casos, comparar laborables con domingos y reconocer perfiles parecidos. El resultado es una herramienta para explorar y formular mejores preguntas de servicio. No sustituye una decisión técnica sobre frecuencias o inversiones, porque esas decisiones también requieren horarios, ocupación, capacidad, modos y costes.

Trabajamos con estimaciones oficiales de viajes de Transportes y con cartografía DERA. La instantánea reúne 471.893 filas horarias agregadas, cuatro fechas de marzo de 2023 y 149 zonas de movilidad que cubren 209 municipios. Una zona puede agrupar varios municipios: no hemos inventado un reparto entre ellos.

Primero explicaremos la utilidad del análisis. Después mostraremos cómo se prepararon los datos, qué resultados aparecen en cada territorio y cómo comprobarlos en el código. Terminaremos con las limitaciones y el siguiente paso. Podéis consultar los datos y las definiciones desde la propia web durante toda la exposición.""",
)
chapter(
    "negocio",
    "Carol",
    2,
    "Una lectura orientada al servicio",
    "Introducción compartida",
    "business",
    "overview",
    "Señalar volumen, dependencia y cambio de día. Diferenciar exploración de decisión de inversión.",
    """Para explicar la utilidad de negocio imaginemos un equipo que debe decidir dónde estudiar primero la adecuación de un servicio. La herramienta ofrece tres lecturas: el volumen de viajes hacia la capital, la dependencia respecto a todas las salidas interzonales y el cambio entre los tipos de día observados.

El volumen ayuda a localizar conexiones relevantes. La dependencia muestra cuánto pesa la capital dentro de la movilidad de salida de una zona. La comparación entre días indica que una misma relación puede tener ritmos diferentes. No interpretamos automáticamente una caída de viajes como un problema del transporte: puede haber muchas causas y aquí no las podemos identificar.

En Málaga, Alhaurín de la Torre encabeza el volumen laborable hacia la capital de nuestra instantánea. En Sevilla, lo hace Dos Hermanas. Son ejemplos para abrir un estudio, no una recomendación automática de ampliar líneas. La siguiente pregunta sería contrastar esos corredores con la oferta existente y con sus restricciones de servicio.

También hemos querido que el resultado sea verificable. Cada indicador tiene su unidad y su denominador; las tablas se descargan; las fuentes están enlazadas; y el código está disponible por partes. La presentación conecta directamente con la demostración, para que cualquier cifra que destaquemos pueda comprobarse en su contexto. El valor del proyecto está en esa relación entre una pregunta operativa, un dato trazable y una conclusión proporcionada a la evidencia.""",
)
chapter(
    "fuentes",
    "Eddy",
    2.5,
    "Preparar los datos sin cambiar su significado",
    "Málaga · datos y método",
    "pipeline",
    "method",
    "Abrir Datos y método. Mostrar el manifiesto, la agrupación _AM y la fórmula de dependencia.",
    """Comienzo por la preparación, porque aquí se decide qué significa el resultado. La fuente de movilidad son los archivos origen–destino de Transportes. Utilizamos el 1 y el 2 de marzo de 2023 como laborables, y el 5 y el 12 como domingos. Cada tipo de día contiene dos observaciones y se resume con una media diaria. No llamamos a esta muestra un año representativo.

Los archivos nacionales se procesan por bloques. Agregamos viajes por fecha, hora, origen y destino, conservando las relaciones necesarias para analizar las provincias. Para calcular la dependencia mantenemos todas las salidas interzonales publicadas de cada origen, también las dirigidas fuera de Málaga o Sevilla. Si recortáramos primero los destinos a la provincia, podríamos inflar artificialmente el porcentaje de dependencia.

La cartografía DERA se une mediante códigos territoriales. Algunas zonas de Transportes terminan en guion bajo AM y agrupan varios municipios. Disolvemos sus geometrías para construir una sola zona y conservamos la lista de municipios miembros. No atribuimos a cada municipio una fracción de viajes sin disponer de esa información.

También documentamos la fecha de la cartografía: la versión descargada en diciembre de 2026 no demuestra que los límites sean exactamente los de 2023. Es una limitación del cruce temporal que debemos explicar.

El manifiesto reúne las direcciones de las fuentes, el calendario y las huellas SHA-256 de los archivos preparados. Esto permite comprobar la integridad de la instantánea. Un registro que no aparece en los datos publicados no demuestra que no existiera movilidad; puede haber límites de publicación. Por eso separamos siempre lo observado de lo que necesitaría otra fuente.""",
)
chapter(
    "malaga-resultados",
    "Eddy",
    2.5,
    "Málaga: volumen y dependencia no son lo mismo",
    "Málaga · análisis exploratorio",
    "malaga",
    "malaga",
    "Málaga, laborable, Top 10, umbral 0. Abrir la ficha de Alhaurín de la Torre.",
    """En Málaga trabajamos con 58 zonas de movilidad, que corresponden a 103 municipios. La capital queda fuera del ranking de orígenes hacia sí misma. Con el filtro laborable y sin umbral de dependencia, Alhaurín de la Torre encabeza los viajes hacia Málaga: 43.999,8 viajes estimados al día en la media de esas dos fechas.

Su dependencia es aproximadamente del 64,7 por ciento. Esta cifra significa que, de sus salidas interzonales publicadas, esa proporción se dirige a la capital. No significa que ese porcentaje de sus habitantes viaje cada día, ni que todas esas personas usen un mismo modo de transporte. La fuente cuenta estimaciones de viajes, no personas únicas, vehículos ni billetes.

En los domingos observados el volumen hacia la capital es de 35.987,2 viajes medios diarios. Podemos describir el cambio entre ambas medias, pero no atribuirlo a trabajo, ocio o calidad del servicio sin variables adicionales.

El ranking ordena por volumen y el umbral filtra por dependencia. Esa combinación permite formular preguntas diferentes: cuáles son los mayores corredores y qué conexiones concentran una parte importante de las salidas de su zona. El mapa representa los límites DERA y conexiones entre puntos representativos de las zonas. Las líneas no son itinerarios por carretera y las partículas solo indican dirección.

La ficha conserva las cuatro observaciones por separado. Esto ayuda a recordar que estamos resumiendo fechas concretas. Antes de hablar de una tendencia estable tendríamos que ampliar periodos y comprobar si este patrón se mantiene en otras semanas y estaciones.""",
)
chapter(
    "malaga-demo",
    "Eddy",
    3,
    "Demostración: de una selección a sus datos",
    "Málaga · demostración",
    "map",
    "malaga-demo",
    "Cambiar dependencia, seleccionar un nodo y consultar horas. Enseñar el CSV. Reservar silencios para operar.",
    """Ahora voy a mostrar el recorrido que haría una persona que analiza el territorio. Parto de Málaga, día laborable, diez orígenes y dependencia mínima de cero. El mapa, el ranking y los indicadores superiores comparten esa selección. La cifra de viajes de arriba suma únicamente los orígenes visibles en el Top N; no representa todos los viajes de la provincia.

Subo la dependencia mínima. Algunas zonas desaparecen porque no cumplen el umbral, y las tarjetas y la tabla se actualizan con ellas. Si llego al cien por cien y no quedan zonas, la aplicación muestra un estado vacío. No conserva cifras antiguas ni inventa un resultado para rellenar el gráfico. Después restablezco el filtro.

Selecciono una barra o un nodo del mapa para abrir la ficha territorial. También puedo elegir una zona en el desplegable. La ficha puede quedar fuera del Top N actual; cuando ocurre, la aplicación lo indica. Así podemos consultar una zona sin confundir su detalle con la suma de la selección.

En el perfil de las veinticuatro horas elijo entre los orígenes del mapa, toda la provincia y la zona de la ficha. Las unidades siguen siendo viajes medios diarios hacia la capital por hora de inicio. La suma de esas horas coincide con el volumen del alcance seleccionado.

Por último, abro la tabla y descargo la selección en CSV. El archivo conserva códigos, nombres, municipios miembros, tipo de día y valores sin el redondeo de las tarjetas. También puedo exportar las observaciones horarias y el mapa en SVG. Si falla Internet durante la exposición, la copia HTML incluye la cartografía y los datos necesarios para repetir este recorrido.""",
)
chapter(
    "codigo-test",
    "Eddy",
    2,
    "Un denominador protegido por una prueba",
    "Málaga · código y pruebas",
    "code",
    "code",
    "Abrir Calcular la dependencia y después la prueba del destino externo. Enlazar la versión exacta de GitHub.",
    """Para explicar el código hemos elegido una decisión pequeña pero importante: cómo se calcula la dependencia. La función recibe los flujos preparados, las zonas y el código de la capital. Primero excluye los viajes en los que origen y destino son la misma zona. Después calcula las salidas interzonales y, por separado, los viajes que terminan en la capital.

La fórmula divide ambos valores y multiplica por cien. La parte delicada es conservar los destinos externos en el denominador. Por eso la prueba aislada contiene tres casos: un viaje hacia la capital, otro hacia un destino externo y otro intrazonal. El resultado esperado comprueba que el externo cuenta y el intrazonal no. Esa prueba protege una definición de negocio, no solo una línea de código.

Las funciones compartidas se mantienen separadas de la interfaz. Adquisición, análisis y clustering tienen responsabilidades concretas y pueden revisarse sin recorrer toda la aplicación. Los enlaces de esta sección abren una versión fija del código para que la explicación sea reproducible.

La integración continua del repositorio completó veintisiete pruebas y alcanzó una cobertura del 98,9 por ciento de las sentencias del núcleo medido: 269 de 272. Esa cifra no demuestra que toda la interfaz esté probada ni que no existan errores. La usamos como evidencia acotada, junto con las comprobaciones de datos y la revisión de la demostración. Cada commit debe explicar un cambio real que podamos localizar y defender.""",
)
chapter(
    "sevilla-resultados",
    "Carol",
    2.5,
    "Sevilla: el mismo método, otro territorio",
    "Sevilla · análisis exploratorio",
    "sevilla",
    "sevilla",
    "Cambiar a Sevilla y abrir Dos Hermanas. Explicar sus unidades y la relación con Málaga.",
    """En Sevilla aplicamos las mismas definiciones para que la comparación sea coherente. Aquí la cartografía se organiza en 91 zonas de movilidad y cubre 106 municipios. Utilizamos el mismo calendario, la misma fórmula de dependencia y el mismo tratamiento de las agrupaciones territoriales.

Dos Hermanas encabeza el volumen laborable hacia Sevilla en la instantánea: 77.582,5 viajes estimados al día. Su dependencia de la capital es aproximadamente del 49,8 por ciento. La media de los domingos observados baja a 42.996,1 viajes diarios hacia Sevilla.

Este ejemplo muestra por qué debemos leer volumen y proporción por separado. Dos Hermanas puede tener más viajes hacia su capital que Alhaurín de la Torre hacia Málaga y, a la vez, una dependencia porcentual menor. El porcentaje utiliza las salidas interzonales de cada zona como base; no compara directamente sus poblaciones ni sus sistemas de transporte.

Tampoco deducimos que un corredor necesite más autobuses a partir de ese volumen. No disponemos aquí del reparto modal, la capacidad ofertada, la ocupación ni los itinerarios que toma cada viaje. Nuestra aportación es localizar una relación territorial y ofrecer una comparación que pueda contrastarse después con esas variables.

Al mantener el mismo contrato de datos y las mismas funciones, ambos territorios se integran en una única herramienta. El trabajo específico está en comprobar los códigos y agrupaciones de cada provincia, interpretar sus resultados y revisar sus límites. Esa separación permite trabajar en paralelo y converger en un entregable común sin duplicar la lógica central.""",
)
chapter(
    "comparativa",
    "Carol",
    3,
    "Comparar laborables y domingos con una escala común",
    "Sevilla · comparación y demostración",
    "comparison",
    "comparison",
    "Mostrar los dos mapas, seleccionar Dos Hermanas y señalar la diagonal de la dispersión. Descargar la comparación.",
    """En esta vista vemos la misma provincia en dos tipos de día. A la izquierda está la media del 1 y el 2 de marzo; a la derecha, la del 5 y el 12. Los mapas comparten la escala del grosor. Así evitamos que una conexión pequeña parezca igual de intensa por haber normalizado cada mapa de forma independiente.

El Top N y el umbral se calculan para cada tipo de día. Por tanto, los orígenes visibles pueden cambiar de un mapa a otro. La dispersión y la tabla tienen otro alcance, indicado junto a ellas: comparan todas las zonas provinciales distintas de la capital. No debemos confundir ese conjunto completo con una selección del mapa.

Cada punto representa una zona. El eje horizontal muestra viajes diarios laborables hacia la capital y el vertical, los de domingos. La diagonal indica igualdad. Un punto por debajo tiene menos viajes hacia la capital en la media de domingos; uno por encima tiene más. Seleccionar el punto permite leer sus valores y su posición en el ranking.

En Dos Hermanas observamos un descenso de aproximadamente el 44,6 por ciento. Podemos enseñar la fórmula y los dos volúmenes de partida. Lo que no podemos afirmar es que ese descenso se deba a una frecuencia concreta o a una motivación de viaje. La comparación es descriptiva y depende de estas cuatro fechas.

La tabla también muestra las posiciones laborable y de domingo. Cambiar de posición no implica necesariamente un gran cambio de volumen: depende de lo que ocurre en las demás zonas. Por eso ofrecemos ambas lecturas. Descargamos el CSV para conservar los valores y comprobar la interpretación fuera de la interfaz. La siguiente ampliación sería repetir este análisis con más periodos y contrastar su estabilidad.""",
)
chapter(
    "machine-learning",
    "Carol",
    3,
    "Agrupar perfiles sin prometer una predicción",
    "Sevilla · aprendizaje no supervisado",
    "ml",
    "ml",
    "Comparar Ward y KMeans. Mostrar variables, silhouette, codo y medianas de grupos.",
    """El bloque de aprendizaje automático busca perfiles territoriales semejantes. Es un problema no supervisado: no tenemos una etiqueta verdadera que indique a qué grupo debe pertenecer cada zona. Tampoco estamos prediciendo la demanda futura.

Utilizamos cuatro variables: la dependencia de la capital, el cambio de salidas interzonales entre tipos de día, el balance de entradas respecto a salidas laborables y el logaritmo de uno más las salidas. El logaritmo reduce el peso de los grandes volúmenes. Después aplicamos StandardScaler para que las escalas no dominen la distancia.

Comparamos KMeans y el método jerárquico Ward con dos, tres, cuatro y cinco grupos. Son ocho candidatos por provincia. En KMeans fijamos semilla y veinte inicializaciones; además contrastamos otras semillas con ARI. Ward es determinista para esta matriz y no tiene esa variación por semilla.

La selección principal usa silhouette, acompañada por Davies–Bouldin, el codo de KMeans y la lectura de las medianas de los grupos. En Málaga el mejor silhouette de los candidatos es aproximadamente 0,320 con KMeans y dos grupos. En Sevilla es aproximadamente 0,311 con Ward y cinco grupos. Estos valores sugieren separación moderada. No son un porcentaje de acierto y no prueban que exista una clasificación territorial única.

La dispersión muestra solo dos de las cuatro variables. Podemos destacar un grupo y consultar su tamaño y sus medianas para entenderlo mejor. El número de grupo es una etiqueta interna: el grupo uno de Málaga no equivale al grupo uno de Sevilla. Antes de utilizar estos perfiles para una decisión operativa ampliaríamos fechas, estudiaríamos sensibilidad y validaríamos su utilidad con especialistas del servicio.""",
)
chapter(
    "reproducibilidad",
    "Carol",
    1.5,
    "Qué se puede reproducir y qué queda por validar",
    "Sevilla · validación y entrega",
    "quality",
    "quality",
    "Mostrar notebooks, manifiesto, CI y manuales. Explicar el uso de IA sin atribuciones ficticias.",
    """La entrega reúne la aplicación Streamlit, el código Python, datos preparados, notebooks ejecutados, pruebas y manuales. Esta web los conecta con la explicación de negocio y con el guion. Los notebooks permiten seguir las tablas y figuras; el manifiesto permite verificar los archivos; y la integración continua deja constancia de las comprobaciones del núcleo.

La implementación ha recibido asistencia de IA. Esa asistencia no sustituye nuestra responsabilidad de comprender la definición de los indicadores, comprobar las cifras y explicar las decisiones. El entrenamiento del clustering significa ajustar los algoritmos a las variables estandarizadas; no hemos entrenado un modelo de lenguaje ni una IA generativa propia.

También debemos diferenciar lo verificado de lo pendiente. La cobertura del núcleo no cubre toda la web. Hay controles por teclado, tablas alternativas, etiquetas y reducción de movimiento, pero queda pendiente una auditoría completa de accesibilidad. Los resultados son reproducibles para esta instantánea y estas versiones; su estabilidad temporal requiere más datos.

El reparto de defensa permite que ambos expliquemos un territorio y revisemos el trabajo común. El guion es una propuesta para ensayar y ajustar entre los dos; no acredita por sí solo quién realizó cada tarea. Los créditos y el historial deben reflejar las aportaciones reales.""",
)
chapter(
    "mejoras",
    "Eddy",
    1,
    "Del prototipo al siguiente estudio",
    "Cierre compartido",
    "future",
    "future",
    "Mostrar tres mejoras concretas y el límite de la instantánea actual.",
    """El siguiente paso tiene tres prioridades. La primera es ampliar el calendario para comprobar si los patrones se mantienen en otras semanas, estaciones y situaciones especiales. Cuatro fechas permiten demostrar el método, pero no describir con rigor todo un año.

La segunda es incorporar oferta y operación: horarios, frecuencias, capacidad, ocupación, costes y, cuando exista una fuente válida, modos y tiempos de viaje. Esa información permitiría contrastar la movilidad observada con el servicio disponible.

La tercera es validar la utilidad de los perfiles con personas que planifican el transporte, revisar su estabilidad y completar la auditoría de accesibilidad. Las funciones de billetes, transbordos o planificación de rutas quedan como futuras ampliaciones: esta versión no dispone de datos para ofrecerlas con fiabilidad.

El criterio para ampliar el producto es el mismo que hemos aplicado aquí: cada nueva función necesita una pregunta útil, una fuente identificada, una definición clara y una comprobación que podamos explicar.""",
)
chapter(
    "cierre",
    "Carol",
    1,
    "Una base trazable para preguntar mejor",
    "Cierre compartido",
    "closing",
    "overview",
    "Volver a la portada y abrir turno de preguntas. Mantener el acceso a la demo y al código.",
    """Para cerrar, COMMALAGA reúne dos territorios en un proceso común: datos oficiales, preparación territorial, indicadores comparables, perfiles exploratorios y una interfaz que permite comprobar cada lectura.

La conclusión principal no es una lista automática de inversiones. Hemos identificado relaciones con distinto volumen y dependencia y mostrado cómo cambia su intensidad entre las fechas observadas. Es una base para priorizar estudios y contrastarlos con la oferta real de transporte.

La entrega permite recorrer el resultado en el mapa, bajar hasta el dato y abrir la función que lo calcula. Esa trazabilidad ayuda tanto a utilizar el análisis como a discutir sus límites. Carol y Eddy defendemos conjuntamente el alcance y las decisiones; cada parte de la exposición debe ajustarse a las aportaciones que podamos explicar de verdad.

Dejamos disponibles las fuentes, el guion, los notebooks y las descargas. Reservamos los últimos cuatro minutos para vuestras preguntas. Si queréis revisar una cifra, una agrupación territorial, una prueba o un candidato de clustering, podemos abrirlo directamente desde aquí. Muchas gracias.""",
)
FAQ = [
    (
        "¿Qué unidad estamos contando?",
        "Viajes estimados publicados por Transportes. No son personas únicas, vehículos, billetes ni necesariamente viajes en transporte público.",
    ),
    (
        "¿Por qué cuatro fechas?",
        "Son la instantánea utilizada para demostrar el proceso: 1 y 2 de marzo de 2023, laborables, y 5 y 12, domingos. No acreditan representatividad anual; ampliar periodos es una mejora prioritaria.",
    ),
    (
        "¿Qué es una zona _AM?",
        "Una agrupación de municipios de Transportes. Se disuelven sus geometrías DERA y se conserva la lista de miembros. No se reparten viajes entre municipios sin una base adicional.",
    ),
    (
        "¿Cómo se calcula la dependencia?",
        "Cien por los viajes hacia la capital dividido entre todas las salidas interzonales publicadas del origen. Se conservan destinos externos a la provincia y se excluyen viajes intrazonales.",
    ),
    (
        "¿Un registro ausente significa cero movilidad?",
        "No. En las sumas de la instantánea aporta cero al agregado publicado, pero puede haber supresión o límites de publicación. No es prueba de que ningún viaje ocurriera.",
    ),
    (
        "¿DERA de 2026 representa exactamente 2023?",
        "No podemos asegurarlo. La versión descargada en diciembre de 2026 se usa para la representación y unión territorial; el desfase temporal está documentado.",
    ),
    (
        "¿Qué demuestran las líneas y las partículas?",
        "Conexiones entre puntos representativos de zonas. El grosor codifica volumen con raíz cuadrada y mínimo visible. Las partículas señalan dirección; no son rutas ni posiciones GPS.",
    ),
    (
        "¿Por qué la ficha puede quedar fuera del mapa?",
        "El mapa aplica Top N y dependencia mínima. La ficha permite consultar cualquier zona distinta de la capital y avisa si no pertenece a la selección actual.",
    ),
    (
        "¿Qué significa el cambio entre días?",
        "Es 100 × (media domingo − media laborable) / media laborable. Describe esas observaciones; no identifica causas. Si no hay base laborable válida, no se presenta un porcentaje interpretable.",
    ),
    (
        "¿Por qué estandarizar antes del clustering?",
        "Para que las cuatro variables, con unidades y rangos distintos, no dominen la distancia por su escala. Se usa StandardScaler y log(1 + salidas) para el volumen.",
    ),
    (
        "¿Por qué KMeans y Ward?",
        "Ofrecen particiones explicables con dos enfoques. Se comparan k de 2 a 5 con las mismas variables y escalado. El mejor silhouette entre esos candidatos no prueba una clasificación única.",
    ),
    (
        "¿Un silhouette de 0,31 es 31 % de acierto?",
        "No. Es una medida interna de cohesión y separación entre −1 y 1. Aquí la separación es moderada; no existe una etiqueta verdadera para calcular exactitud.",
    ),
    (
        "¿Cómo se valida el modelo?",
        "Con silhouette, Davies–Bouldin, codo para KMeans, ARI entre semillas de KMeans y lectura de perfiles. Falta ampliar periodos y validar estabilidad temporal y utilidad operativa.",
    ),
    (
        "¿Qué cubren las pruebas y la cobertura?",
        "El CI completó 27 pruebas. La cobertura de sentencias de los módulos del núcleo es 269/272, aproximadamente 98,9 %. No mide toda la interfaz ni certifica que no existan errores.",
    ),
    (
        "¿Qué ha hecho la IA?",
        "Ha asistido en implementación y documentación. Las fuentes y pruebas permiten revisar el resultado. La defensa debe reflejar comprensión y aportaciones reales; no se ha entrenado un modelo de lenguaje propio.",
    ),
    (
        "¿La web certifica WCAG?",
        "No. Incluye foco, teclado, unidades, tablas alternativas, movimiento reducible y controles. Una conformidad WCAG completa exige una auditoría adicional de todos los criterios aplicables.",
    ),
    (
        "¿Cómo se reparte el trabajo?",
        "Propuesta: Eddy desarrolla y defiende el caso Málaga, Carol el caso Sevilla; ambos recorren datos, EDA, ML, visualización y pruebas. Contratos y funciones compartidos se revisan juntos y se integran en main. El reparto debe corresponder a contribuciones reales.",
    ),
    (
        "¿Qué entregaríamos y qué quedaría después?",
        "Aplicación Streamlit, código, instantánea preparada, notebooks, pruebas, documentación, web y defensa. Después: más fechas, oferta/capacidad/costes, estabilidad de perfiles y auditoría completa. No se ofrecen billetes ni transbordos sin fuentes adecuadas.",
    ),
]
data = dict(
    chapters=CHAPTERS,
    faq=[dict(q=q, a=a) for q, a in FAQ],
    totalMinutes=30,
    questionsMinutes=4,
    note="Guion propuesto para ensayar y adaptar entre Carol y Eddy. Las atribuciones deben corresponder al trabajo real.",
)
assert sum(c["minutes"] for c in CHAPTERS) == 26
(ROOT / "dist/js/defense-data.js").write_text(
    "window.COMMALAGA.defense="
    + json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    + ";\n"
)
md = [
    "# COMMALAGA · Guion de Carol y Eddy",
    "",
    data["note"],
    "",
    "**Duración: 26 minutos de exposición y 4 de preguntas.**",
    "",
]
for i, c in enumerate(CHAPTERS, 1):
    md += [
        f"## {i}. {c['title']}",
        "",
        f"**{c['speaker']} · {c['minutes']} min · {c['start']:g}–{c['end']:g} min**",
        "",
        f"**Acción:** {c['cue']}",
        "",
        c["speech"],
        "",
    ]
md += ["## Preguntas para preparar", ""]
for q, a in FAQ:
    md += [f"### {q}", "", a, ""]
(ROOT / "dist/downloads/Guion-Carol-Eddy.md").write_text("\n".join(md))
font = ROOT / "dist/assets"
pdfmetrics.registerFont(TTFont("Manrope", str(font / "Manrope-Regular.ttf")))
pdfmetrics.registerFont(TTFont("ManropeBold", str(font / "Manrope-Bold.ttf")))
styles = getSampleStyleSheet()
styles.add(
    ParagraphStyle(
        name="CoverCM",
        fontName="ManropeBold",
        fontSize=35,
        leading=40,
        textColor=colors.HexColor("#0B2836"),
        spaceAfter=24,
    )
)
styles.add(
    ParagraphStyle(
        name="TitleCM",
        fontName="ManropeBold",
        fontSize=22,
        leading=27,
        textColor=colors.HexColor("#0F5C5C"),
        spaceAfter=18,
    )
)
styles.add(
    ParagraphStyle(
        name="MetaCM",
        fontName="ManropeBold",
        fontSize=10,
        leading=16,
        textColor=colors.HexColor("#365F4B"),
        spaceAfter=14,
    )
)
styles.add(
    ParagraphStyle(
        name="CueCM",
        fontName="Manrope",
        fontSize=10,
        leading=16,
        textColor=colors.HexColor("#3D5A36"),
        backColor=colors.HexColor("#EEF5E5"),
        borderPadding=10,
        spaceAfter=22,
    )
)
styles.add(
    ParagraphStyle(
        name="BodyCM", fontName="Manrope", fontSize=10.4, leading=16.5, spaceAfter=13
    )
)
styles.add(
    ParagraphStyle(
        name="AnswerCM", fontName="Manrope", fontSize=9.8, leading=15, spaceAfter=9
    )
)
styles.add(
    ParagraphStyle(
        name="QCM",
        fontName="ManropeBold",
        fontSize=11,
        leading=16,
        textColor=colors.HexColor("#0F5C5C"),
        spaceAfter=7,
    )
)
story = [
    Spacer(1, 60),
    Paragraph("COMMALAGA", styles["CoverCM"]),
    Paragraph("Movilidad Málaga–Sevilla", styles["TitleCM"]),
    Paragraph("Guion de defensa · Carol y Eddy", styles["TitleCM"]),
    Spacer(1, 20),
    Paragraph("30 minutos: 26 de exposición + 4 de preguntas", styles["MetaCM"]),
    Paragraph(escape(data["note"]), styles["BodyCM"]),
    Spacer(1, 25),
]
for text in [
    "4 minutos · introducción compartida",
    "10 minutos · Eddy / Málaga",
    "10 minutos · Carol / Sevilla",
    "2 minutos · cierre compartido",
    "4 minutos · preguntas",
]:
    story.append(Paragraph(text, styles["BodyCM"]))
story += [
    Spacer(1, 25),
    Paragraph(
        "Los tiempos son objetivos de ensayo. Las demostraciones necesitan pausas para operar la web. Las cifras corresponden a la instantánea histórica de marzo de 2023.",
        styles["BodyCM"],
    ),
]
for i, c in enumerate(CHAPTERS, 1):
    story += [
        PageBreak(),
        Paragraph(f"{i:02d} / {escape(c['stage'])}", styles["MetaCM"]),
        Paragraph(escape(c["title"]), styles["TitleCM"]),
        Paragraph(
            f"{c['speaker']} · {c['minutes']:g} minutos · exposición {c['start']:g}–{c['end']:g} min",
            styles["MetaCM"],
        ),
        Paragraph(escape(c["cue"]), styles["CueCM"]),
    ]
    for p in c["speech"].split("\n\n"):
        story.append(Paragraph(escape(p), styles["BodyCM"]))
story += [PageBreak(), Paragraph("Preguntas para preparar", styles["TitleCM"])]
for q, a in FAQ:
    story.append(
        KeepTogether(
            [
                Paragraph(escape(q), styles["QCM"]),
                Paragraph(escape(a), styles["AnswerCM"]),
                Spacer(1, 4),
            ]
        )
    )


def footer(canvas, doc):
    canvas.setStrokeColor(colors.HexColor("#8CCD00"))
    canvas.setLineWidth(2)
    canvas.line(44, 40, 551, 40)
    canvas.setFont("Manrope", 8)
    canvas.setFillColor(colors.HexColor("#0F5C5C"))
    canvas.drawString(44, 26, "COMMALAGA · Carol y Eddy · Guion propuesto")
    canvas.drawRightString(551, 26, str(doc.page))


SimpleDocTemplate(
    str(ROOT / "dist/downloads/Guion-Carol-Eddy.pdf"),
    pagesize=(595.28, 841.89),
    leftMargin=44,
    rightMargin=44,
    topMargin=44,
    bottomMargin=58,
    title="COMMALAGA · Guion de Carol y Eddy",
    author="COMMALAGA",
).build(story, onFirstPage=footer, onLaterPages=footer)
print(
    f"Guion: {len(CHAPTERS)} capítulos, 26 + 4 minutos, {len(FAQ)} preguntas. PDF generado."
)
