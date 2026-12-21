# Decision log

Every decision that shapes the data, the tests of the hypotheses or how the results are read, with its
date and reason, oldest first. Two kinds:

- **Scope (D):** decided by the project's author, Jack Philpott.
- **Build (B):** choices made while implementing those decisions. They stay open to review. A change is
  logged as a new entry that names the one it replaces; old entries are not rewritten.

## 20 December 2026: scope (Jack)

**D1. Repository.** `displacement-corridors-africa`, local and private until Jack says otherwise. Python,
DuckDB and GeoParquet for the data; MIT licence for the code; SHA-256 manifest for every downloaded file.

**D2. Sudan scope.** All Sudanese refugee movements are in scope as context (Chad, Egypt, South Sudan, Libya,
Ethiopia, the Central African Republic and every other host), with Darfur to Chad as the featured story.
UNHCR reports returned refugees separately from refugees, so returns are pulled as a separate table and
never drawn as arcs.
*Why:* the 2023 war displaced people in every direction; showing only Chad would misstate the pattern.
UNHCR's data are by country, so "Darfur" is a label for the Sudan to Chad corridor, not a filter.

**D3. H6, conflict versus disaster.** Use IDMC's split of internal displacement into conflict and disasters
(for example the 2024 floods in Nigeria, Niger and Chad) to test "conflict pushes people across borders;
disasters mostly move them within their country". Descriptive only, never causal.

**D4. Hosting relative to population.** Refugees per 1,000 residents in each host country and year, with
World Bank total population (SP.POP.TOTL, CC BY 4.0) as the denominator. The licence is recorded in
`data/README.md` and the manifest.

**D5. Time span.** 2010 to the latest complete UNHCR year: end-2025 if published, otherwise end-2024.
*Applied:* end-2025 is published, so the span is 2010 to 2025. The API also serves 2026 rows (for
example Chad hosting 1,539,780 refugees), which are mid-2026 figures: UNHCR's HDX copy for Chad is dated
to 30 June 2026. The download asks for `yearTo=2025`, so they never enter the data.

**D6. Nigeria and IOM DTM (defaults from the brief, pending Jack's decision in January).** Nigeria enters
with refugee figures only: no DTM and no Nigerian IDP detail beyond IDMC's national totals. No IOM DTM data
anywhere in the project.
*Why:* DTM's terms forbid derivative works without written permission; Nigeria overlaps with Jack's current
work.

**D7. Honesty rules.** UNHCR figures are year-end stocks, labelled "refugees from X living in Y", never
"flows" or "routes". Events are context, never causes. Associations only, never causal claims.

## 20 December 2026: build (day 1)

**B1. UNHCR data.** Downloaded from the Refugee Statistics API with `cf_type=ISO`, for every origin and
every asylum country, 2010 to 2025, as end-year stocks. The scope (origins Mali, Burkina Faso, Niger,
Nigeria, Chad, Cameroon and Sudan) is applied when the database is built, not at download.
*Why global:* hosting load per 1,000 residents needs every refugee a country hosts, not only those from
the seven origins; and H3 compares the Sudan to Chad change with every other origin-host pair. The whole
2010-2025 extract is about 85,000 rows, small enough to pin as one file.
*Latest year:* 2025 (see D5 and `docs/checks.md`).

**B2. The measure behind the arcs.** "Refugees and asylum-seekers" (UNHCR's `refugees` plus
`asylum_seekers`) is the main measure. Refugees alone is kept as a second column.
*Why:* in this region status is often pending for years (for example people from Burkina Faso in the
coastal states are largely asylum-seekers), and prima facie recognition differs by host. Counting only
recognised refugees would make the same movement look large in one host and absent in another.
UNHCR's "other people in need of international protection" column is kept but not added: it is almost
entirely a Latin American category.

**B3. IDMC data from HDX, under the stricter licence.** The GIDD comes from HDX's two global files
(conflict by country and year; disasters by event), GRID 2026 release of 24 May 2026, covering 2008 to
2025. HDX labels them CC BY-IGO; IDMC's API documentation licenses the data CC BY-NC-SA 3.0 IGO. The
project applies the stricter terms: IDMC-derived tables are kept in their own files and marked
CC BY-NC-SA 3.0 IGO, and the README carries a data-licence line. IDMC's API is not used (it needs a key
requested by email; the brief rules out account creation).

**B4. Independent copies for the published-figure checks.** The brief asks for UNHCR totals to be checked
against the Refugee Data Finder's published figures and IDMC totals against the GRID headlines. Both
websites refuse automated fetches, so the checks use the same figures as published through a second
channel: for UNHCR, the per-country CSVs UNHCR publishes on HDX; for IDMC, UNHCR's republication of IDMC's
conflict stocks (the API's `idmc` endpoint). Each pair comes from one database, so these checks show that
the download is consistent with what the publisher distributes, not agreement between independent
sources; `docs/checks.md` says so. One check does reach a published headline: the GRID 2026 report PDF
downloads by script, so its printed 2025 figures for six of the seven countries (new conflict and disaster
displacements, year-end stock) were transcribed by hand into `data/grid2026_headline_figures.csv`, with
page and quote, and compared at the headline's own precision. IDMC's previous release (the GRID 2025
workbook on HDX) was meant as a further copy, but HDX's firewall answers the download script with a
challenge page, and that was not worked around. The World Bank's refugee indicators (SM.POP.REFG) were not added: they come from the same
UNHCR database with a looser definition, so they would add work without adding independence.
`docs/checks.md` lists every mismatch. Jack is asked to spot-check a few figures by hand on the two
websites.

**B5. Boundaries.** Natural Earth 1:50m Admin 0 countries (public domain), stored as GeoParquet, with
country centroids for the arcs.
*Why:* only country outlines and one point per country are needed; geoBoundaries has a different
licence per layer (some share-alike) and OCHA's regional layer covers West and Central Africa only, not
Egypt, Libya or Ethiopia. DuckDB's spatial extension is not used (it downloads code at run time): the
geometry lives in the GeoParquet file and DuckDB holds the point coordinates.

**B6. Conflict events.** UCDP GED 26.1 (1989-2025) filtered to the seven origin countries and aggregated to
country and year (events and best-estimate deaths). Never shown as points on the arcs.

**B7. Population.** World Bank SP.POP.TOTL bulk CSV (WDI, last updated 16 December 2026). Per-1,000 rates
use the host's population in the same year. Where 2025 population is missing, the rate for 2025 is left
empty rather than carried forward.

**B8. Known data quirks, kept visible.** Burkina Faso's IDMC conflict stock is 2,062,534 for 2023, 2024 and
2025 (the government's March 2023 count, carried forward), so ratios built on it after 2023 are artefacts.
Nigeria's 2013 IDMC stock (3,300,000) differs from UNHCR's copy of IDMC's figure (1,033,000). Libya's
Sudanese stock jumped from 31,103 (2023) to 639,166 (2025), which reads as registration catching up as
much as arrivals. UNHCR's 2025 United States row with origin "unknown" (+1,450,784) is excluded from any
global comparison by filtering non-country origin codes. Every chart that touches these says so.

**B9. Day-2 verdicts** are in `findings_day2.md`: H1 partly holds, H2 partly holds, H3 holds, H4 holds
(Mali the exception), H6 holds as a description; a single association layer is justified.

**B10. H1's coastal states** are Côte d'Ivoire, Ghana, Togo and Benin, as the plan suggested. Niger is an
origin in the Sahel group and a host in the Lake Chad group, so no person is counted twice in one test.

**B11. Hosting load is computed both ways:** everyone a country hosts (all origins) and the part from the
seven origins. The world ranking uses all origins, because that is the load the host carries; the
region's story uses the seven-origin part, which is what the arcs show.

**B12. Arc measure confirmed (20 Dec 2026).** Jack confirmed B2: refugees plus asylum-seekers is the
measure on every arc and chart, labelled "refugees and asylum-seekers" wherever a number appears;
refugees alone stays as a second column in the tables.

**B13. IDMC licence, final.** No email to IDMC. The data stays under CC BY-NC-SA 3.0 IGO (the stricter
reading, B3), and every chart or table that uses it carries that licence line in its caption or notes.
The JSON files behind those charts (`case_study/data/`) are IDMC-derived where they say so.

**B14. UNHCR terms of use, confirmed from the terms page.** The Refugee Population Statistics Database
is CC BY 4.0 "except where otherwise provided". The credit is "UNHCR Refugee Population Statistics
Database"; wherever a dataset is linked, the Terms of Use URL (https://www.unhcr.org/terms-use-datasets)
is given beside it. Third-party datasets are excluded from that licence: UNHCR's `idmc` endpoint is
IDMC's data under IDMC's terms, and is used here only for the consistency check in B4.

**B15. The UNHCR check, closed as far as a script can take it.** The HDX copies are accepted as the
second channel and labelled a consistency check (B4). A check against a printed source was tried: UNHCR's
Global Trends 2025 report PDF, four URL forms on unhcr.org, all answered HTTP 403 on 20 December 2026,
as unhcr.org does for every script. So two figures go to Jack to read by hand on the Refugee Data
Finder: Sudanese refugees in Chad at the end of 2023 (923,323) and of 2025 (1,330,950).

**B16. One statistical layer.** Rank correlations (Spearman) between a country-year's change in people
abroad and, in turn, its new conflict displacements, its new disaster displacements and its UCDP
best-estimate deaths, over the seven origins and 2011 to 2025. Each comes with a 95% percentile
bootstrap interval from 2,000 resamples of the country-years (`src/corridors/stats.py`), and every
label says "association". No model, no lag search, no cause.

**B17. deck.gl from a CDN, pinned.** The hero's arcs use deck.gl 9.4.2 (MIT). Its single-file build is
2,091,585 bytes: under the repo's 2 MiB limit by 5 KB, and a two-megabyte minified file is not something
a small repo should carry. The page loads it from jsDelivr at a fixed version with a Subresource
Integrity hash (so a changed file is refused), and no basemap tiles: the country outlines come from
the Natural Earth file (B5) as GeoJSON. If the script does not load, the page says so and the table view
of the same numbers stands in.

**B18. House style and closeread.** `case_study/style/` holds verbatim copies of the site's `jp-viz.css`,
`jp-viz.js`, `theme.scss` and `theme-dark.scss` at the site's commit `48226ce` (20 December 2026;
`SOURCE.md` there). The scroll layout is closeread 1.0.1 (MIT), copied from Project A's case study, so
the page renders with Quarto alone and can move to the site unchanged.

**B19. What the hero shows.** Sudan only, 2022 to 2025, hosts with at least 1,000 Sudanese refugees and
asylum-seekers in any of those years. Each arc's width follows the year-end stock; the host's circle is
that stock per 1,000 of the host's residents (World Bank, same year). The play button moves between
year-end stocks, and the caption says that the arcs are where people were living at each year's end,
never a route or a flow. Hover and the table give origin, host, year, people, change from the year
before and the source. The timeline below is context, dated and sourced, never a cause.

**B20. The spoiler's share (20 Dec 2026, revisions).** The first draft said Sudan accounts for 56% of the
rise since 2010; that figure was Sudan's 2022-2025 increase over the whole period's rise. The page now
uses Sudan's own 2010-2025 share, 3,350,070 of the seven origins' 5,059,031 (66%, computed in
`scripts/build_visual_data.py` and written to `arcs.json`), and says "two thirds ... nearly all of it
since 2022". The floods sentence now holds for all three countries: the number abroad rose by 82,227
in all against 3,741,764 displacements inside, one for every 45.5, also computed in the script.

**B21. A printed UNHCR check.** Jack's chat read UNHCR's Global Trends 2025 page and the Global Report
2025 Sudan situation overview; the figures are transcribed with URLs and quotes in
`data/unhcr_printed_figures.csv` and compared at the printed precision (`unhcr_printed_check`). All six
agree: Sudanese refugees worldwide 2,820,737 against "2.8 million", the 2024 to 2025 change 34.7%
against "35 per cent", IDMC's 9,116,896 against "9.1 million", and in UNHCR's seven situation countries
2,722,816 refugees, 888,353 asylum-seekers and 651,456 returns against 2.7 million, 888,000 and 651,000.
Jack's two-figure hand check on the Refugee Data Finder is therefore optional.

**B22. The hero, second pass.** The frame is fixed to Africa, the Middle East and southern Europe (fitted
to lon -20 to 62, lat -36 to 48). Hosts beyond it are drawn as stubs from Sudan to the frame's edge and
summed in one note ("beyond the frame: N countries, M people"), so no arc leaves the frame unexplained.
Chad's arc is drawn last, thicker and in full orange; every other arc is muted and brightens on hover;
the host circles are outlines drawn beneath the arcs; only Sudan, Chad and the four largest other hosts
of the year are labelled, the rest on hover and in the table.

**B23. Steps 1 and 2 as a unit chart.** Each dot is 20,000 people: those displaced inside a country in
the year sit in one block, those who were counted abroad at the year's end past a dashed border. Moving
from the 2024 floods to Sudan's 2023 re-deals the dots with a FLIP animation through the Web Animations
API (the site's GLEAM page's approach, no chart library), off under `prefers-reduced-motion`. The paired
bars and the table stay behind the Table button as the text alternative, with a hidden summary sentence
for screen readers. Chosen over the bars after screenshots of both: the Sudan block beside the floods'
rows shows the scale at a glance, and the lone dots abroad say "one for every 45" without a number.

**B24. Hero labels placed by collision test, each frame.** Each label tries the side written down for
it, then the other seven, first close to its circle and then stepping out (12 to 60 px) with a thin
leader line, and takes the first place that crosses no arc, no circle and no other label; it keeps that
place while it stays clear, so labels do not jump during play. The arcs are traced in pixels with
deck.gl's own curve (a paraboloid of height 0.9 tilted 35°, which at pitch 0 bows sideways by
height × sin 35°), so the test sees what is drawn. A narrow frame (under 560 px) labels Sudan, Chad and
the two largest hosts only. Label backgrounds are near-opaque. Checked for every year 2022 to 2025 at
1280 and 390 px, light and dark: nothing in the way (the page exposes the result as
`labelReport` on the hero element). `?year=` opens the hero at a given year for such checks. (Jack's
note of 20 December: the "S. Sudan" label was crossed by an arc.)

**B25. Unit-chart wording: displacements, not people who stayed.** IDMC's new displacements count
movements: one person displaced twice is counted twice, and nobody is known to have "stayed". The
legend now reads "new displacements inside the country, floods / conflict (IDMC)" and "one more person
abroad at the year's end (UNHCR)", "each dot 20,000" carries no unit (the legend does: displacements
for IDMC, people for UNHCR), the step and spoiler say "caused 3.7 million displacements" and "for every
45 displacements at home", the table says "change in people abroad", and the notes say that one person
can be counted more than once. (Jack's note of 20 December.)

**B26. The page passes its browser tests: panels, keys, focus, the re-deal.** 21 December 2026, from
the coordinator's test of the page inside the website (five failures, all in `case_study/`). (1) The
page's arrow-key handler stopped closeread's own handler only after returning early for form controls,
so Right on the year slider also scrolled the story to its first step; it now stops propagation first,
as Project A's B23 does. (2) closeread stacks the sticky panels and fades the inactive ones to opacity 0
but leaves them on top: a click on a step's Table button landed on the invisible timeline, and dozens of
Tab stops fell inside invisible panels. An inactive panel now takes no pointer and becomes
`visibility: hidden` once its 0.5 s fade has ended, with `transition: none` under reduced motion (the
same rule as Project A's). (3) The timeline lane's SVG was `aria-hidden` yet held focusable marks; it is
now an exposed, labelled group, and only its axis years and mark numbers are hidden as decoration (each
mark carries its own label). (4) The Sudan step overflows its 52 svh box at 390 px with nothing
focusable inside; each stage is now a labelled region that takes a tab stop only while its content
overflows, and so does a table wider than its box (the site theme makes tables scroll sideways, and the
hero's table does so at 390 px); a resize and a mutation observer keep that current. (5) The unit chart's ResizeObserver
re-showed the dots without animation whenever the host's size changed, which `show()` itself does by
setting the height, so the re-deal was cancelled one frame after it started; the observer now re-lays
only on a width change. Checked in headless Edge at 1280 and 390 px, light and dark, with motion on and
reduced: the slider by keys (the page does not move) and by pointer, Play, the Chad arc's tooltip, every
Table button (the click lands, the table shows and hides), the dots regrouping (every animation runs its
course and none is cancelled; a jump under reduced motion), Tab order (no stop inside a hidden panel,
every stop with a visible ring), no sideways scroll, and axe with every fold open. Also from the same
note: the card description was one character over the listing's 160 and now reads "floods that barely
showed abroad" (158 characters, also in the page's front matter); the January 2022 Burkina Faso source
is dated 25 January 2022, as the story is; the 30 September 2022 coup cites UN News 1129117, since the
story cited before could not be confirmed, and its text says what that story says; and all 13 links
that refuse scripts were opened by hand on 21 December (`checks.md`).

**B27. H5 was dropped before testing.** The sixth hypothesis of the plan, food security where people
arrive, needs IPC or Cadre Harmonisé phase data for the host areas, which the day 1 to 2 brief left out,
so five hypotheses were tested and have verdicts (`findings_day2.md`) and the README and the page say so
(21 December 2026). A possible later extension, not a finding.

**B28. Unit-chart count labels wrap under their block.** At 390 px the Sudan row's "new displacements
inside, conflict" label ran into "+826,799 abroad". The inside count label is now limited to its block's
width and may wrap, and a narrow frame leaves room for two lines between rows; wide frames are unchanged.
Checked at 390 and 1280 px, light and dark (21 December 2026).
