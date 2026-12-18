/* Límites DERA y conexiones origen-capital, sin servicios externos. */
(() => {
  "use strict";
  const CM = window.COMMALAGA,
    { escape, number } = CM;
  class TerritoryMap {
    constructor(container, onSelect = () => {}) {
      this.container =
        typeof container === "string"
          ? document.getElementById(container)
          : container;
      this.id = this.container.id;
      this.onSelect = onSelect;
      this.view = { x: 0, y: 0, width: 900, height: 590 };
      this.container.addEventListener("click", (event) => this.click(event));
      this.container.addEventListener("keydown", (event) => {
        const target = event.target.closest("[data-map-zone]");
        if (target && ["Enter", " "].includes(event.key)) {
          event.preventDefault();
          this.onSelect(target.dataset.mapZone);
        }
      });
      this.container.addEventListener("pointerdown", (event) => {
        if (event.button === 0 && !event.target.closest("button")) {
          this.drag = {
            clientX: event.clientX,
            clientY: event.clientY,
            ...this.view,
          };
          this.dragged = false;
        }
      });
      this.container.addEventListener("pointermove", (event) => {
        if (!this.drag) return;
        const rect = this.container.getBoundingClientRect(),
          dx = event.clientX - this.drag.clientX,
          dy = event.clientY - this.drag.clientY;
        if (Math.hypot(dx, dy) < 5 && !this.dragged) return;
        this.dragged = true;
        this.container.setPointerCapture(event.pointerId);
        this.view.x = this.drag.x - (dx / rect.width) * this.drag.width;
        this.view.y = this.drag.y - (dy / rect.height) * this.drag.height;
        this.applyView();
      });
      for (const type of ["pointerup", "pointercancel"])
        this.container.addEventListener(type, () => {
          this.drag = null;
          setTimeout(() => {
            this.dragged = false;
          }, 0);
        });
      this.container.addEventListener(
        "wheel",
        (event) => {
          if (event.ctrlKey) {
            event.preventDefault();
            this.zoom(event.deltaY > 0 ? 1.2 : 0.8);
          }
        },
        { passive: false },
      );
    }
    render(data, rows, options = {}) {
      this.data = data;
      const selected = new Map(rows.map((row) => [row.zone_id, row])),
        capital = data.zones.find((z) => z.id === data.capital),
        max =
          options.maxTrips || Math.max(1, ...rows.map((row) => row.to_capital)),
        marker = this.id + "-arrow";
      const paths = data.zones
        .map((z) => {
          const row = selected.get(z.id),
            fill =
              options.mode === "dependency" && row
                ? ' style="fill:hsl(88,35%,' +
                  (31 + row.dependency_pct * 0.27) +
                  '%)"'
                : "";
          return (
            '<path aria-hidden="true" class="map-zone ' +
            (row ? "is-selection " : "") +
            (z.id === options.selected ? "is-current" : "") +
            '" data-map-zone="' +
            z.id +
            '" d="' +
            z.path +
            '"' +
            fill +
            "><title>" +
            escape(z.name) +
            "</title></path>"
          );
        })
        .join("");
      const flows = rows
        .map((row, index) => {
          const z = data.zones.find((z) => z.id === row.zone_id);
          if (!z || !capital) return "";
          const ex = z.x * 0.075 + capital.x * 0.925,
            ey = z.y * 0.075 + capital.y * 0.925,
            dx = ex - z.x,
            dy = ey - z.y,
            d = Math.max(1, Math.hypot(dx, dy)),
            curve = Math.min(23, d * 0.09) * (index % 2 ? -1 : 1),
            mx = (z.x + ex) / 2 - (dy / d) * curve,
            my = (z.y + ey) / 2 + (dx / d) * curve,
            path =
              "M" +
              z.x +
              "," +
              z.y +
              " Q" +
              mx.toFixed(2) +
              "," +
              my.toFixed(2) +
              " " +
              ex.toFixed(2) +
              "," +
              ey.toFixed(2),
            width = (1 + 5 * Math.sqrt(row.to_capital / max)).toFixed(2),
            particle = options.motion
              ? '<circle class="flow-particle" r="3" fill="#E5FFAC"><animateMotion dur="' +
                (5 + (index % 4)) +
                's" repeatCount="indefinite" path="' +
                path +
                '"/></circle>'
              : "";
          return (
            '<path class="map-flow" d="' +
            path +
            '" stroke-width="' +
            width +
            '" marker-end="url(#' +
            marker +
            ')"/>' +
            particle +
            '<g data-map-zone="' +
            z.id +
            '" role="button" tabindex="0" aria-label="' +
            escape(z.name) +
            ", " +
            number(row.to_capital) +
            ' viajes al día"><title>' +
            escape(z.name) +
            ": " +
            number(row.to_capital) +
            " viajes/día · " +
            number(row.dependency_pct) +
            ' % de dependencia</title><circle cx="' +
            z.x +
            '" cy="' +
            z.y +
            '" r="15" fill="transparent"/><circle class="map-dot ' +
            (z.id === options.selected ? "current" : "") +
            '" cx="' +
            z.x +
            '" cy="' +
            z.y +
            '" r="' +
            (z.id === options.selected ? 7 : 4.5) +
            '"/></g>'
          );
        })
        .join("");
      const zone = data.zones.find((z) => z.id === options.selected),
        label =
          zone && selected.has(zone.id)
            ? '<text class="map-label secondary" x="' +
              Math.min(740, zone.x + 12) +
              '" y="' +
              Math.max(22, zone.y - 13) +
              '">' +
              escape(
                zone.name.length > 32
                  ? zone.name.slice(0, 29) + "…"
                  : zone.name,
              ) +
              "</text>"
            : "";
      const center = capital
        ? '<circle class="map-capital" cx="' +
          capital.x +
          '" cy="' +
          capital.y +
          '" r="8"/><text class="map-label" x="' +
          (capital.x + 13) +
          '" y="' +
          (capital.y - 12) +
          '">' +
          escape(data.name) +
          "</text>"
        : "";
      this.container.innerHTML =
        '<svg xmlns="http://www.w3.org/2000/svg" role="group" aria-label="Mapa DERA de ' +
        escape(data.name) +
        '"><defs><marker id="' +
        marker +
        '" markerWidth="6" markerHeight="6" refX="4.7" refY="3" orient="auto" markerUnits="userSpaceOnUse"><path d="M0,0 L6,3 L0,6" fill="#B6E65A"/></marker></defs>' +
        paths +
        flows +
        center +
        label +
        '</svg><div class="map-controls"><button data-map-action="in" aria-label="Ampliar mapa">+</button><button data-map-action="out" aria-label="Reducir mapa">−</button><button data-map-action="fit" aria-label="Restablecer encuadre del mapa">Ver</button></div><span class="map-hint">DERA · arrastra para mover · Ctrl + rueda para ampliar</span>' +
        (rows.length
          ? ""
          : '<div class="map-empty"><strong>Sin zonas para este umbral</strong><span>Reduce la dependencia mínima para ampliar la selección.</span></div>');
      if (this.provinceName !== data.name)
        this.view = { x: 0, y: 0, width: 900, height: 590 };
      this.provinceName = data.name;
      this.applyView();
    }
    click(event) {
      const action = event.target.closest("[data-map-action]");
      if (action) {
        if (action.dataset.mapAction === "fit") {
          this.view = { x: 0, y: 0, width: 900, height: 590 };
          this.applyView();
        } else this.zoom(action.dataset.mapAction === "in" ? 0.8 : 1.25);
        return;
      }
      const zone = event.target.closest("[data-map-zone]");
      if (zone && !this.dragged && zone.dataset.mapZone !== this.data.capital)
        this.onSelect(zone.dataset.mapZone);
    }
    zoom(factor) {
      const width = Math.min(1400, Math.max(225, this.view.width * factor)),
        height = (width * 590) / 900;
      this.view = {
        x: this.view.x + (this.view.width - width) / 2,
        y: this.view.y + (this.view.height - height) / 2,
        width,
        height,
      };
      this.applyView();
    }
    applyView() {
      const svg = this.container.querySelector("svg");
      if (svg)
        svg.setAttribute(
          "viewBox",
          [this.view.x, this.view.y, this.view.width, this.view.height].join(
            " ",
          ),
        );
    }
  }
  CM.TerritoryMap = TerritoryMap;
})();
