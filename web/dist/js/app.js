/* Coordina la selección común: mapas, gráficos, tablas y descargas. */
(() => {
  "use strict";
  const CM = window.COMMALAGA,
    $ = (id) => document.getElementById(id);
  const { escape: esc, number: n, table, metric } = CM;
  const params = new URLSearchParams(location.search);
  const state = {
    ...CM.sanitizeState({
      province: params.get("provincia"),
      day: params.get("dia"),
      topN: params.get("top") || 10,
      threshold: params.get("dependencia"),
    }),
    zone: null,
    model: null,
    cluster: null,
    hourScope: "selection",
    mapMode: "flows",
    motion: !matchMedia("(prefers-reduced-motion: reduce)").matches,
  };
  const maps = {
    main: new CM.TerritoryMap("main-map", selectZone),
    work: new CM.TerritoryMap("work-map", selectZone),
    holiday: new CM.TerritoryMap("holiday-map", selectZone),
  };
  const data = () => CM.province(state.province);
  const rows = (day) =>
    CM.selection(state.province, day || state.day, state.topN, state.threshold);
  const zoneColumns = [
    { key: "name", label: "Zona" },
    {
      key: "to_capital",
      label: "Viajes/día a la capital",
      format: (v) => n(v),
      numeric: true,
    },
    {
      key: "dependency_pct",
      label: "Dependencia (%)",
      format: (v) => n(v),
      numeric: true,
    },
    {
      key: "outbound",
      label: "Salidas interzonales/día",
      format: (v) => n(v),
      numeric: true,
    },
  ];
  const compareColumns = [
    { key: "name", label: "Zona" },
    {
      key: "to_capital_work",
      label: "Laborable (viajes/día)",
      format: (v) => n(v),
      numeric: true,
    },
    {
      key: "to_capital_holiday",
      label: "Domingo (viajes/día)",
      format: (v) => n(v),
      numeric: true,
    },
    {
      key: "change_pct",
      label: "Cambio (%)",
      format: (v) => n(v),
      numeric: true,
    },
    {
      key: "rank_work",
      label: "Posición laborable",
      format: (v) => n(v, 0),
      numeric: true,
    },
    {
      key: "rank_holiday",
      label: "Posición domingo",
      format: (v) => n(v, 0),
      numeric: true,
    },
  ];
  function defaultZone() {
    return CM.selection(state.province, "work", 1, 0)[0]?.zone_id;
  }
  function selectedModel() {
    return data().models.find((m) => m.key === state.model) || data().models[0];
  }
  function syncInputs() {
    document
      .querySelectorAll("[data-province]")
      .forEach((b) =>
        b.setAttribute("aria-pressed", b.dataset.province === state.province),
      );
    $("day-filter").value = state.day;
    $("top-filter").value = state.topN;
    $("top-value").textContent = state.topN;
    $("dependency-filter").value = state.threshold;
    $("dependency-value").textContent = state.threshold + " %";
    $("comparison-province").value = state.province;
    $("map-mode").value = state.mapMode;
    $("hour-scope").value = state.hourScope;
    $("toggle-motion").textContent = state.motion
      ? "Pausar flujos"
      : "Animar flujos";
    $("toggle-motion").setAttribute("aria-pressed", state.motion);
  }
  function updateUrl() {
    try {
      const url = new URL(location.href);
      url.searchParams.set("provincia", state.province);
      url.searchParams.set("dia", state.day);
      url.searchParams.set("top", state.topN);
      url.searchParams.set("dependencia", state.threshold);
      history.replaceState(null, "", url);
    } catch (_) {
      /* Algunos navegadores limitan history en un archivo local. */
    }
  }
  function applyState(changes = {}) {
    const previous = state.province;
    Object.assign(state, changes, CM.sanitizeState({ ...state, ...changes }));
    if (previous !== state.province) {
      state.zone = defaultZone();
      state.model = data().models[0].key;
      state.cluster = null;
    }
    if (!data().zones.some((z) => z.id === state.zone))
      state.zone = defaultZone();
    syncInputs();
    renderExplorer();
    renderComparison();
    if (previous !== state.province || !$("model-select").options.length)
      renderML();
    updateUrl();
  }
  function selectZone(id) {
    if (!data().zones.some((z) => z.id === id) || id === data().capital) return;
    state.zone = id;
    renderExplorer();
    renderComparison();
    renderML();
  }
  function renderExplorer() {
    const list = rows(),
      d = data(),
      sum = list.reduce((s, r) => s + r.to_capital, 0);
    $("selection-context").textContent =
      d.name +
      " · " +
      CM.dayLabels[state.day] +
      " · " +
      (state.day === "work" ? "1 y 2" : "5 y 12") +
      " de marzo de 2023 · hasta " +
      state.topN +
      " orígenes con dependencia ≥ " +
      state.threshold +
      " %";
    $("explorer-metrics").innerHTML =
      metric(n(sum), "viajes/día de los orígenes seleccionados a la capital") +
      metric(n(list.length, 0), "zonas en la selección") +
      metric(
        CM.median(list.map((r) => r.dependency_pct)) === null
          ? "Sin base"
          : n(CM.median(list.map((r) => r.dependency_pct))) + " %",
        "mediana de dependencia de la selección",
      );
    $("map-context").textContent =
      d.name + " · " + CM.dayLabels[state.day] + " · " + list.length + " zonas";
    maps.main.render(d, list, {
      selected: state.zone,
      motion: state.motion,
      mode: state.mapMode,
    });
    $("map-legend").innerHTML =
      state.mapMode === "dependency"
        ? '<span class="legend-gradient"></span> Dependencia 0–100 % · punto claro: capital'
        : '<span class="legend-line"></span> Más grosor = más viajes · punto claro: capital';
    $("ranking-count").textContent = "Top " + list.length;
    $("ranking-chart").innerHTML = CM.Charts.ranking(list, state.zone);
    $("zone-select").innerHTML = d.zones
      .filter((z) => z.id !== d.capital)
      .sort((a, b) => a.name.localeCompare(b.name, "es"))
      .map((z) => '<option value="' + z.id + '">' + esc(z.name) + "</option>")
      .join("");
    $("zone-select").value = state.zone;
    const z = d.zones.find((z) => z.id === state.zone),
      m = d.metrics[state.day].find((r) => r.zone_id === state.zone);
    $("zone-title").textContent = z?.name || "Selecciona una zona";
    $("zone-details").innerHTML = m
      ? '<div class="zone-stat-list"><div><strong>' +
        n(m.to_capital) +
        "</strong><span>viajes/día hacia la capital</span></div><div><strong>" +
        n(m.dependency_pct) +
        " %</strong><span>dependencia de la capital</span></div><div><strong>" +
        n(m.outbound) +
        '</strong><span>salidas interzonales/día</span></div></div><p class="figure-note">Zona ' +
        esc(z.id) +
        " · " +
        z.municipalities +
        " municipio(s): " +
        esc(z.members) +
        ". " +
        (list.some((r) => r.zone_id === state.zone)
          ? "Incluida en el mapa."
          : "Fuera del Top N o del umbral actual; la ficha conserva su zona.") +
        "</p>"
      : "";
    $("zone-daily-chart").innerHTML = CM.Charts.daily(
      CM.daily(state.province, state.zone),
    );
    renderHours();
    $("selection-table").innerHTML = table(list, zoneColumns, true);
  }
  function renderHours() {
    const ids =
      state.hourScope === "zone"
        ? [state.zone]
        : state.hourScope === "all"
          ? data().zones.map((z) => z.id)
          : rows().map((r) => r.zone_id);
    $("hour-scope-label").textContent =
      (state.hourScope === "zone"
        ? data().zones.find((z) => z.id === state.zone)?.name
        : state.hourScope === "all"
          ? "Todos los orígenes provinciales, excepto la capital"
          : "Los " + ids.length + " orígenes de la selección") +
      " · hacia " +
      data().name +
      " · " +
      CM.dayLabels[state.day];
    $("hour-chart").innerHTML = ids.length
      ? CM.Charts.hourly(CM.hourly(state.province, ids, state.day))
      : CM.Charts.empty("No hay orígenes para este perfil horario.");
  }
  function renderComparison() {
    const d = data(),
      work = rows("work"),
      holiday = rows("holiday"),
      max = Math.max(
        1,
        ...work.map((r) => r.to_capital),
        ...holiday.map((r) => r.to_capital),
      );
    maps.work.render(d, work, {
      selected: state.zone,
      motion: false,
      maxTrips: max,
    });
    maps.holiday.render(d, holiday, {
      selected: state.zone,
      motion: false,
      maxTrips: max,
    });
    const all = d.comparison.filter((r) => r.zone_id !== d.capital);
    $("comparison-chart").innerHTML = CM.Charts.scatter(all, {
      x: (r) => r.to_capital_work,
      y: (r) => r.to_capital_holiday,
      xLabel: "Laborable · viajes/día a la capital",
      yLabel: "Domingo · viajes/día a la capital",
      equal: true,
      selected: state.zone,
    });
    const r = all.find((r) => r.zone_id === state.zone);
    $("comparison-reading").innerHTML = r
      ? '<p class="eyebrow">LECTURA DE LA ZONA SELECCIONADA</p><h3>' +
        esc(r.name) +
        '</h3><div class="change-value">' +
        (r.change_pct > 0 ? "+" : "") +
        n(r.change_pct) +
        ' %</div><p>Cambio del volumen hacia la capital entre la media laborable y la media de domingos.</p><div class="reading-pair"><span>Laborable <strong>' +
        n(r.to_capital_work) +
        "</strong></span><span>Domingo <strong>" +
        n(r.to_capital_holiday) +
        '</strong></span></div><p class="figure-note">Posición ' +
        n(r.rank_work, 0) +
        " → " +
        n(r.rank_holiday, 0) +
        ". Cuatro fechas no representan todo el año ni permiten atribuir el cambio a una causa.</p>"
      : "";
    $("comparison-table").innerHTML = table(
      all.sort((a, b) => a.rank_work - b.rank_work),
      compareColumns,
      true,
    );
  }
  function renderML() {
    const d = data(),
      m = selectedModel();
    state.model = m.key;
    $("model-select").innerHTML = d.models
      .map(
        (r, i) =>
          '<option value="' +
          r.key +
          '">' +
          esc(r.algorithm) +
          " · " +
          r.k +
          " grupos" +
          (i === 0 ? " · mejor silhouette" : "") +
          "</option>",
      )
      .join("");
    $("model-select").value = m.key;
    $("ml-metrics").innerHTML =
      metric(m.algorithm + " · k = " + m.k, "candidato mostrado") +
      metric(n(m.silhouette, 3), "silhouette · separación interna") +
      metric(n(d.features.length, 0), "zonas analizadas · capital excluida");
    $("cluster-legend").innerHTML = Array.from(
      { length: m.k },
      (_, i) =>
        '<button data-cluster="' +
        (i + 1) +
        '" aria-pressed="' +
        (state.cluster === i + 1) +
        '" style="--group-color:' +
        CM.colors[i] +
        '">Grupo ' +
        (i + 1) +
        " · " +
        Object.values(m.labels).filter((v) => v === i + 1).length +
        "</button>",
    ).join("");
    $("cluster-chart").innerHTML = CM.Charts.scatter(d.features, {
      x: (r) => r.dependency_pct,
      y: (r) => r.outbound_change_pct,
      xLabel: "Dependencia de la capital (%)",
      yLabel: "Cambio de salidas interzonales (%)",
      group: (r) => m.labels[r.zone_id],
      activeGroup: state.cluster,
      selected: state.zone,
    });
    $("elbow-chart").innerHTML = CM.Charts.elbow(d.models);
    $("model-reading").innerHTML =
      "<p><strong>" +
      esc(m.algorithm) +
      " con " +
      m.k +
      " grupos</strong> · silhouette " +
      n(m.silhouette, 3) +
      ". Davies–Bouldin: " +
      n(m.davies_bouldin, 3) +
      ".</p><p>" +
      (m.algorithm === "KMeans"
        ? "Estabilidad entre semillas (ARI medio): " +
          n(m.stability_ari, 3) +
          "."
        : "Ward es determinista para esta matriz de entrada; no tiene semillas que comparar.") +
      '</p><p class="figure-note">Separación moderada y validación interna. Los grupos ayudan a explorar perfiles; no son una predicción, una medida de acierto ni una recomendación automática.</p>';
    const profiles = Array.from({ length: m.k }, (_, i) => {
      const a = d.features.filter((r) => m.labels[r.zone_id] === i + 1);
      return {
        group: i + 1,
        count: a.length,
        dependency: CM.median(a.map((r) => r.dependency_pct)),
        change: CM.median(a.map((r) => r.outbound_change_pct)),
        balance: CM.median(a.map((r) => r.balance_ratio)),
        log: CM.median(a.map((r) => r.log_outbound)),
      };
    });
    $("profile-table").innerHTML = table(profiles, [
      { key: "group", label: "Grupo" },
      { key: "count", label: "Zonas" },
      { key: "dependency", label: "Dependencia (%)", format: (v) => n(v) },
      { key: "change", label: "Cambio salidas (%)", format: (v) => n(v) },
      { key: "balance", label: "Entradas/salidas", format: (v) => n(v, 2) },
      { key: "log", label: "log(1 + salidas)", format: (v) => n(v, 2) },
    ]);
    $("model-table").innerHTML = table(d.models, [
      { key: "algorithm", label: "Algoritmo" },
      { key: "k", label: "k" },
      { key: "silhouette", label: "Silhouette ↑", format: (v) => n(v, 3) },
      {
        key: "davies_bouldin",
        label: "Davies–Bouldin ↓",
        format: (v) => n(v, 3),
      },
      { key: "inertia", label: "Inercia KMeans", format: (v) => n(v, 2) },
      { key: "stability_ari", label: "ARI semillas", format: (v) => n(v, 3) },
    ]);
  }
  function docButton(key, label) {
    return (
      '<button class="button outline" data-doc-open="' +
      key +
      '">' +
      esc(label || CM.data.docs[key]?.title || key) +
      "</button>"
    );
  }
  function card(title, text, button) {
    return (
      '<article class="document-card"><h3>' +
      title +
      "</h3><p>" +
      text +
      "</p>" +
      button +
      "</article>"
    );
  }
  const explanations = {
    adquisicion:
      "El archivo nacional se procesa por bloques para no cargarlo completo en memoria. Se conservan las salidas de las provincias y las entradas necesarias para el balance.",
    territorio:
      "Los municipios agrupados por Transportes se disuelven en una única zona. Se mantiene la correspondencia con los municipios DERA.",
    dependencia:
      "El denominador conserva todos los destinos interzonales publicados, incluidos los externos a la provincia. Los viajes intrazonales se excluyen antes de calcular la proporción.",
    comparacion:
      "Cada tipo de día utiliza una media diaria. Se comparan tanto los volúmenes como las posiciones del ranking.",
    aprendizaje:
      "Las cuatro variables se estandarizan antes de ajustar ocho candidatos por provincia y comparar métricas internas.",
    test: "Esta prueba usa un ejemplo pequeño con un destino externo y un viaje intrazonal. Protege la definición de dependencia ante cambios del código.",
  };
  let projectTab = "method",
    codeId = "dependencia";
  function renderProject(tab = projectTab) {
    projectTab = tab;
    document.querySelectorAll("[data-doc-tab]").forEach((b) => {
      b.id = "tab-" + b.dataset.docTab;
      b.setAttribute("aria-selected", b.dataset.docTab === tab);
      b.setAttribute("aria-controls", "project-content");
      b.tabIndex = b.dataset.docTab === tab ? 0 : -1;
    });
    $("project-content").setAttribute("aria-labelledby", "tab-" + tab);
    let html = "";
    if (tab === "method")
      html =
        '<div class="document-grid">' +
        card(
          "De dónde salen los datos",
          "Estimaciones origen–destino de Transportes, marzo de 2023, unidas a DERA. En el manifiesto están las URL de descarga y las huellas SHA-256.",
          docButton("fuentes", "Fuentes y descarga"),
        ) +
        card(
          "Qué significa cada indicador",
          "149 zonas de movilidad conservan las agrupaciones _AM. Las medias laborables y de domingos se calculan sobre dos fechas cada una.",
          docButton("diccionario_datos", "Diccionario de datos"),
        ) +
        card(
          "Qué podemos defender",
          "Comparación descriptiva y perfiles exploratorios. La muestra no permite inferir modos, transbordos, personas únicas o causalidad.",
          docButton("metodologia", "Método y límites"),
        ) +
        '</div><div class="formula-note"><strong>Dependencia de la capital (%)</strong><p>100 × viajes hacia la capital / salidas hacia todos los destinos interzonales publicados.</p><p class="figure-note">No se reparte una zona _AM entre sus municipios ni se interpreta un registro ausente como prueba de ausencia de movilidad.</p></div>';
    if (tab === "code") {
      const code = CM.data.code.find((c) => c.id === codeId) || CM.data.code[0];
      html =
        '<div class="code-layout"><nav class="code-navigation" aria-label="Partes del código">' +
        CM.data.code
          .map(
            (c) =>
              '<button data-code-id="' +
              c.id +
              '" aria-pressed="' +
              (c.id === code.id) +
              '">' +
              esc(c.title) +
              "</button>",
          )
          .join("") +
        '</nav><article class="code-panel"><h3>' +
        esc(code.title) +
        "</h3><p>" +
        esc(explanations[code.id]) +
        '</p><p class="code-file">' +
        esc(code.file) +
        " · línea " +
        code.line +
        "</p><pre><code>" +
        esc(code.code) +
        '</code></pre><a class="text-link" href="' +
        code.url +
        '" target="_blank" rel="noopener">Abrir esta versión del código en GitHub ↗</a></article></div>';
    }
    if (tab === "eda")
      html =
        '<div class="notebook-choice">' +
        ["malaga", "sevilla"]
          .map((k) =>
            card(
              CM.province(k).name + " · EDA ejecutado",
              "Notebook con resultados, tablas y tres figuras. Puedes abrirlo aquí y desplegar cada celda de código.",
              '<button class="button primary" data-notebook="' +
                k +
                '">Ver el análisis</button> <a class="text-link" href="downloads/' +
                k +
                '_eda.ipynb" download>Notebook .ipynb</a>',
            ),
          )
          .join("") +
        '</div><p class="figure-note">Los notebooks documentan la instantánea preparada. La aplicación Python y sus instrucciones de reproducción están en el paquete completo.</p>';
    if (tab === "quality")
      html =
        '<div class="quality-grid">' +
        card(
          "27 pruebas Python",
          "La integración continua del repositorio terminó correctamente en una instalación limpia de Python 3.12.",
          '<a class="button outline" href="' +
            CM.data.quality.run_url +
            '" target="_blank" rel="noopener">Ver ejecución de GitHub</a>',
        ) +
        card(
          "98,9 % del núcleo",
          "269 de 272 sentencias de los módulos de adquisición, análisis y clustering. Esta cifra no mide la cobertura visual de la web.",
          docButton("arquitectura", "Arquitectura y validación"),
        ) +
        card(
          "Accesibilidad que se puede revisar",
          "Etiquetas y unidades, foco visible, teclado, tablas alternativas, reducción de movimiento y controles de animación. Pendiente una auditoría WCAG completa.",
          docButton("accesibilidad", "Revisión de accesibilidad"),
        ) +
        '</div><div class="formula-note"><strong>Comprobaciones de la web</strong><p>Coherencia de totales horarios y diarios, filtros, ocho candidatos por provincia, exportaciones y guion. Los datos se calculan en Python y se exportan como una instantánea trazable.</p></div>';
    if (tab === "team")
      html =
        '<div class="team-grid">' +
        card(
          "Eddy · Málaga",
          "Adquisición y limpieza del territorio, EDA, indicadores, clustering, visualización, pruebas y explicación del código. Defensa del caso Málaga.",
          '<span class="tag">Ramas malaga/*</span>',
        ) +
        card(
          "Carol · Sevilla",
          "Adquisición y limpieza del territorio, EDA, indicadores, clustering, visualización, pruebas y explicación del código. Defensa del caso Sevilla.",
          '<span class="tag">Ramas sevilla/*</span>',
        ) +
        '</div><div class="formula-note"><strong>Una entrega integrada</strong><p>Contrato de datos y funciones compartidas; revisión cruzada y convergencia en main. El reparto y el guion son una propuesta de trabajo conjunto que ambos debéis ensayar y adaptar.</p><p><a href="https://github.com/EddySantanaBootcamp3/COMMALAGA-SEVILLA" target="_blank" rel="noopener">Repositorio conjunto ↗</a> · <a href="https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO" target="_blank" rel="noopener">Referencia completa ↗</a></p></div>' +
        docButton("mapa_archivos", "Dónde está cada parte");
    if (tab === "manuals")
      html =
        '<div class="document-grid">' +
        card(
          "Usar esta web",
          "Filtros comunes, mapas, descargas, notebooks y modo presentación.",
          docButton("manual_web", "Manual de la web"),
        ) +
        card(
          "Identidad visual",
          "Logotipo original, Manrope, verde lima, petróleo y fotografías de la referencia aprobada.",
          docButton("diseno_web", "Diseño de la web"),
        ) +
        card(
          "Ejecutar Python y Streamlit",
          "La web reúne la defensa; el paquete mantiene la aplicación Streamlit del proyecto.",
          docButton("instalacion", "Instalación"),
        ) +
        '</div><div class="doc-links">' +
        [
          "manual_usuario",
          "manual_diseno",
          "modelo_ml",
          "uso_ia",
          "mapa_archivos",
          "accesibilidad",
        ]
          .map((k) => docButton(k))
          .join("") +
        "</div>";
    $("project-content").innerHTML = html;
  }
  function openDocument(key, notebook = false) {
    const doc = notebook
      ? {
          title: "EDA ejecutado · " + CM.province(key).name,
          html: CM.data.notebooks[key],
        }
      : CM.data.docs[key];
    if (!doc) return;
    $("document-title").textContent = doc.title;
    $("document-body").innerHTML = doc.html;
    $("document-body")
      .querySelectorAll("a[href]")
      .forEach((a) => {
        const href = a.getAttribute("href");
        if (href.startsWith("http")) {
          a.target = "_blank";
          a.rel = "noopener";
        } else if (!href.startsWith("#")) {
          a.href =
            "https://github.com/EddySantanaBootcamp3/COMMALAGA-DEMO-COMPLETO/blob/main/docs/" +
            href;
          a.target = "_blank";
          a.rel = "noopener";
        }
      });
    $("document-dialog").showModal();
    document.body.classList.add("modal-open");
    $("document-body").scrollTop = 0;
  }
  CM.data.docs.manual_web = {
    title: "Manual de esta web",
    html: "<h1>Manual de la web</h1><h2>Explorar</h2><p>Elige provincia, tipo de día, Top N y dependencia mínima. Los filtros se aplican al mapa, ranking, selección y comparación de mapas. La ficha y la dispersión pueden mostrar una zona que quede fuera del Top N; se avisa en su ficha.</p><p>Arrastra el mapa para moverlo, usa + y − para ampliar, o Ver para recuperar el encuadre. Selecciona un nodo o una barra con el ratón, o con Tab y Enter. Pausar flujos detiene las partículas; la preferencia del sistema de reducir movimiento también se respeta.</p><h2>Interpretar</h2><p>El perfil horario puede sumar la selección, toda la provincia o la ficha. Las unidades son viajes medios al día hacia la capital. En comparación, ambos mapas comparten escala de grosor. La tabla y la dispersión comparan todas las zonas.</p><h2>Perfiles ML</h2><p>El candidato elegido muestra resultados calculados con Python. El Top N no vuelve a entrenar el modelo. Pulsa un grupo para destacarlo. Los grupos son internos a cada provincia.</p><h2>Presentar</h2><p>Presentar abre 12 capítulos. Inicia el reloj, avanza con los botones o las flechas y oculta el guion para mostrar solo el visual. Abrir demostración lleva a la vista adecuada; Volver a la presentación conserva el capítulo. La lectura del texto usa la voz sintética disponible en el navegador.</p><h2>Descargar y trabajar sin conexión</h2><p>La copia HTML incluye datos, mapas, fotografías, fuentes, notebooks, guion y PDF. Guarda el archivo y ábrelo con un navegador moderno. Los enlaces a fuentes externas y GitHub necesitan Internet. El paquete Python tiene su descarga independiente.</p>",
  };
  CM.data.docs.diseno_web = {
    title: "Diseño e identidad de la web",
    html: "<h1>Diseño de la web</h1><p>Referencia: COMMALAGA-Demo-Graficos-Vivos.html. Se conserva el logotipo original, tipografía Manrope, verde lima #8CCD00, petróleo #0F5C5C y tinta #0B2836. Las cuatro fotografías conservan autor y licencia visibles.</p><h2>Composición</h2><p>Portada luminosa con degradado blanco y planos diagonales; secciones amplias, tarjetas claras y mapas petróleo. Las cifras llevan unidades y las leyendas explican el alcance. Los botones utilizan un verde más oscuro para mantener el texto legible.</p><h2>Acceso</h2><p>El color acompaña etiquetas y formas. Los controles tienen foco visible, los gráficos llevan tablas alternativas y la animación puede detenerse. La hoja de estilos adapta columnas y navegación a pantallas estrechas. Estas medidas no constituyen una certificación WCAG.</p><h2>Créditos</h2><p>Manrope: licencia OFL. Fotografías: Daniel Capilla, S. Hoya, NationalMac y Benjamin Smith, según las licencias atribuidas en cada vista y en ATRIBUCIONES.md.</p>",
  };
  function exportRows() {
    return rows().map((r) => ({
      ...r,
      members: data().zones.find((z) => z.id === r.zone_id).members,
      day_type: CM.dayLabels[state.day],
    }));
  }
  $("download-selection").addEventListener("click", () =>
    CM.download(
      "COMMALAGA-" + state.province + "-" + state.day + "-seleccion.csv",
      CM.csv(exportRows(), [
        { key: "zone_id", label: "zone_id" },
        ...zoneColumns,
        { key: "members", label: "municipios" },
        { key: "day_type", label: "tipo_dia" },
      ]),
    ),
  );
  $("download-hourly").addEventListener("click", () => {
    const out = [];
    for (const z of rows())
      for (const index of CM.dayIndices(state.day))
        for (let hour = 0; hour < 24; hour++)
          out.push({
            zone_id: z.zone_id,
            name: z.name,
            date: Object.keys(CM.data.calendar)[index],
            hour,
            trips: data().hourly[z.zone_id][index][hour],
          });
    CM.download(
      "COMMALAGA-" + state.province + "-horas.csv",
      CM.csv(
        out,
        ["zone_id", "name", "date", "hour", "trips"].map((k) => ({
          key: k,
          label: k,
        })),
      ),
    );
  });
  $("download-comparison").addEventListener("click", () =>
    CM.download(
      "COMMALAGA-" + state.province + "-comparacion.csv",
      CM.csv(
        data().comparison.filter((r) => r.zone_id !== data().capital),
        [{ key: "zone_id", label: "zone_id" }, ...compareColumns],
      ),
    ),
  );
  $("download-segments").addEventListener("click", () => {
    const m = selectedModel();
    CM.download(
      "COMMALAGA-" + state.province + "-" + m.key + ".csv",
      CM.csv(
        data().features.map((r) => ({
          ...r,
          algorithm: m.algorithm,
          k: m.k,
          group: m.labels[r.zone_id],
        })),
        [
          "zone_id",
          "name",
          "dependency_pct",
          "outbound_change_pct",
          "balance_ratio",
          "log_outbound",
          "algorithm",
          "k",
          "group",
        ].map((k) => ({ key: k, label: k })),
      ),
    );
  });
  $("download-map").addEventListener("click", () => {
    const svg = $("main-map").querySelector("svg").cloneNode(true);
    svg.querySelectorAll("animateMotion").forEach((e) => e.parentNode.remove());
    const style = document.createElementNS(
      "http://www.w3.org/2000/svg",
      "style",
    );
    style.textContent =
      ".map-zone{fill:#174C59;stroke:#37717A;stroke-width:.7}.map-zone.is-selection{fill:#285B60}.map-zone.is-current{stroke:#D9F5AE;stroke-width:2}.map-flow{fill:none;stroke:#B6E65A;opacity:.85}.map-dot{fill:#B6E65A;stroke:#0F5C5C}.map-dot.current{fill:white}.map-capital{fill:#E5FFAC;stroke:#0B2836;stroke-width:2}.map-label{font:700 16px Arial;fill:white;paint-order:stroke;stroke:#0B2836;stroke-width:3}.map-label.secondary{font-size:13px}";
    svg.prepend(style);
    svg.setAttribute("style", "background:#0B2836");
    CM.download(
      "COMMALAGA-" + state.province + "-mapa.svg",
      new XMLSerializer().serializeToString(svg),
      "image/svg+xml",
    );
  });
  $("province-buttons").addEventListener("click", (e) => {
    const b = e.target.closest("[data-province]");
    if (b) applyState({ province: b.dataset.province });
  });
  $("comparison-province").addEventListener("change", (e) =>
    applyState({ province: e.target.value }),
  );
  $("day-filter").addEventListener("change", (e) =>
    applyState({ day: e.target.value }),
  );
  $("top-filter").addEventListener("input", (e) =>
    applyState({ topN: e.target.value }),
  );
  $("dependency-filter").addEventListener("input", (e) =>
    applyState({ threshold: e.target.value }),
  );
  $("reset-filters").addEventListener("click", () =>
    applyState({ day: "work", topN: 10, threshold: 0 }),
  );
  $("zone-select").addEventListener("change", (e) =>
    selectZone(e.target.value),
  );
  $("map-mode").addEventListener("change", (e) => {
    state.mapMode = e.target.value;
    renderExplorer();
  });
  $("hour-scope").addEventListener("change", (e) => {
    state.hourScope = e.target.value;
    renderHours();
  });
  $("toggle-motion").addEventListener("click", () => {
    state.motion = !state.motion;
    syncInputs();
    renderExplorer();
  });
  $("model-select").addEventListener("change", (e) => {
    state.model = e.target.value;
    state.cluster = null;
    renderML();
  });
  $("cluster-legend").addEventListener("click", (e) => {
    const b = e.target.closest("[data-cluster]");
    if (b) {
      const value = Number(b.dataset.cluster);
      state.cluster = state.cluster === value ? null : value;
      renderML();
    }
  });
  $("clear-cluster").addEventListener("click", () => {
    state.cluster = null;
    renderML();
  });
  document.addEventListener("click", (e) => {
    let b = e.target.closest("[data-zone-id]");
    if (b) selectZone(b.dataset.zoneId);
    b = e.target.closest("[data-doc-tab]");
    if (b) renderProject(b.dataset.docTab);
    b = e.target.closest("[data-code-id]");
    if (b) {
      codeId = b.dataset.codeId;
      renderProject("code");
    }
    b = e.target.closest("[data-doc-open]");
    if (b) openDocument(b.dataset.docOpen);
    b = e.target.closest("[data-notebook]");
    if (b) openDocument(b.dataset.notebook, true);
  });
  document.addEventListener("keydown", (e) => {
    const b = e.target.closest("[data-zone-id]");
    if (b && ["Enter", " "].includes(e.key)) {
      e.preventDefault();
      selectZone(b.dataset.zoneId);
    }
    if (
      e.target.matches("[data-doc-tab]") &&
      ["ArrowLeft", "ArrowRight"].includes(e.key)
    ) {
      e.preventDefault();
      const tabs = [...document.querySelectorAll("[data-doc-tab]")],
        i = tabs.indexOf(e.target),
        next =
          tabs[
            (i + (e.key === "ArrowRight" ? 1 : -1) + tabs.length) % tabs.length
          ];
      renderProject(next.dataset.docTab);
      next.focus();
    }
  });
  $("close-document").addEventListener("click", () =>
    $("document-dialog").close(),
  );
  $("document-dialog").addEventListener("close", () =>
    document.body.classList.remove("modal-open"),
  );
  $("menu-toggle").addEventListener("click", () => {
    const open = $("mobile-nav").hidden;
    $("mobile-nav").hidden = !open;
    $("menu-toggle").setAttribute("aria-expanded", open);
  });
  $("mobile-nav").addEventListener("click", () => {
    $("mobile-nav").hidden = true;
    $("menu-toggle").setAttribute("aria-expanded", false);
  });
  const gallery = [
    [
      "Málaga · Alcazaba y Gibralfaro",
      "Daniel Capilla",
      "CC BY-SA 4.0",
      "https://commons.wikimedia.org/wiki/File:Muelle_Dos%2C_Alcazaba%2C_and_Gibralfaro_seen_from_M%C3%A1laga_bay.jpg",
    ],
    [
      "Sevilla · Plaza de España",
      "S. Hoya",
      "CC BY-SA 2.0",
      "https://commons.wikimedia.org/wiki/File:Plaza_de_Espa%C3%B1a_de_Sevilla%282%29.jpg",
    ],
    [
      "Málaga · Muelle Uno al atardecer",
      "NationalMac",
      "CC BY-SA 3.0 ES",
      "https://commons.wikimedia.org/wiki/File:View_Malaga_From_Muelle_1.jpg",
    ],
    [
      "Sevilla · Guadalquivir al anochecer",
      "Benjamin Smith",
      "CC BY-SA 4.0",
      "https://commons.wikimedia.org/wiki/File:Sevilla_-_Guadalquivir_at_dusk.jpg",
    ],
  ];
  let galleryIndex = 0;
  $("gallery-next").addEventListener("click", () => {
    galleryIndex = (galleryIndex + 1) % gallery.length;
    const g = gallery[galleryIndex];
    $("hero-photo").src =
      CM.assets?.["assets/hero_" + galleryIndex + ".jpg"] ||
      "assets/hero_" + galleryIndex + ".jpg";
    $("gallery-scene").textContent = g[0];
    $("gallery-source").textContent = g[1];
    $("gallery-source").href = g[3];
    $("gallery-license").textContent = g[2];
  });
  CM.App = {
    state,
    applyState,
    selectZone,
    renderProject,
    openDocument,
    selectedModel,
  };
  applyState();
  renderProject();
})();
