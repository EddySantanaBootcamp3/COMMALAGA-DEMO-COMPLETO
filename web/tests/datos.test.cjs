/* Pruebas sobre contratos y resultados: no necesitan navegador ni red. */
const test = require("node:test");
const assert = require("node:assert/strict");
const vm = require("node:vm");
const fs = require("node:fs");
const path = require("node:path");
const root = path.resolve(__dirname, "..");
const context = vm.createContext({
  window: {},
  setTimeout,
  clearTimeout,
  URL,
  Blob,
  Intl,
});
for (const file of ["data", "defense-data", "utils"])
  vm.runInContext(
    fs.readFileSync(path.join(root, "dist/js", file + ".js"), "utf8"),
    context,
  );
const C = context.window.COMMALAGA;
const close = (a, b) => assert.ok(Math.abs(a - b) < 1e-5, `${a} != ${b}`);
test("149 zonas únicas y 209 municipios en coordenadas DERA proyectadas", () => {
  let zones = 0,
    members = 0;
  for (const p of Object.values(C.data.provinces)) {
    assert.equal(new Set(p.zones.map((z) => z.id)).size, p.zones.length);
    for (const z of p.zones) {
      zones++;
      members += z.municipalities;
      assert.ok(
        Number.isFinite(z.x) &&
          Number.isFinite(z.y) &&
          z.x >= 0 &&
          z.x <= 900 &&
          z.y >= 0 &&
          z.y <= 590,
      );
      assert.match(z.path, /^M/);
    }
  }
  assert.equal(zones, 149);
  assert.equal(members, 209);
});
test("los dos casos de defensa coinciden con la instantánea Python", () => {
  close(
    C.province("malaga").metrics.work.find((r) => r.zone_id === "29007")
      .to_capital,
    43999.789,
  );
  close(
    C.province("sevilla").metrics.work.find((r) => r.zone_id === "41038")
      .to_capital,
    77582.54,
  );
});
test("el estado vacío no deja una mediana ni selección antigua", () => {
  for (const p of ["malaga", "sevilla"])
    for (const day of ["work", "holiday"])
      assert.equal(C.selection(p, day, 25, 100).length, 0);
  assert.equal(C.median([]), null);
});
test("las 24 horas suman el mismo volumen de cada selección", () => {
  for (const p of ["malaga", "sevilla"])
    for (const day of ["work", "holiday"])
      for (const top of [1, 5, 10, 25])
        for (const threshold of [0, 40]) {
          const rows = C.selection(p, day, top, threshold);
          close(
            C.hourly(
              p,
              rows.map((r) => r.zone_id),
              day,
            ).reduce((a, b) => a + b, 0),
            rows.reduce((s, r) => s + r.to_capital, 0),
          );
        }
});
test("las cuatro observaciones reconstruyen ambas medias diarias", () => {
  for (const p of ["malaga", "sevilla"])
    for (const r of C.province(p).comparison.filter(
      (r) => r.zone_id !== C.province(p).capital,
    )) {
      const days = C.daily(p, r.zone_id);
      assert.equal(days.length, 4);
      close((days[0].trips + days[1].trips) / 2, r.to_capital_work);
      close((days[2].trips + days[3].trips) / 2, r.to_capital_holiday);
    }
});
test("ocho candidatos tienen etiquetas completas y k grupos", () => {
  for (const p of Object.values(C.data.provinces)) {
    assert.equal(p.models.length, 8);
    for (const m of p.models) {
      assert.equal(Object.keys(m.labels).length, p.features.length);
      assert.equal(new Set(Object.values(m.labels)).size, m.k);
      assert.ok(m.silhouette >= -1 && m.silhouette <= 1);
    }
    assert.equal(
      p.models[0].silhouette,
      Math.max(...p.models.map((m) => m.silhouette)),
    );
  }
});
test("CSV conserva BOM, comas, comillas y nulos", () => {
  assert.equal(
    C.csv(
      [{ x: 'a,"b"', y: null }],
      [
        { key: "x", label: "X" },
        { key: "y", label: "Y" },
      ],
    ),
    '\uFEFF"X","Y"\r\n"a,""b""",""',
  );
});
test("parámetros externos se acotan y redondean", () => {
  const s = C.sanitizeState({
    province: "bad",
    day: "bad",
    topN: 99.1,
    threshold: 103,
  });
  assert.equal(s.province, "malaga");
  assert.equal(s.day, "work");
  assert.equal(s.topN, 25);
  assert.equal(s.threshold, 100);
  assert.equal(C.sanitizeState({ topN: 2.6, threshold: 43 }).topN, 3);
  assert.equal(C.sanitizeState({ threshold: 43 }).threshold, 45);
});
test("defensa conjunta: 12 capítulos, 26 + 4 minutos, 18 preguntas", () => {
  assert.equal(C.defense.chapters.length, 12);
  assert.equal(
    C.defense.chapters.reduce((s, c) => s + c.minutes, 0),
    26,
  );
  assert.equal(C.defense.questionsMinutes, 4);
  for (const stage of ["Málaga", "Sevilla"])
    assert.equal(
      C.defense.chapters
        .filter((c) => c.stage.startsWith(stage))
        .reduce((s, c) => s + c.minutes, 0),
      10,
    );
  assert.equal(C.defense.faq.length, 18);
});
