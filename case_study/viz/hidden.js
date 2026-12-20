// What the arcs hide: new internal displacements in a year (IDMC) beside the change in the
// country's people abroad over the same year (UNHCR). Two modes: the 2024 floods in Niger, Chad
// and Nigeria; then Sudan's 2023 war year added on the same scale. Decisions B13 (licence line),
// D7 (association only).
import { V, el, html, button, num, signed, dec, load, idmcLine, unhcrLine, source, table, tableToggle } from "./common.js";

const MODES = {
  floods: { picks: [["NER", 2024, "disaster_new"], ["TCD", 2024, "disaster_new"], ["NGA", 2024, "disaster_new"]], title: "The 2024 floods" },
  sudan: {
    picks: [["SDN", 2023, "conflict_new"], ["NER", 2024, "disaster_new"], ["TCD", 2024, "disaster_new"], ["NGA", 2024, "disaster_new"]],
    title: "Sudan's war year, on the same scale",
  },
};
const WHAT = { disaster_new: "new disaster displacements inside", conflict_new: "new conflict displacements inside" };
const COLOR = { disaster_new: V.cat[4], conflict_new: V.highlight };

export async function mountHidden(root, opts = {}) {
  const o = { base: "./", mode: "floods", controls: true, ...opts };
  const D = await load(`${o.base}data/hidden.json`);
  let mode = o.mode;
  root.classList.add("jpv", "viz-hidden");
  const controls = el("div", "controls");
  const btns = {};
  if (o.controls) {
    for (const [k, m] of Object.entries(MODES)) {
      btns[k] = button(m.title, k === mode);
      btns[k].addEventListener("click", () => setMode(k));
      controls.append(btns[k]);
    }
  }
  root.append(controls);
  const stat = el("p", "stat");
  const pairs = el("div", "pairs");
  pairs.setAttribute("role", "img");
  root.append(stat, pairs);
  const legend = html(
    "div",
    "legendrow",
    `<span class="viz-key"><span class="key-box" style="background:${V.cat[4]}"></span> new disaster displacements inside (IDMC)</span>` +
      `<span class="viz-key"><span class="key-box" style="background:${V.highlight}"></span> new conflict displacements inside (IDMC)</span>` +
      `<span class="viz-key"><span class="key-box" style="background:${V.cat[0]}"></span> change in people abroad over the year (UNHCR)</span>`
  );
  root.append(legend);
  const ratios = D.idps_per_person_abroad_median;
  const order = Object.entries(ratios).sort((a, b) => b[1] - a[1]);
  const chips = el("ul", "chips");
  chips.setAttribute("aria-label", "Internally displaced people for every one abroad, median of 2010 to 2025 (IDMC conflict stock over UNHCR stock abroad)");
  for (const [iso, m] of order) {
    const li = el("li", `chip${iso === "MLI" ? " hi" : ""}`, `${D.countries[iso].name} ${dec(m)}`);
    chips.append(li);
  }
  const chipLabel = el("p", "stat", "Inside for every one abroad, median 2010 to 2025: ");
  chipLabel.append(chips);
  root.append(chipLabel);

  const picks = (k) =>
    MODES[k].picks.map(([iso, y, col]) => {
      const r = D.countries[iso].rows.find((x) => x.year === y);
      return { iso, name: D.countries[iso].name, year: y, col, inside: r[col], abroad: r.abroad_change, abroadStock: r.abroad };
    });
  const tbl = tableToggle(root, controls, () =>
    table(
      "New internal displacements in the year (IDMC, CC BY-NC-SA 3.0 IGO) and the change in people abroad over the same year (UNHCR, refugees and asylum-seekers).",
      ["Country", { label: "Year" }, { label: "Measure" }, { label: "New displacements inside", n: true }, { label: "Change abroad", n: true }, { label: "Abroad at year end", n: true }],
      picks(mode).map((p) => [p.name, String(p.year), WHAT[p.col], num(p.inside), signed(p.abroad), num(p.abroadStock)])
    )
  );
  source(root, [idmcLine(D.meta.sources.idmc), unhcrLine(D.meta.sources.unhcr), "A description of two series side by side, not a cause."]);

  function render() {
    const rows = picks(mode);
    const max = Math.max(...rows.map((r) => Math.max(Math.abs(r.inside), Math.abs(r.abroad))));
    pairs.replaceChildren();
    for (const r of rows) {
      const pair = el("div", "pair");
      const who = html("div", "who", `${r.name}<small>${r.year}</small>`);
      const bars = el("div", "bars");
      bars.append(bar(WHAT[r.col], r.inside, max, COLOR[r.col], false), bar("change in people abroad", r.abroad, max, V.cat[0], true));
      pair.append(who, bars);
      pairs.append(pair);
    }
    const alt = rows.map((r) => `${r.name} ${r.year}: ${num(r.inside)} ${WHAT[r.col]}, ${signed(r.abroad)} abroad`).join("; ");
    pairs.setAttribute("aria-label", `Paired bars. ${alt}.`);
    const fl = rows.filter((r) => r.col === "disaster_new");
    const inside = fl.reduce((a, r) => a + r.inside, 0);
    const abroad = fl.reduce((a, r) => a + r.abroad, 0);
    stat.innerHTML =
      mode === "floods"
        ? `2024: <b>${num(inside)}</b> new disaster displacements inside Niger, Chad and Nigeria; their people abroad changed by <b>${signed(abroad)}</b> in all.`
        : `Sudan, 2023: <b>${num(rows[0].inside)}</b> new conflict displacements inside and <b>${signed(rows[0].abroad)}</b> abroad in one year.`;
    for (const [k, b] of Object.entries(btns)) b.setAttribute("aria-pressed", String(k === mode));
    tbl.refresh();
  }
  function bar(label, v, max, color, signedLabel) {
    const b = el("div", "bar");
    b.style.setProperty("--c", color);
    const track = el("div", "track");
    const fill = el("div", `fill${v < 0 ? " neg" : ""}`);
    fill.style.width = `${Math.max(0.3, (100 * Math.abs(v)) / max)}%`;
    track.append(fill);
    const lab = html("div", "lab", `<span>${label}</span><b>${signedLabel ? signed(v) : num(v)}</b>`);
    b.append(track, lab);
    return b;
  }
  function setMode(k) {
    if (!MODES[k]) return;
    mode = k;
    render();
  }
  render();
  return { setMode, get mode() { return mode; } };
}
