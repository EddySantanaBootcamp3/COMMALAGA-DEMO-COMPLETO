/* Guion y presentación: una sola narración, con acceso directo a la demo. */
(() => {
  "use strict";
  const CM = window.COMMALAGA,
    $ = (id) => document.getElementById(id),
    { escape: esc, number: n } = CM;
  const chapters = CM.defense.chapters;
  let active = 0,
    filter = "all",
    notes = true,
    elapsed = 0,
    started = null,
    reading = false;
  const dialog = $("presentation-dialog");
  const speechHtml = (c) =>
    c.speech
      .split("\n\n")
      .map((p) => "<p>" + esc(p) + "</p>")
      .join("");
  const time = (value) => Math.floor(value) + ":" + (value % 1 ? "30" : "00");
  function renderChapters() {
    $("chapter-list").innerHTML = chapters
      .map((c, i) => ({ c, i }))
      .filter(({ c }) => filter === "all" || c.speaker === filter)
      .map(
        ({ c, i }) =>
          '<button class="chapter-button" data-chapter="' +
          i +
          '" aria-current="' +
          (i === active) +
          '"><span>' +
          String(i + 1).padStart(2, "0") +
          " · " +
          esc(c.speaker) +
          " · " +
          time(c.minutes) +
          " min</span><strong>" +
          esc(c.title) +
          "</strong></button>",
      )
      .join("");
    $("speaker-filters")
      .querySelectorAll("button")
      .forEach((b) =>
        b.setAttribute("aria-pressed", b.dataset.speaker === filter),
      );
  }
  function chooseChapter(index) {
    active = Math.max(0, Math.min(chapters.length - 1, Number(index)));
    stopReading();
    const c = chapters[active];
    renderChapters();
    $("speech-meta").innerHTML =
      '<span class="speaker ' +
      c.speaker.toLowerCase() +
      '">' +
      esc(c.speaker) +
      " · " +
      esc(c.stage) +
      "</span><span>" +
      time(c.start) +
      "–" +
      time(c.end) +
      " · " +
      time(c.minutes) +
      " min</span>";
    $("speech-title").textContent = c.title;
    $("speech-cue").textContent = c.cue;
    $("speech-text").innerHTML = speechHtml(c);
    if (dialog.open) renderSlide();
  }
  function slideMetrics(items) {
    return (
      '<div class="slide-metrics">' +
      items
        .map(
          ([v, l]) =>
            "<div><strong>" +
            esc(v) +
            "</strong><span>" +
            esc(l) +
            "</span></div>",
        )
        .join("") +
      "</div>"
    );
  }
  function points(items) {
    return (
      '<div class="slide-points">' +
      items.map((p) => "<div>" + p + "</div>").join("") +
      "</div>"
    );
  }
  function visual(c) {
    const d = CM.province(
      c.visual === "sevilla" || c.visual === "comparison" || c.visual === "ml"
        ? "sevilla"
        : "malaga",
    );
    switch (c.visual) {
      case "cover":
        return (
          '<p class="slide-lead">Dos territorios. Una pregunta: ¿qué conexiones pesan más y cuáles concentran más dependencia?</p>' +
          slideMetrics([
            ["149", "zonas"],
            ["209", "municipios"],
            ["4", "fechas"],
          ]) +
          '<img class="slide-photo" src="assets/hero_0.jpg" alt="Bahía de Málaga, Alcazaba y Gibralfaro">'
        );
      case "business":
        return points([
          "<strong>Volumen</strong> · localizar conexiones relevantes.",
          "<strong>Dependencia</strong> · medir el peso de la capital.",
          "<strong>Cambio de día</strong> · contrastar ritmos.",
          "<strong>Decisión posterior</strong> · sumar oferta, capacidad y costes.",
        ]);
      case "pipeline":
        return points([
          "<strong>Transportes</strong> · estimaciones OD y calendario explícito.",
          "<strong>Preparar</strong> · agregar por fecha, hora, origen y destino.",
          "<strong>DERA</strong> · unir códigos y conservar zonas _AM.",
          "<strong>Denominador</strong> · todos los destinos interzonales publicados.",
          "<strong>Trazabilidad</strong> · manifiesto, fuentes y SHA-256.",
        ]);
      case "malaga":
        return (
          slideMetrics([
            ["43.999,8", "viajes/día a Málaga · Alhaurín de la Torre"],
            ["64,7 %", "dependencia · laborable"],
          ]) +
          CM.Charts.ranking(CM.selection("malaga", "work", 6, 0), "29007", 6) +
          '<p class="figure-note">Media del 1 y 2 de marzo de 2023. Viajes estimados, no personas únicas.</p>'
        );
      case "map":
        return '<div id="presentation-map" class="map-box"></div><p class="slide-lead">Filtrar → seleccionar una zona → consultar horas → descargar.</p><p class="figure-note">La demo mantiene las unidades y el alcance de cada vista.</p>';
      case "code":
        return (
          '<p class="slide-lead">Una decisión de negocio, una fórmula y una prueba aislada.</p><pre><code>' +
          esc(
            "salidas = viajes a TODOS los destinos interzonales publicados\na_capital = viajes hacia la capital\ndependencia = 100 * a_capital / salidas\n\n# La prueba incluye un destino externo y un viaje intrazonal.",
          ) +
          "</code></pre>" +
          slideMetrics([
            ["27", "pruebas Python"],
            ["98,9 %", "cobertura del núcleo medido"],
          ])
        );
      case "sevilla":
        return (
          slideMetrics([
            ["77.582,5", "viajes/día a Sevilla · Dos Hermanas"],
            ["49,8 %", "dependencia · laborable"],
          ]) +
          CM.Charts.ranking(CM.selection("sevilla", "work", 6, 0), "41038", 6) +
          '<p class="figure-note">La misma definición de indicadores para otro territorio.</p>'
        );
      case "comparison":
        return (
          CM.Charts.scatter(
            d.comparison.filter((r) => r.zone_id !== d.capital),
            {
              x: (r) => r.to_capital_work,
              y: (r) => r.to_capital_holiday,
              xLabel: "Laborable · viajes/día a Sevilla",
              yLabel: "Domingo · viajes/día a Sevilla",
              equal: true,
              selected: "41038",
            },
          ) +
          '<p class="slide-lead">Dos Hermanas: 77.582,5 → 42.996,1 viajes/día.</p><p class="figure-note">Descripción de cuatro fechas, sin atribución causal.</p>'
        );
      case "ml":
        return (
          slideMetrics([
            ["4", "variables estandarizadas"],
            ["8", "candidatos por provincia"],
            ["0,311", "mejor silhouette · Sevilla"],
          ]) +
          points([
            "KMeans y Ward · k de 2 a 5.",
            "Evaluación interna + lectura de medianas.",
            "Separación moderada: explorar perfiles, validar su utilidad.",
          ]) +
          CM.Charts.elbow(d.models)
        );
      case "quality":
        return points([
          "<strong>Reproducir</strong> · Python, Streamlit y notebooks ejecutados.",
          "<strong>Comprobar</strong> · manifiesto, pruebas y CI.",
          "<strong>Explicar</strong> · asistencia de IA y decisiones verificables.",
          "<strong>Completar</strong> · más periodos y auditoría de accesibilidad.",
        ]);
      case "future":
        return points([
          "<strong>Más fechas</strong> · estabilidad temporal y estacionalidad.",
          "<strong>Oferta real</strong> · horarios, capacidad, modos y costes.",
          "<strong>Validación</strong> · utilidad operativa y accesibilidad.",
        ]);
      default:
        return (
          '<p class="slide-lead">Del resultado al dato.<br>Del dato a la función que lo calcula.</p>' +
          slideMetrics([
            ["2", "territorios"],
            ["1", "proceso trazable"],
            ["4 min", "preguntas"],
          ]) +
          '<img class="slide-photo" src="assets/hero_3.jpg" alt="Guadalquivir y Sevilla al anochecer">'
        );
    }
  }
  function renderSlide() {
    const c = chapters[active];
    $("presentation-position").textContent =
      active + 1 + " / " + chapters.length;
    $("presentation-stage-label").textContent = c.stage;
    $("presentation-title").textContent = c.title;
    $("presentation-visual").innerHTML = visual(c);
    $("presentation-speaker").textContent =
      c.speaker + " · " + time(c.minutes) + " minutos";
    $("presentation-cue").textContent = c.cue;
    $("presentation-speech").innerHTML = speechHtml(c);
    $("presentation-stage").scrollTop = 0;
    $("presentation-notes").scrollTop = 0;
    $("previous-slide").disabled = active === 0;
    $("next-slide").disabled = active === chapters.length - 1;
    if (c.visual === "map")
      new CM.TerritoryMap("presentation-map", (id) => {
        CM.App.selectZone(id);
        demoAction(c.action);
      }).render(CM.province("malaga"), CM.selection("malaga", "work", 5, 40), {
        selected: "29007",
        motion: false,
      });
    updateClock();
  }
  function openPresentation(index = active) {
    chooseChapter(index);
    if (!dialog.open) {
      dialog.showModal();
      document.body.classList.add("modal-open");
    }
    renderSlide();
    $("return-presentation")?.remove();
  }
  function closePresentation() {
    dialog.close();
    document.body.classList.remove("modal-open");
  }
  function demoAction(action) {
    if (dialog.open) closePresentation();
    let section = "inicio";
    if (["malaga", "malaga-demo"].includes(action)) {
      CM.App.applyState({
        province: "malaga",
        day: "work",
        topN: 10,
        threshold: action === "malaga-demo" ? 40 : 0,
      });
      CM.App.selectZone("29007");
      section = "explorador";
    }
    if (["sevilla", "comparison", "ml"].includes(action)) {
      CM.App.applyState({
        province: "sevilla",
        day: "work",
        topN: 10,
        threshold: 0,
      });
      CM.App.selectZone("41038");
      section =
        action === "comparison"
          ? "comparativa"
          : action === "ml"
            ? "modelos"
            : "explorador";
    }
    if (["method", "code", "quality"].includes(action)) {
      CM.App.renderProject(action);
      section = "proyecto";
    }
    if (action === "future") section = "futuro";
    $(section).scrollIntoView({
      behavior: matchMedia("(prefers-reduced-motion: reduce)").matches
        ? "instant"
        : "smooth",
    });
    if (!$("return-presentation")) {
      const b = document.createElement("button");
      b.id = "return-presentation";
      b.className = "button primary return-presentation";
      b.textContent = "Volver a la presentación";
      b.addEventListener("click", () => openPresentation(active));
      document.body.append(b);
    }
  }
  function currentSeconds() {
    return Math.floor(
      (elapsed + (started === null ? 0 : Date.now() - started)) / 1000,
    );
  }
  function updateClock() {
    const seconds = currentSeconds();
    $("presentation-time").textContent =
      String(Math.floor(seconds / 60)).padStart(2, "0") +
      ":" +
      String(seconds % 60).padStart(2, "0");
    $("presentation-time").classList.toggle("time-warning", seconds >= 26 * 60);
    $("timer-toggle").textContent =
      started === null ? "Iniciar reloj" : "Pausar reloj";
  }
  $("timer-toggle").addEventListener("click", () => {
    if (started === null) started = Date.now();
    else {
      elapsed += Date.now() - started;
      started = null;
    }
    updateClock();
  });
  $("timer-reset").addEventListener("click", () => {
    elapsed = 0;
    started = null;
    updateClock();
  });
  setInterval(() => {
    if (started !== null && dialog.open) updateClock();
  }, 500);
  $("toggle-notes").addEventListener("click", () => {
    notes = !notes;
    dialog
      .querySelector(".presentation-layout")
      .classList.toggle("hide-notes", !notes);
    $("toggle-notes").setAttribute("aria-pressed", notes);
    $("toggle-notes").textContent = notes ? "Ocultar guion" : "Mostrar guion";
  });
  function stopReading() {
    if ("speechSynthesis" in window) window.speechSynthesis.cancel();
    reading = false;
    $("speech-read").textContent = "Escuchar guion";
  }
  $("speech-read").addEventListener("click", () => {
    if (reading) {
      stopReading();
      return;
    }
    if (!("speechSynthesis" in window)) {
      CM.toast("La lectura de voz no está disponible en este navegador.");
      return;
    }
    const utterance = new SpeechSynthesisUtterance(chapters[active].speech);
    utterance.lang = "es-ES";
    utterance.rate = 0.95;
    reading = true;
    $("speech-read").textContent = "Detener lectura";
    utterance.onend = () => {
      reading = false;
      $("speech-read").textContent = "Escuchar guion";
    };
    utterance.onerror = () => {
      reading = false;
      $("speech-read").textContent = "Escuchar guion";
      CM.toast(
        "No se pudo iniciar la voz del navegador. El texto y el PDF siguen disponibles.",
      );
    };
    window.speechSynthesis.speak(utterance);
  });
  $("speech-copy").addEventListener("click", async () => {
    const c = chapters[active],
      text = c.speaker + " · " + c.title + "\n\n" + c.speech;
    try {
      await navigator.clipboard.writeText(text);
      CM.toast("Texto del capítulo copiado.");
    } catch (_) {
      CM.download(
        "COMMALAGA-guion-" + c.id + ".txt",
        text,
        "text/plain;charset=utf-8",
      );
      CM.toast(
        "El navegador no permitió copiar. Se ha preparado el texto para descargar.",
      );
    }
  });
  $("speaker-filters").addEventListener("click", (e) => {
    const b = e.target.closest("[data-speaker]");
    if (!b) return;
    filter = b.dataset.speaker;
    if (filter !== "all" && chapters[active].speaker !== filter)
      chooseChapter(chapters.findIndex((c) => c.speaker === filter));
    else renderChapters();
  });
  $("chapter-list").addEventListener("click", (e) => {
    const b = e.target.closest("[data-chapter]");
    if (b) chooseChapter(b.dataset.chapter);
  });
  $("open-presentation").addEventListener("click", () => openPresentation(0));
  $("open-presentation-bottom").addEventListener("click", () =>
    openPresentation(active),
  );
  $("close-presentation").addEventListener("click", closePresentation);
  dialog.addEventListener("close", () =>
    document.body.classList.remove("modal-open"),
  );
  $("previous-slide").addEventListener("click", () =>
    chooseChapter(active - 1),
  );
  $("next-slide").addEventListener("click", () => chooseChapter(active + 1));
  $("presentation-demo").addEventListener("click", () =>
    demoAction(chapters[active].action),
  );
  $("speech-demo").addEventListener("click", () =>
    demoAction(chapters[active].action),
  );
  dialog.addEventListener("keydown", (e) => {
    if (
      ["ArrowRight", "ArrowLeft"].includes(e.key) &&
      !e.target.matches("input,textarea,select")
    ) {
      e.preventDefault();
      chooseChapter(active + (e.key === "ArrowRight" ? 1 : -1));
    }
  });
  $("faq-list").innerHTML = CM.defense.faq
    .map(
      (row) =>
        "<details><summary>" +
        esc(row.q) +
        "</summary><p>" +
        esc(row.a) +
        "</p></details>",
    )
    .join("");
  CM.Defense = { openPresentation, chooseChapter, demoAction };
  chooseChapter(0);
})();
