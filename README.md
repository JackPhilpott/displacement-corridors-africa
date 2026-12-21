# Sudan in every direction: displacement across the Sahel, Lake Chad and Darfur, 2010 to 2025

[![CI](https://github.com/JackPhilpott/displacement-corridors-africa/actions/workflows/ci.yml/badge.svg)](https://github.com/JackPhilpott/displacement-corridors-africa/actions/workflows/ci.yml)

**Status.** Data, checks and findings are done, and the case study is live at
[jackphilpott.github.io/work/displacement-corridors.html](https://jackphilpott.github.io/work/displacement-corridors.html).

Where were people displaced from Mali, Burkina Faso, Niger, Nigeria, Chad, Cameroon and Sudan living at
the end of each year from 2010 to 2025, and how did that compare with displacement inside those
countries? Six hypotheses were written down before the data came in. Five were tested (a creep south to
the coastal states, a Lake Chad plateau, the scale of Sudan's war, inside against abroad, floods against
conflict) and each has a verdict in the repo's findings; the sixth, food security where people arrive,
was dropped before testing. Everything is open data, downloaded by script and checked against the
figures the publishers print.

Three rules hold throughout. UNHCR's figures are year-end stocks, "refugees from X living in Y" on
31 December, never flows or routes: the arcs join country centroids and say nothing about how anyone
travelled. Events are context, never causes. Every association is reported as an association.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/figures/hero_2025_dark.png">
  <img src="docs/figures/hero_2025_light.png" width="1000" alt="Map of Africa, the Middle East and southern Europe with arcs from Sudan to each country hosting Sudanese refugees and asylum-seekers at the end of 2025. The arc to Chad is orange and widest; the rest are teal. Circles at each host are scaled to refugees per 1,000 residents. A corner note reads: beyond the frame, 9 countries, 80,571 people.">
</picture>

*People from Sudan living in each host country at the end of 2025 (UNHCR; World Bank population for the
circles). The [case study](https://jackphilpott.github.io/work/displacement-corridors.html) plays the four year-ends from 2022 and scrolls through the rest
of the story.*

## What the data says

Every number is from the run of 20 December 2026 on the files pinned in `data/manifest.csv`
([docs/findings_day2.md](docs/findings_day2.md), [case_study/data/](case_study/data/)).

1. **One war.** People abroad from the seven origins rose from 518,724 (end-2010) to 5,577,755
   (end-2025). Sudan accounts for 3,350,070 of the 5,059,031 increase (66%), nearly all of it since 2022:
   Sudanese abroad went from 924,026 to 3,761,034 in three years.
2. **Sudan to Chad in 2023 is the largest one-year change of any pair** among the seven origins in
   2011 to 2025 (+519,417, from 405,896 to 925,313), and the tenth largest of 121,800 origin-host pair-years
   worldwide. By end-2025 Chad hosted 1,334,595 Sudanese, 63.5 for every 1,000 Chadians.
3. **Floods move people inside, not across borders.** The 2024 floods caused 3,741,764 new displacements
   inside Niger, Chad and Nigeria; the three countries' people abroad rose by 82,227 in all, about one for
   every 45 displacements at home. Sudan's 2023 moved both: 6,038,666 new conflict displacements inside and
   826,799 more people abroad.
4. **Inside outnumbers abroad, except in Mali.** Six of the seven countries have several internally
   displaced people for every one abroad (medians of 4.0 to 10.8 over 2010 to 2025); Mali's median is 1.1,
   and in 2025 more Malians were abroad (543,367) than displaced inside (408,646).
5. **An association, not a cause.** Across the country-years, Spearman's rank correlation between the
   year's change in people abroad and the same year's new conflict displacements is 0.61 (95% bootstrap
   interval 0.46 to 0.74, 95 country-years); with new disaster displacements it is 0.02 (−0.19 to 0.22);
   with UCDP battle deaths 0.62 (0.46 to 0.75).
6. **The coastal creep is real, late and Burkinabè.** The share of Sahel refugees in Côte d'Ivoire, Ghana,
   Togo and Benin was under 0.2% to 2020, then 15.5% (2023), 18.5% (2024) and 15.1% (2025); 154,000 of the
   161,677 there in 2025 are from Burkina Faso. The larger moves of 2025 were sideways, to Mauritania and
   Mali.
7. **Hosting load.** Libya (85.7 per 1,000 residents), Chad (65.0), Mauritania (57.4) and South Sudan
   (46.9) carry four of the seven heaviest refugee loads in the world in 2025, almost all of it from the
   seven origins.

Checks ([docs/checks.md](docs/checks.md)): the UNHCR extract matches UNHCR's per-country copies on HDX in
4,249 of 4,249 rows; the IDMC files match all 18 headline figures printed in the GRID 2026 report; six
Sudan figures printed by UNHCR (Global Trends 2025, Global Report 2025) match the extract at the printed
precision. Every mismatch between IDMC's file and UNHCR's republication of it is listed there too.

## How it works

- `scripts/download_*.py` fetch every file from its publisher (UNHCR's Refugee Statistics API, HDX, the
  World Bank API, UCDP, Natural Earth); `data/manifest.csv` pins each file's SHA-256 and the script stops
  if a source changes.
- `scripts/build_duckdb.py` loads them into DuckDB (`data/corridors.duckdb`, not committed) with the
  boundaries as GeoParquet, and defines the views the analysis uses (arcs, returns, hosting load, inside
  against abroad).
- `scripts/check_totals.py` compares the loaded totals with the published copies and the printed
  headlines and writes `docs/checks.md`.
- `notebooks/day2_hypotheses.ipynb` tests the hypotheses and writes `outputs/`;
  `docs/findings_day2.md` records the verdicts.
- `scripts/build_visual_data.py` writes the small JSON files behind the case study, including the
  bootstrap intervals (`src/corridors/stats.py`).
- `case_study/` is a [closeread](https://github.com/qmd-lab/closeread) scroll story in the house chart
  style: [deck.gl](https://deck.gl/) arcs with labels placed by a collision test each frame, a unit chart
  re-dealt with the Web Animations API, small multiples, a line chart, a dot-and-interval chart and a
  sourced timeline, all hand-written SVG and JavaScript. Every chart has a table as its text alternative
  and carries its source and licence; the page respects `prefers-reduced-motion` and dark mode.
- The pure logic (downloads and the manifest, loading, comparisons, analysis, statistics) has unit tests;
  ruff and pytest run in CI on every push.

## Quick start

```
python -m venv .venv && .venv/Scripts/activate      # or source .venv/bin/activate
pip install -r requirements.txt
python scripts/download_all.py                       # about 50 MB into data/raw/, pinned in data/manifest.csv
python scripts/build_duckdb.py                       # data/corridors.duckdb and data/interim/countries.parquet
python scripts/check_totals.py                       # docs/checks.md
pytest -q && ruff check .
python scripts/build_visual_data.py                  # case_study/data/*.json
quarto render case_study/index.qmd                   # the scroll story, case_study/index.html
```

Quarto 1.11 or later is needed for the last step (closeread is vendored in `case_study/_extensions/`).
`docker build -t displacement-corridors-africa . && docker run --rm displacement-corridors-africa` runs
the tests in a container.

## Data, licences and limitations

| Source | Used for | Licence |
| :- | :- | :- |
| [UNHCR Refugee Population Statistics Database](https://www.unhcr.org/refugee-statistics/), through the [Refugee Statistics API](https://api.unhcr.org/docs/refugee-statistics.html) | refugees, asylum-seekers and returned refugees by origin, host and year; the per-country copies on [HDX](https://data.humdata.org/organization/unhcr) as a check | CC BY 4.0 except where otherwise provided, under UNHCR's [terms of use for datasets](https://www.unhcr.org/terms-use-datasets). Credit: UNHCR Refugee Population Statistics Database |
| [IDMC Global Internal Displacement Database](https://www.internal-displacement.org/database/displacement-data/), GRID 2026 release, via HDX | new and total internal displacements by conflict and by disaster | **CC BY-NC-SA 3.0 IGO.** Every IDMC-derived table, figure and data file in this repo is marked with it (`outputs/tables/idmc/LICENCE.md`, `outputs/figures/README.md`, `case_study/data/README.md`, `docs/checks.md`) and carries the same terms. IDMC does not endorse this project |
| [World Bank WDI, population (SP.POP.TOTL)](https://data.worldbank.org/indicator/SP.POP.TOTL) | refugees per 1,000 residents of the host | [CC BY 4.0](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) |
| [UCDP Georeferenced Event Dataset 26.1](https://ucdp.uu.se/downloads/) | battle-related deaths by country and year, as context | CC BY 4.0 (Sundberg and Melander 2013; Davies, Pettersson and Öberg 2026) |
| [Natural Earth](https://www.naturalearthdata.com/) 1:50m Admin 0 countries | the map outlines, simplified | public domain |
| Timeline events | eight dated events on the case-study page, one source each (UN News, OCHA, UNHCR, a UN Secretary-General report) in `data/timeline_events.csv` | links to the sources |

The code is MIT (`LICENSE`). Not used: IOM DTM (its terms on HDX forbid derivative works) and ACLED
(registration, no redistribution). Details and the full attribution wording are in
[data/README.md](data/README.md).

Limitations: year-end stocks hide everything that happens within a year, and a change from one year-end to
the next mixes arrivals, departures, recognitions, returns and registration catching up (Libya's Sudanese
count went from 31,103 in 2023 to 639,166 in 2025). Asylum-seeker counts depend on each host's
registration. IDMC's new displacements count movements, not people, so one person can be counted more than
once; Burkina Faso's IDMC conflict stock is one figure carried from 2023 to 2025; Nigeria's 2013 stock
differs between IDMC's file and UNHCR's copy. Seven countries and fifteen years give about 95 country-years
for the correlations: enough for a rank, not for anything finer. The boundaries shown do not imply any
position on their status. Nothing here is a forecast.

## Related

- [south-sudan-food-security-early-warning](https://github.com/JackPhilpott/south-sudan-food-security-early-warning):
  the same war seen from the south. The 386,793 South Sudanese who returned from Sudan in 2023 are the wave
  that project's open-data model never saw.
- [jackphilpott.github.io](https://jackphilpott.github.io): the [case study](https://jackphilpott.github.io/work/displacement-corridors.html) is published there.

Built with AI-assisted development, reviewed and tested by me.
