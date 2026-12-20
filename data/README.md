# Data

`data/raw/` and `data/interim/` are not committed. The scripts in `scripts/` fetch the raw files again,
and `data/manifest.csv` records what they fetched.

## The manifest

[`manifest.csv`](manifest.csv) has one row per downloaded file: source, path under `data/raw/`, URL, size
in bytes, SHA-256, download time (UTC) and a note (for HDX files the dataset, resource and HDX's "last
modified" date; for API extracts the number of pages and rows).

- The first download of a file **pins** its SHA-256 in the manifest.
- Every later download is checked against it. A file that is already there and matches is not downloaded
  again.
- If a source has changed (UNHCR revises past years at every release; HDX republishes), the script stops
  with both hashes. Look at the new file, rebuild the database, compare, and rerun with `--repin`.
- HDX files are found by dataset and resource name through the HDX API, because HDX gives a file a new ID
  when it is republished.
- UNHCR API extracts are fetched page by page and written as one CSV, so the manifest pins the data as
  the API served them on the download day.

## Sources and licences

| Script | Files in `data/raw/` | Source | Licence and attribution |
| :- | :- | :- | :- |
| `download_unhcr.py` | `unhcr/population_2010_2025.csv`, `unhcr/solutions_2010_2025.csv`, `unhcr/idmc_2010_2025.csv` | UNHCR Refugee Population Statistics Database, through the [Refugee Statistics API](https://api.unhcr.org/docs/refugee-statistics.html) | [CC BY 4.0](https://www.unhcr.org/terms-use-datasets). Credit "UNHCR Refugee Population Statistics Database". The `idmc` endpoint republishes IDMC's figures and is used only as a cross-check |
| `download_unhcr_hdx.py` | `unhcr_hdx/residing_<iso3>.csv` for 12 asylum countries | The same UNHCR figures as published on [HDX](https://data.humdata.org/organization/unhcr), one dataset per country | CC BY-IGO on HDX. Used only to check the API totals |
| `download_idmc.py` | `idmc/idmc_conflict_global.csv`, `idmc/idmc_disasters_global.csv`, `idmc/IDMC-GRID-2026-Global-Report-on-Internal-Displacement.pdf` | Internal Displacement Monitoring Centre, [Global Internal Displacement Database](https://www.internal-displacement.org/database/displacement-data/), via HDX | HDX labels the files CC BY-IGO; IDMC's [API documentation](https://www.internal-displacement.org/database/api-documentation/) licenses the data **CC BY-NC-SA 3.0 IGO**. This project applies the stricter terms: every IDMC-derived table and figure is marked CC BY-NC-SA 3.0 IGO. Citation: "Internal Displacement Monitoring Centre. Global Internal Displacement Database. IDMC (2026)" |
| `download_worldbank.py` | `worldbank/API_SP.POP.TOTL.zip` | World Bank, World Development Indicators, [Population, total (SP.POP.TOTL)](https://data.worldbank.org/indicator/SP.POP.TOTL) | [CC BY 4.0](https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets) |
| `download_ucdp.py` | `ucdp/ged261-csv.zip` | Uppsala Conflict Data Program, [Georeferenced Event Dataset 26.1](https://ucdp.uu.se/downloads/) | CC BY 4.0, citing Sundberg and Melander (2013) and Davies, Pettersson and Öberg (2026) |
| `download_boundaries.py` | `boundaries/ne_50m_admin_0_countries.zip` | [Natural Earth](https://www.naturalearthdata.com/) 1:50m Admin 0 countries | Public domain |

## The two hand-made inputs

[`timeline_events.csv`](timeline_events.csv) holds the eight dated events on the case-study page's
timeline, each with its source title and URL (UN News, OCHA, UNHCR, a UN Secretary-General report).
They are context beside the charts, never a cause.

[`grid2026_headline_figures.csv`](grid2026_headline_figures.csv) transcribes the headline figures printed
in IDMC's Global Report on Internal Displacement 2026 (the PDF above) for the seven countries: new
conflict and disaster displacements in 2025 and the year-end stock, each with the page and the quoted
wording. `scripts/check_totals.py` compares the HDX files with them at the headline's own precision.

`scripts/download_all.py` runs all six. `scripts/build_duckdb.py` loads them into `data/corridors.duckdb`
and writes the boundaries as GeoParquet; `scripts/check_totals.py` compares the loaded totals with the
published copies and writes `docs/checks.md`.

## Not used, and why

- **IOM DTM** (any dataset): DTM's terms forbid derivative works without IOM's written permission, and the
  brief rules it out for now.
- **IDMC API**: needs a key requested by email.
- **IDMC's GRID 2025 workbook on HDX** (the previous release, for a cross-check): HDX's firewall answers the
  script with a challenge page instead of the file. Not worked around; the cross-check uses UNHCR's copy of
  IDMC's figures instead.
- **ACLED**: event data need registration, and the licence bars redistribution.
- **UNHCR's own `idps` column**: it mixes UNHCR, government and IDMC figures and carries values forward
  (Burkina Faso 2024 and 2025 repeat the government figure of March 2023). IDMC is used instead.
