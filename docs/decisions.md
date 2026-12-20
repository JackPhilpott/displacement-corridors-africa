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
