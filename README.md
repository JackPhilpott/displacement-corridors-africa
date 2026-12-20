# Where do people go? Displacement across the Sahel, Lake Chad and Darfur

*Work in progress (days 1 to 4: data, findings and the case-study page). Local and private.*

A data story about fifteen years of displacement out of Mali, Burkina Faso, Niger, Nigeria, Chad,
Cameroon and Sudan, built from open data: UNHCR's year-end refugee statistics, IDMC's internal
displacement database, UCDP conflict events, World Bank population and Natural Earth boundaries.

UNHCR's figures are year-end stocks: "refugees from X living in Y", never flows or routes. Events are
context, never causes. Every association is reported as an association.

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

The case study (`case_study/`) is a [closeread](https://github.com/qmd-lab/closeread) page in the house
chart style: deck.gl arcs of where people from Sudan were living at each year's end, paired bars of
displacement inside against the change abroad, small multiples for Burkina Faso, a Lake Chad line
chart, one rank correlation with a bootstrap interval, and a sourced timeline. Every chart carries its
source and licence and has a table as its text alternative.

See [docs/findings_day2.md](docs/findings_day2.md) for what the data says (hypotheses H1 to H6 tested in
[notebooks/day2_hypotheses.ipynb](notebooks/day2_hypotheses.ipynb)), [docs/checks.md](docs/checks.md) for
the checks against published figures, [docs/decisions.md](docs/decisions.md) for every decision and
[data/README.md](data/README.md) for the sources, licences and what was left out. IDMC-derived tables are licensed CC BY-NC-SA 3.0 IGO; everything
else from the data is CC BY 4.0 or public domain; the code is MIT.

Built with AI-assisted development, reviewed and tested by me.
