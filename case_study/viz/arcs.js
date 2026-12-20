// The hero: people from Sudan living in each host country at the year's end, 2022 to 2025, as
// deck.gl arcs over Natural Earth outlines (decisions B17, B19). Every arc is a year-end stock, so
// the play button moves between year-ends and the caption says so. If deck.gl does not load, the
// table of the same numbers stands in.
import { V, el, html, button, num, signed, dec, load, rgb, unhcrLine, plainLine, source, table, MEASURE } from "./common.js";

const YEAR_MS = 1600;

export async function mountArcs(root, opts = {}) {
  const o = { base: "./", ...opts };
  const [A, G] = await Promise.all([load(`${o.base}data/arcs.json`), load(`${o.base}data/countries.json`)]);
  const { years, origin } = A.meta;
  const hosts = A.hosts;
  const byYear = new Map(years.map((y) => [y, A.rows.filter((r) => r.year === y)]));
  const byHost = new Map();
  for (const r of A.rows) byHost.set(`${r.coa}:${r.year}`, r);
  const maxV = Math.max(...A.rows.map((r) => r.v));
  const maxPer = Math.max(...A.rows.map((r) => r.per1000 ?? 0));
  let year = years[years.length - 1];
  let t = year; // fractional while animating
  let playing = false;
  let raf = 0;
  root.classList.add("jpv", "viz-arcs");

  // controls
  const controls = el("div", "controls");
  const play = button("Play", false);
  play.setAttribute("aria-label", "Play the years");
  const label = el("label", null, "Year ");
  const range = el("input");
  range.type = "range";
  range.min = String(years[0]);
  range.max = String(years[years.length - 1]);
  range.step = "1";
  range.value = String(year);
  label.append(range);
  const out = el("output", "readout");
  const tableBtn = button("Table", false);
  controls.append(play, label, out, tableBtn);
  root.append(controls);
  const stat = el("p", "stat");
  root.append(stat);

  // the frame
  const fig = el("div", "figwrap");
  const frame = el("div", "deck-frame");
  frame.setAttribute("role", "img");
  const mark = html("div", "yearmark", "");
  mark.setAttribute("aria-hidden", "true");
  fig.append(frame, mark);
  root.append(fig);
  const key = html(
    "div",
    "scalebar",
    `<span class="viz-key"><span class="key-arc"></span> arc width: people (${MEASURE})</span>` +
      `<span class="viz-key"><span class="key-circle" style="width:14px;height:14px"></span> circle: per 1,000 residents of the host</span>` +
      `<span class="viz-key"><span class="tag stock">year-end stock, not a route</span></span>`
  );
  root.append(key);
  const wrap = el("div", "tablewrap");
  wrap.hidden = true;
  root.append(wrap);
  source(root, [unhcrLine(A.meta.sources.unhcr), plainLine(A.meta.sources.population), `Arcs show hosts with ${num(A.meta.min_shown)} or more in any year; the table lists the same hosts.`]);

  const rowsAt = (y) => byYear.get(y) ?? [];
  const chad = (y) => byHost.get(`TCD:${y}`);
  function describe(y) {
    const c = chad(y);
    return `End of ${y}: ${num(A.totals[y])} Sudanese ${MEASURE} abroad, ${num(c?.v)} of them in Chad (${dec(c?.per1000)} per 1,000 Chadians).`;
  }
  function buildTable(y) {
    const rows = rowsAt(y)
      .slice()
      .sort((a, b) => b.v - a.v)
      .map((r) => [hosts[r.coa]?.name ?? r.coa, num(r.v), num(r.r), signed(r.v - (r.prev ?? 0)), dec(r.per1000)]);
    return table(`People from Sudan by host country, end of ${y}: ${MEASURE}, refugees alone, change from the end of ${y - 1}, and per 1,000 residents of the host (UNHCR; World Bank population).`, ["Host", { label: "People", n: true }, { label: "Refugees alone", n: true }, { label: `Change from ${y - 1}`, n: true }, { label: "Per 1,000 residents", n: true }], rows);
  }
  tableBtn.addEventListener("click", () => {
    const show = wrap.hidden;
    wrap.hidden = !show;
    tableBtn.setAttribute("aria-pressed", String(show));
    if (show) wrap.replaceChildren(buildTable(year));
  });

  // deck.gl
  let deckgl = null;
  const hasDeck = typeof window.deck?.Deck === "function";
  if (!hasDeck) {
    frame.replaceWith(html("div", "notice", "The map library (deck.gl, loaded from a CDN) did not load, so here are the same numbers as a table."));
    mark.remove();
    wrap.hidden = false;
    wrap.replaceChildren(buildTable(year));
    tableBtn.setAttribute("aria-pressed", "true");
    play.disabled = true;
  }
  const lerp = (a, b, f) => a + (b - a) * f;
  function frameRows(tt) {
    const y0 = Math.floor(tt);
    const y1 = Math.min(years[years.length - 1], y0 + 1);
    const f = tt - y0;
    return Object.keys(hosts).map((iso) => {
      const a = byHost.get(`${iso}:${y0}`);
      const b = byHost.get(`${iso}:${y1}`);
      const v = lerp(a?.v ?? 0, b?.v ?? 0, f);
      const per = lerp(a?.per1000 ?? 0, b?.per1000 ?? 0, f);
      return { iso, host: hosts[iso], v, per, row: f < 0.5 ? a : b, year: f < 0.5 ? y0 : y1 };
    });
  }
  // where each label sits so that it clears the circles and the bundle of arcs at Sudan
  const LABEL_SIDE = { SDN: "below", TCD: "left", SSD: "below", LBY: "above", EGY: "right", ETH: "right", UGA: "below", CAF: "left" };
  const labelOffset = (d) => {
    const side = LABEL_SIDE[d.iso] || "above";
    const r = d.iso === origin.iso3 ? 4 : radius(d.per);
    return side === "below" ? [0, r + 10] : side === "left" ? [-r - 6, 0] : side === "right" ? [r + 6, 0] : [0, -r - 10];
  };
  const width = (v) => 1 + 16 * Math.sqrt(v / maxV);
  const radius = (per) => 3 + 28 * Math.sqrt(per / maxPer);
  function view() {
    const w = frame.clientWidth || 800;
    const zoom = w >= 900 ? 2.45 : w >= 640 ? 2.1 : w >= 480 ? 1.75 : 1.35;
    return { longitude: 24, latitude: 13, zoom, pitch: 0, bearing: 0 };
  }
  function layers(tt) {
    const data = frameRows(tt);
    const theme = V.isDark() ? "dark" : "light";
    const src = [origin.lon, origin.lat];
    return [
      new deck.GeoJsonLayer({
        id: "countries",
        data: G,
        filled: true,
        stroked: true,
        getFillColor: (f) => (f.properties.iso3 === origin.iso3 ? rgb("faded") : rgb("nodata")),
        getLineColor: rgb("axis"),
        lineWidthMinPixels: 0.7,
        lineWidthMaxPixels: 1,
        pickable: false,
        updateTriggers: { getFillColor: theme, getLineColor: theme },
      }),
      new deck.ArcLayer({
        id: "arcs",
        data,
        getSourcePosition: () => src,
        getTargetPosition: (d) => [d.host.lon, d.host.lat],
        getSourceColor: (d) => (d.host.featured ? rgb("highlight", 230) : rgb("cat-1", 170)),
        getTargetColor: (d) => (d.host.featured ? rgb("highlight", 230) : rgb("cat-1", 170)),
        getWidth: (d) => width(d.v),
        widthUnits: "pixels",
        widthMinPixels: 1,
        getHeight: 0.9,
        getTilt: (d) => (d.host.lon < origin.lon ? 35 : -35), // seen from above, a tilted arc still bows
        pickable: true,
        updateTriggers: { getWidth: tt, getSourceColor: theme, getTargetColor: theme },
      }),
      new deck.ScatterplotLayer({
        id: "hosts",
        data,
        getPosition: (d) => [d.host.lon, d.host.lat],
        getRadius: (d) => radius(d.per),
        radiusUnits: "pixels",
        stroked: true,
        filled: true,
        getFillColor: (d) => (d.host.featured ? rgb("highlight", 70) : rgb("cat-1", 60)),
        getLineColor: (d) => (d.host.featured ? rgb("highlight") : rgb("cat-1")),
        lineWidthMinPixels: 1.2,
        pickable: true,
        updateTriggers: { getRadius: tt, getFillColor: theme, getLineColor: theme },
      }),
      new deck.TextLayer({
        id: "labels",
        data: [{ iso: origin.iso3, host: origin, v: Infinity, per: 0 }, ...data.filter((d) => d.v >= (frame.clientWidth < 480 ? 90000 : 20000) || d.host.featured)],
        getPosition: (d) => [d.host.lon, d.host.lat],
        getText: (d) => d.host.name,
        getSize: (d) => (d.iso === origin.iso3 ? 14 : 12),
        getColor: rgb("ink"),
        getPixelOffset: (d) => labelOffset(d),
        fontFamily: '"Source Sans 3", "Segoe UI", Arial, sans-serif',
        fontWeight: 600,
        fontSettings: { sdf: false },
        characterSet: "auto",
        background: true,
        getBackgroundColor: rgb("surface", 190),
        backgroundPadding: [3, 1, 3, 1],
        getTextAnchor: (d) => (LABEL_SIDE[d.iso] === "left" ? "end" : LABEL_SIDE[d.iso] === "right" ? "start" : "middle"),
        getAlignmentBaseline: "center",
        pickable: false,
        updateTriggers: { getColor: theme, getBackgroundColor: theme, getPixelOffset: tt, getTextAnchor: 1 },
      }),
    ];
  }
  function tooltip({ object }) {
    if (!object || !object.row) return null;
    const r = object.row;
    const y = object.year;
    return {
      html: `<b>Sudan → ${object.host.name}</b><br>End of ${y}: ${num(r.v)} ${MEASURE} (${num(r.r)} refugees)<br>Change from end of ${y - 1}: ${signed(r.v - (r.prev ?? 0))}<br>${dec(r.per1000)} per 1,000 residents of ${object.host.name}<small>UNHCR Refugee Population Statistics Database; World Bank population</small>`,
      style: {},
    };
  }
  if (hasDeck) {
    deckgl = new deck.Deck({
      parent: frame,
      viewState: view(),
      controller: false,
      layers: layers(t),
      getTooltip: tooltip,
      getCursor: ({ isHovering }) => (isHovering ? "pointer" : "default"),
      onError: (e) => console.warn("deck.gl", e),
    });
    new ResizeObserver(() => deckgl.setProps({ viewState: view() })).observe(frame);
    V.onThemeChange(() => deckgl.setProps({ layers: layers(t) }));
  }

  function render() {
    const y = Math.round(t);
    if (y !== year) {
      year = y;
      if (!wrap.hidden) wrap.replaceChildren(buildTable(year));
    }
    range.value = String(year);
    out.textContent = `end of ${year}`;
    stat.innerHTML = describe(year).replace(/^End of (\d+): ([\d,]+)/, "End of $1: <b>$2</b>");
    frame.setAttribute("aria-label", `Map of arcs from Sudan to its host countries. ${describe(year)} The table under the Table button lists every host.`);
    mark.innerHTML = `${year}<small>year-end stocks</small>`;
    if (deckgl) deckgl.setProps({ layers: layers(t) });
  }
  function stop() {
    playing = false;
    cancelAnimationFrame(raf);
    play.textContent = "Play";
    play.setAttribute("aria-pressed", "false");
  }
  function setYear(y, { animate = false } = {}) {
    stop();
    const target = Math.max(years[0], Math.min(years[years.length - 1], Math.round(y)));
    if (!animate || V.reducedMotion()) {
      t = target;
      render();
      return;
    }
    const from = t;
    const t0 = performance.now();
    const dur = Math.abs(target - from) * YEAR_MS * 0.6;
    const step = (now) => {
      const f = Math.min(1, (now - t0) / dur);
      t = lerp(from, target, f);
      render();
      if (f < 1) raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }
  function start() {
    if (Math.round(t) >= years[years.length - 1]) t = years[0];
    playing = true;
    play.textContent = "Pause";
    play.setAttribute("aria-pressed", "true");
    if (V.reducedMotion()) {
      const tick = () => {
        if (!playing) return;
        t = Math.round(t) + 1;
        render();
        if (t >= years[years.length - 1]) stop();
        else timer = setTimeout(tick, YEAR_MS);
      };
      let timer = setTimeout(tick, YEAR_MS);
      return;
    }
    let last = performance.now();
    const step = (now) => {
      if (!playing) return;
      t = Math.min(years[years.length - 1], t + (now - last) / YEAR_MS);
      last = now;
      render();
      if (t >= years[years.length - 1]) stop();
      else raf = requestAnimationFrame(step);
    };
    raf = requestAnimationFrame(step);
  }
  play.addEventListener("click", () => (playing ? stop() : start()));
  range.addEventListener("input", () => setYear(+range.value));
  render();
  return { setYear, start, stop, get year() { return year; } };
}
