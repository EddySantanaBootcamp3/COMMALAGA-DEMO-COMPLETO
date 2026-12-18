/* Funciones compartidas: filtros, medias, formatos y exportación. */
(() => {
  "use strict";
  const CM = window.COMMALAGA;
  const escape = (value) =>
    String(value ?? "").replace(
      /[&<>"']/g,
      (c) =>
        ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;",
        })[c],
    );
  const number = (value, digits = 1) =>
    value === null || value === undefined || !Number.isFinite(Number(value))
      ? "Sin base"
      : new Intl.NumberFormat("es-ES", {
          minimumFractionDigits: digits,
          maximumFractionDigits: digits,
        }).format(Number(value));
  const shortNumber = (value) =>
    Math.abs(value) >= 1000
      ? number(value / 1000, value >= 10000 ? 0 : 1) + " mil"
      : number(value, 0);
  const province = (key) => CM.data.provinces[key] || CM.data.provinces.malaga;
  const dayLabels = { work: "Laborable", holiday: "Domingo" };
  const colors = ["#0F5C5C", "#9A5A08", "#183B6B", "#8B3E5B", "#507A26"];
  function dayIndices(day) {
    return Object.values(CM.data.calendar)
      .map((kind, index) => ({ kind, index }))
      .filter(
        (row) =>
          row.kind === (day === "work" ? "Laborable" : "Festivo / domingo"),
      )
      .map((row) => row.index);
  }
  function selection(key, day, topN, threshold) {
    const data = province(key);
    return data.metrics[day]
      .filter(
        (row) =>
          row.zone_id !== data.capital &&
          Number.isFinite(row.dependency_pct) &&
          row.dependency_pct >= threshold,
      )
      .sort(
        (a, b) =>
          b.to_capital - a.to_capital || a.zone_id.localeCompare(b.zone_id),
      )
      .slice(0, topN);
  }
  function hourly(key, ids, day) {
    const data = province(key),
      indices = dayIndices(day),
      values = Array(24).fill(0);
    for (const id of ids) {
      if (id === data.capital || !data.hourly[id]) continue;
      for (const index of indices)
        data.hourly[id][index].forEach((value, h) => {
          values[h] += value / indices.length;
        });
    }
    return values;
  }
  function daily(key, id) {
    const values =
      province(key).hourly[id] ||
      Array.from({ length: 4 }, () => Array(24).fill(0));
    return Object.keys(CM.data.calendar).map((date, index) => ({
      date,
      trips: values[index].reduce((a, b) => a + b, 0),
    }));
  }
  function median(values) {
    const list = values.filter(Number.isFinite).sort((a, b) => a - b),
      mid = Math.floor(list.length / 2);
    return list.length
      ? list.length % 2
        ? list[mid]
        : (list[mid - 1] + list[mid]) / 2
      : null;
  }
  function csv(rows, columns) {
    const cell = (value) =>
      '"' + String(value ?? "").replaceAll('"', '""') + '"';
    return (
      "\uFEFF" +
      [
        columns.map((col) => cell(col.label)).join(","),
        ...rows.map((row) =>
          columns.map((col) => cell(row[col.key])).join(","),
        ),
      ].join("\r\n")
    );
  }
  function table(rows, columns, select = false) {
    if (!rows.length)
      return '<p class="empty-note">No hay zonas para esta selección. Reduce el umbral para ampliarla.</p>';
    return (
      "<table><thead><tr>" +
      columns
        .map((col) => '<th scope="col">' + escape(col.label) + "</th>")
        .join("") +
      "</tr></thead><tbody>" +
      rows
        .map(
          (row) =>
            "<tr>" +
            columns
              .map((col) => {
                const value = col.format
                  ? col.format(row[col.key], row)
                  : escape(row[col.key]);
                return (
                  "<td" +
                  (col.numeric ? ' class="numeric"' : "") +
                  ">" +
                  (select && col.key === "name"
                    ? '<button class="table-button" data-zone-id="' +
                      escape(row.zone_id) +
                      '">' +
                      value +
                      "</button>"
                    : value) +
                  "</td>"
                );
              })
              .join("") +
            "</tr>",
        )
        .join("") +
      "</tbody></table>"
    );
  }
  function download(name, content, mime = "text/csv;charset=utf-8") {
    const url = URL.createObjectURL(new Blob([content], { type: mime })),
      a = document.createElement("a");
    a.href = url;
    a.download = name;
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }
  let toastTimer;
  function toast(message) {
    const node = document.getElementById("toast");
    node.textContent = message;
    node.hidden = false;
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => {
      node.hidden = true;
    }, 4000);
  }
  const metric = (value, label) =>
    '<div class="metric"><strong class="value">' +
    escape(value) +
    '</strong><span class="label">' +
    escape(label) +
    "</span></div>";
  function sanitizeState(input = {}) {
    return {
      province: Object.hasOwn(CM.data.provinces, input.province)
        ? input.province
        : "malaga",
      day: input.day === "holiday" ? "holiday" : "work",
      topN: Math.min(25, Math.max(1, Math.round(Number(input.topN)) || 10)),
      threshold: Math.min(
        100,
        Math.max(0, Math.round((Number(input.threshold) || 0) / 5) * 5),
      ),
    };
  }
  Object.assign(CM, {
    escape,
    number,
    shortNumber,
    province,
    dayLabels,
    colors,
    dayIndices,
    selection,
    hourly,
    daily,
    median,
    csv,
    table,
    download,
    toast,
    metric,
    sanitizeState,
  });
})();
