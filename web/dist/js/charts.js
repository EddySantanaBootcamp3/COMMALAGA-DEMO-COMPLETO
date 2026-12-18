/* Gráficos SVG con etiquetas, unidades y tablas alternativas. */
(() => {
  "use strict";
  const CM = window.COMMALAGA,
    { escape, number, shortNumber } = CM;
  const wrap = (w, h, title, body) =>
    '<svg class="svg-chart" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' +
    w +
    " " +
    h +
    '" role="' +
    (body.includes('role="button"') ? "group" : "img") +
    '" aria-label="' +
    escape(title) +
    '"><title>' +
    escape(title) +
    "</title>" +
    body +
    "</svg>";
  const empty = (text) => '<div class="chart-empty">' + escape(text) + "</div>";
  function ranking(rows, selected, maximum = 25) {
    if (!rows.length) return empty("No hay zonas para esta selección.");
    const list = rows.slice(0, maximum),
      max = Math.max(1, ...list.map((row) => row.to_capital));
    return wrap(
      480,
      30 + list.length * 38,
      "Ranking de viajes medios al día hacia la capital",
      list
        .map((row, i) => {
          const y = i * 38 + 12,
            w = (228 * row.to_capital) / max;
          return (
            '<g class="chart-interactive" data-zone-id="' +
            row.zone_id +
            '" tabindex="0" role="button" aria-label="' +
            escape(row.name) +
            ", " +
            number(row.to_capital) +
            ' viajes al día"><title>' +
            escape(row.name) +
            ": " +
            number(row.to_capital) +
            ' viajes/día</title><text class="chart-label" x="0" y="' +
            (y + 17) +
            '">' +
            escape(
              row.name.length > 25 ? row.name.slice(0, 23) + "…" : row.name,
            ) +
            '</text><rect x="180" y="' +
            y +
            '" height="24" width="' +
            w +
            '" rx="3" fill="' +
            (row.zone_id === selected ? "#397C2F" : "#0F5C5C") +
            '"/><text class="chart-label" x="' +
            Math.min(470, 188 + w) +
            '" y="' +
            (y + 17) +
            '">' +
            shortNumber(row.to_capital) +
            "</text></g>"
          );
        })
        .join(""),
    );
  }
  function hourly(values) {
    if (!values?.length)
      return empty("No hay orígenes para este perfil horario.");
    const w = 650,
      h = 295,
      left = 60,
      right = 18,
      top = 25,
      bottom = 45,
      max = Math.max(1, ...values) * 1.14,
      pts = values.map((v, i) => [
        left + (i / 23) * (w - left - right),
        top + (1 - v / max) * (h - top - bottom),
      ]);
    let body = "";
    for (let i = 0; i <= 4; i++) {
      const y = top + ((h - top - bottom) * i) / 4;
      body +=
        '<line class="chart-grid" x1="' +
        left +
        '" x2="' +
        (w - right) +
        '" y1="' +
        y +
        '" y2="' +
        y +
        '"/><text class="chart-caption" x="' +
        (left - 8) +
        '" y="' +
        (y + 4) +
        '" text-anchor="end">' +
        shortNumber(max * (1 - i / 4)) +
        "</text>";
    }
    const line = pts
      .map(([x, y], i) => (i ? "L" : "M") + x + "," + y)
      .join(" ");
    body +=
      '<path d="' +
      line +
      " L" +
      (w - right) +
      "," +
      (h - bottom) +
      " L" +
      left +
      "," +
      (h - bottom) +
      'Z" fill="#B5D99A" opacity=".25"/><path d="' +
      line +
      '" fill="none" stroke="#0F5C5C" stroke-width="3"/>';
    pts.forEach(([x, y], i) => {
      body +=
        '<circle cx="' +
        x +
        '" cy="' +
        y +
        '" r="3" fill="#0F5C5C"><title>' +
        i +
        ":00 · " +
        number(values[i]) +
        " viajes/día</title></circle>";
      if (i % 3 === 0 || i === 23)
        body +=
          '<text class="chart-caption" x="' +
          x +
          '" y="' +
          (h - 23) +
          '" text-anchor="middle">' +
          i +
          " h</text>";
    });
    return wrap(
      w,
      h,
      "Perfil horario: viajes medios al día por hora de inicio",
      body,
    );
  }
  function daily(rows) {
    const max = Math.max(1, ...rows.map((r) => r.trips)) * 1.16;
    return wrap(
      530,
      155,
      "Viajes hacia la capital en cada fecha",
      rows
        .map((r, i) => {
          const h = (r.trips / max) * 95,
            x = 26 + i * 125;
          return (
            '<rect x="' +
            x +
            '" y="' +
            (120 - h) +
            '" width="82" height="' +
            h +
            '" rx="3" fill="' +
            (i < 2 ? "#0F5C5C" : "#9A5A08") +
            '"><title>' +
            r.date +
            ": " +
            number(r.trips) +
            '</title></rect><text class="chart-caption" x="' +
            (x + 41) +
            '" y="' +
            (110 - h) +
            '" text-anchor="middle">' +
            shortNumber(r.trips) +
            '</text><text class="chart-caption" x="' +
            (x + 41) +
            '" y="142" text-anchor="middle">' +
            r.date.slice(8) +
            " mar.</text>"
          );
        })
        .join(""),
    );
  }
  function scatter(rows, opt) {
    if (!rows.length) return empty("No hay zonas con datos.");
    const w = 690,
      h = 355,
      left = 68,
      top = 26,
      right = 20,
      bottom = 62,
      xs = rows.map(opt.x),
      ys = rows.map(opt.y);
    let xmin = Math.min(0, ...xs),
      xmax = Math.max(1, ...xs),
      ymin = Math.min(0, ...ys),
      ymax = Math.max(1, ...ys);
    if (opt.equal) {
      xmax = ymax = Math.max(xmax, ymax) * 1.08;
    } else {
      xmax += (xmax - xmin) * 0.08;
      const p = (ymax - ymin) * 0.08 || 1;
      ymin -= p;
      ymax += p;
    }
    const px = (v) =>
        left + ((v - xmin) / (xmax - xmin || 1)) * (w - left - right),
      py = (v) =>
        h - bottom - ((v - ymin) / (ymax - ymin || 1)) * (h - top - bottom);
    let body = "";
    for (let i = 0; i <= 4; i++) {
      const x = left + (i * (w - left - right)) / 4,
        y = top + (i * (h - top - bottom)) / 4;
      body +=
        '<line class="chart-grid" x1="' +
        left +
        '" x2="' +
        (w - right) +
        '" y1="' +
        y +
        '" y2="' +
        y +
        '"/><text class="chart-caption" x="' +
        (left - 10) +
        '" y="' +
        (y + 4) +
        '" text-anchor="end">' +
        shortNumber(ymax - (i * (ymax - ymin)) / 4) +
        '</text><text class="chart-caption" x="' +
        x +
        '" y="' +
        (h - bottom + 22) +
        '" text-anchor="middle">' +
        shortNumber(xmin + (i * (xmax - xmin)) / 4) +
        "</text>";
    }
    if (opt.equal)
      body +=
        '<line x1="' +
        px(0) +
        '" y1="' +
        py(0) +
        '" x2="' +
        px(xmax) +
        '" y2="' +
        py(xmax) +
        '" stroke="#9A5A08" stroke-dasharray="6 5"/>';
    for (const row of rows) {
      const group = opt.group ? opt.group(row) : null,
        visible = !opt.activeGroup || opt.activeGroup === group;
      body +=
        '<circle class="chart-interactive ' +
        (row.zone_id === opt.selected ? "is-current" : "") +
        '" data-zone-id="' +
        row.zone_id +
        '" cx="' +
        px(opt.x(row)) +
        '" cy="' +
        py(opt.y(row)) +
        '" r="' +
        (row.zone_id === opt.selected ? 7 : 4.5) +
        '" fill="' +
        (group ? CM.colors[group - 1] : "#0F5C5C") +
        '" opacity="' +
        (visible ? 0.86 : 0.13) +
        '" tabindex="0" role="button" aria-label="' +
        escape(row.name) +
        '"><title>' +
        escape(row.name) +
        "\n" +
        escape(opt.xLabel) +
        ": " +
        number(opt.x(row)) +
        "\n" +
        escape(opt.yLabel) +
        ": " +
        number(opt.y(row)) +
        (group ? "\nGrupo " + group : "") +
        "</title></circle>";
    }
    body +=
      '<text class="chart-label" x="' +
      (w + left - right) / 2 +
      '" y="' +
      (h - 10) +
      '" text-anchor="middle">' +
      escape(opt.xLabel) +
      '</text><text class="chart-caption" x="' +
      left +
      '" y="14">' +
      escape(opt.yLabel) +
      "</text>";
    return wrap(w, h, opt.xLabel + " frente a " + opt.yLabel, body);
  }
  function elbow(models) {
    const rows = models
        .filter((r) => r.algorithm === "KMeans")
        .sort((a, b) => a.k - b.k),
      max = Math.max(...rows.map((r) => r.inertia)) * 1.15,
      pts = rows.map((r, i) => [
        55 + (i / 3) * 397,
        25 + (1 - r.inertia / max) * 162,
      ]);
    let body = "";
    for (let i = 0; i <= 3; i++) {
      const y = 25 + i * 54;
      body +=
        '<line class="chart-grid" x1="55" x2="452" y1="' +
        y +
        '" y2="' +
        y +
        '"/><text class="chart-caption" x="47" y="' +
        (y + 4) +
        '" text-anchor="end">' +
        number(max * (1 - i / 3), 0) +
        "</text>";
    }
    body +=
      '<path d="' +
      pts.map(([x, y], i) => (i ? "L" : "M") + x + "," + y).join(" ") +
      '" stroke="#0F5C5C" stroke-width="3" fill="none"/>';
    pts.forEach(([x, y], i) => {
      body +=
        '<circle cx="' +
        x +
        '" cy="' +
        y +
        '" r="5" fill="#5D8F35"><title>k=' +
        rows[i].k +
        ": inercia " +
        number(rows[i].inertia, 2) +
        '</title></circle><text class="chart-label" x="' +
        x +
        '" y="210" text-anchor="middle">k = ' +
        rows[i].k +
        "</text>";
    });
    return wrap(470, 230, "Codo de KMeans", body);
  }
  CM.Charts = { ranking, hourly, daily, scatter, elbow, empty };
})();
