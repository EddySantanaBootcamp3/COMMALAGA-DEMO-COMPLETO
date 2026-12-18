/* Simula el DOM localmente. No abre un navegador ni envía datos por red. */
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { JSDOM } = require("../.test-deps/node_modules/jsdom");
const root = path.resolve(__dirname, "..");
function verify(file, offline) {
  const html = fs.readFileSync(path.join(root, "dist", file), "utf8");
  const dom = new JSDOM(html, {
    runScripts: "outside-only",
    url: "https://test.invalid/",
  });
  const w = dom.window,
    d = w.document;
  w.matchMedia = () => ({ matches: false });
  w.HTMLElement.prototype.scrollIntoView = () => {};
  w.HTMLDialogElement.prototype.showModal = function () {
    this.setAttribute("open", "");
  };
  w.HTMLDialogElement.prototype.close = function () {
    this.removeAttribute("open");
    this.dispatchEvent(new w.Event("close"));
  };
  const scripts = offline
    ? [...d.querySelectorAll("script")].map((e) => e.textContent)
    : [...d.querySelectorAll("script[src]")].map((e) =>
        fs.readFileSync(path.join(root, "dist", e.getAttribute("src")), "utf8"),
      );
  for (const script of scripts) w.eval(script);
  const click = (selector) => {
    const e = d.querySelector(selector);
    assert.ok(e, selector);
    e.dispatchEvent(new w.MouseEvent("click", { bubbles: true }));
  };
  const change = (selector, value, type = "change") => {
    const e = d.querySelector(selector);
    e.value = value;
    e.dispatchEvent(new w.Event(type, { bubbles: true }));
  };
  assert.equal(d.querySelectorAll("#main-map .map-zone").length, 58);
  assert.match(d.querySelector("#zone-title").textContent, /Alhaurín/);
  assert.equal(d.querySelectorAll("#ranking-chart [data-zone-id]").length, 10);
  assert.match(d.querySelector("#explorer-metrics").textContent, /204.535,7/);
  change("#dependency-filter", "100", "input");
  assert.equal(d.querySelectorAll(".map-empty").length, 3);
  assert.match(d.querySelector("#explorer-metrics").textContent, /Sin base/);
  click("#reset-filters");
  click('[data-province="sevilla"]');
  assert.equal(d.querySelectorAll("#main-map .map-zone").length, 91);
  assert.match(d.querySelector("#zone-title").textContent, /Dos Hermanas/);
  change("#day-filter", "holiday");
  assert.match(d.querySelector("#zone-details").textContent, /42.996,1/);
  change("#model-select", "Ward-5");
  assert.equal(d.querySelectorAll("[data-cluster]").length, 5);
  click('[data-cluster="2"]');
  assert.equal(
    d.querySelector('[data-cluster="2"]').getAttribute("aria-pressed"),
    "true",
  );
  click('[data-doc-tab="code"]');
  click('[data-code-id="test"]');
  assert.match(d.querySelector(".code-panel pre").textContent, /external/);
  click('[data-doc-tab="eda"]');
  click('[data-notebook="sevilla"]');
  assert.equal(d.querySelectorAll("#document-body img").length, 3);
  click("#close-document");
  click('[data-doc-tab="manuals"]');
  click('[data-doc-open="manual_web"]');
  assert.match(d.querySelector("#document-body").textContent, /sin conexión/);
  click("#close-document");
  click("#open-presentation");
  assert.ok(d.querySelector("#presentation-dialog").open);
  for (let i = 1; i < 12; i++) click("#next-slide");
  assert.match(
    d.querySelector("#presentation-title").textContent,
    /base trazable/,
  );
  assert.equal(d.querySelector("#next-slide").disabled, true);
  click("#presentation-demo");
  assert.ok(!d.querySelector("#presentation-dialog").open);
  click("#return-presentation");
  assert.ok(d.querySelector("#presentation-dialog").open);
  click("#close-presentation");
  assert.equal(d.querySelectorAll("#faq-list details").length, 18);
  for (let i = 0; i < 4; i++) {
    click("#gallery-next");
    if (offline)
      assert.ok(
        d
          .querySelector("#hero-photo")
          .src.startsWith("data:image/jpeg;base64,"),
      );
  }
  dom.window.close();
  console.log(
    (offline ? "HTML autónomo" : "Web modular") +
      ": filtros, 3 mapas, ML, notebooks, manuales, 12 capítulos y galería OK.",
  );
}
verify("index.html", false);
verify("downloads/COMMALAGA-Proyecto-Completo.html", true);
