# Checks against published figures

Written by `scripts/check_totals.py` from the files pinned in `data/manifest.csv`. Both source
websites refuse automated fetches, so each check uses the same figures as published through a
second channel (decision B4 in `decisions.md`). Each pair comes from one database, so a match shows
that the download is consistent with what the publisher distributes, not agreement between
independent sources. Two checks reach figures the publishers chose to print: IDMC's GRID 2026
headlines and UNHCR's Global Trends 2025 and Global Report 2025.

**Latest UNHCR year with data: 2025.** The project uses 2010 to 2025 (decision D5).

The IDMC figures in this file are from the Internal Displacement Monitoring Centre's Global
Internal Displacement Database (IDMC, 2026), licensed CC BY-NC-SA 3.0 IGO; the UNHCR figures are
from the UNHCR Refugee Population Statistics Database (CC BY 4.0,
https://www.unhcr.org/terms-use-datasets).

## UNHCR: API extract against the per-country CSVs on HDX

Asylum countries checked: TCD, NER, CMR, MRT, EGY, SSD, BFA, MLI, NGA, SDN, CIV, TGO; years 2010 to 2025.

### UNHCR rows

- Country-years or rows compared: 4,249; matching: 4,249; mismatching: 0 (including rows with a non-zero value on one side only).
- Rows only in the first source: 0; only in the second: 0 (all-zero rows that one product drops are not counted as mismatches).
- The HDX files write the origin codes UKN (unknown) and STA (stateless) where the API writes UNK and XXA; the check maps them before comparing.

### UNHCR asylum-country totals

- Country-years or rows compared: 191; matching: 191; mismatching: 0 (including rows with a non-zero value on one side only).
- Rows only in the first source: 0; only in the second: 0 (all-zero rows that one product drops are not counted as mismatches).

## UNHCR: API extract against figures printed by UNHCR

unhcr.org refuses scripts, so the figures in `data/unhcr_printed_figures.csv` were read by hand
from UNHCR's Global Trends 2025 web page and the Global Report 2025 Sudan situation overview (URLs
and quotes in the file) and are compared at the printed precision. Sudanese refugees worldwide
exclude the non-country origin codes; the situation set is UNHCR's seven neighbouring hosts.

### UNHCR API extract against figures printed by UNHCR

- Country-years or rows compared: 6; matching: 6; mismatching: 0 (including rows with a non-zero value on one side only).
- Rows only in the first source: 0; only in the second: 0 (all-zero rows that one product drops are not counted as mismatches).
- Compared at the precision of each printed figure (see `round_like`); the percentage to whole points.
- Situation countries: EGY, ETH, LBY, SSD, TCD, UGA, CAF; the report's set may differ.

All figures compared:

| measure                            | year   | our_value   | our_rounded   | printed   | source                                             |
|:-----------------------------------|:-------|:------------|:--------------|:----------|:---------------------------------------------------|
| sudanese_refugees_world            | 2025   | 2,820,737   | 2800000       | 2800000   | UNHCR Global Trends 2025 (web page, 11 June 2026)  |
| sudanese_refugees_world_change_pct | 2025   | 34.7        | 35            | 35        | UNHCR Global Trends 2025 (web page, 11 June 2026)  |
| sudan_idps_idmc                    | 2025   | 9,116,896   | 9100000       | 9100000   | UNHCR Global Trends 2025 (web page, 11 June 2026)  |
| sudan_situation_refugees           | 2025   | 2,722,816   | 2700000       | 2700000   | UNHCR Global Report 2025, Sudan situation overview |
| sudan_situation_asylum_seekers     | 2025   | 888,353     | 888000        | 888000    | UNHCR Global Report 2025, Sudan situation overview |
| sudan_situation_returned_refugees  | 2025   | 651,456     | 651000        | 651000    | UNHCR Global Report 2025, Sudan situation overview |

## IDMC: HDX files against the headline figures printed in the GRID 2026 report

The report PDF is pinned in the manifest; `data/grid2026_headline_figures.csv` transcribes its
figures with page numbers and quotes. This is the one check against a figure the publisher chose
to print, rather than a second copy of the database.

### IDMC HDX files against GRID 2026 headline figures

- Country-years or rows compared: 18; matching: 18; mismatching: 0 (including rows with a non-zero value on one side only).
- Rows only in the first source: 0; only in the second: 0 (all-zero rows that one product drops are not counted as mismatches).
- Compared at the precision of each printed headline (see `round_like`).

All figures compared:

| iso3   |   year | measure        |   hdx_value |   hdx_rounded |   grid_headline |   page |
|:-------|-------:|:---------------|------------:|--------------:|----------------:|-------:|
| NGA    |   2025 | conflict_new   |      353624 |        354000 |          354000 |      8 |
| NGA    |   2025 | disaster_new   |      153254 |        153000 |          153000 |      8 |
| NGA    |   2025 | conflict_stock |     3495705 |       3500000 |         3500000 |     20 |
| BFA    |   2025 | conflict_new   |      315738 |        316000 |          316000 |      8 |
| BFA    |   2025 | disaster_new   |         211 |           210 |             210 |      8 |
| BFA    |   2025 | conflict_stock |     2062534 |       2100000 |         2100000 |     20 |
| TCD    |   2025 | conflict_new   |       36144 |         36000 |           36000 |      8 |
| TCD    |   2025 | disaster_new   |       89245 |         89000 |           89000 |      8 |
| TCD    |   2025 | conflict_stock |      592630 |        593000 |          593000 |     20 |
| NER    |   2025 | conflict_new   |      166128 |        166000 |          166000 |      8 |
| NER    |   2025 | disaster_new   |        1894 |          1900 |            1900 |      8 |
| NER    |   2025 | conflict_stock |      392474 |        392000 |          392000 |     20 |
| MLI    |   2025 | conflict_new   |       95460 |         95000 |           95000 |      8 |
| MLI    |   2025 | disaster_new   |        5878 |          5900 |            5900 |      8 |
| MLI    |   2025 | conflict_stock |      408646 |        409000 |          409000 |     20 |
| SDN    |   2025 | conflict_new   |     1732551 |       1733000 |         1733000 |      8 |
| SDN    |   2025 | disaster_new   |       30175 |         30000 |           30000 |      8 |
| SDN    |   2025 | conflict_stock |     9116896 |       9100000 |         9100000 |      9 |

## IDMC: GIDD conflict stock (HDX) against IDMC's figures as republished by UNHCR

### IDMC conflict stock, seven origins

- Country-years or rows compared: 95; matching: 72; mismatching: 28 (including rows with a non-zero value on one side only).
- Rows only in the first source: 5; only in the second: 0 (all-zero rows that one product drops are not counted as mismatches).
- The HDX conflict file never says 'conflict'; the match with UNHCR's republication of IDMC's conflict stocks for 2016-2024 confirms that reading. The 2010-2015 differences are between IDMC vintages: UNHCR's copy carries older figures (for example Sudan 2010, 1,624,100 against 4,800,000).

Mismatches:

| iso3   |   year |        idps_left |       idps_right | _merge    |
|:-------|-------:|-----------------:|-----------------:|:----------|
| CMR    |   2014 |  40000           |  53420           | both      |
| CMR    |   2015 | 123959           | 108966           | both      |
| MLI    |   2012 | 230000           | 227206           | both      |
| MLI    |   2013 | 218000           | 217811           | both      |
| MLI    |   2014 |  61600           |  61621           | both      |
| MLI    |   2015 |  49883           |  61958           | both      |
| NER    |   2010 |  11000           |    nan           | left_only |
| NER    |   2011 |  11000           |    nan           | left_only |
| NER    |   2012 |  11000           |    nan           | left_only |
| NER    |   2013 |  11000           |    nan           | left_only |
| NER    |   2014 |  11000           |    nan           | left_only |
| NER    |   2015 | 152926           | 137337           | both      |
| NGA    |   2010 |    nan           |      1.103e+06   | both      |
| NGA    |   2011 |    nan           |      1.033e+06   | both      |
| NGA    |   2012 |    nan           |      1.033e+06   | both      |
| NGA    |   2013 |      3.3e+06     |      1.033e+06   | both      |
| NGA    |   2014 |      1.0753e+06  |      1.18299e+06 | both      |
| NGA    |   2015 |      2.09581e+06 |      2.09574e+06 | both      |
| NGA    |   2025 |      3.4957e+06  |      3.65298e+06 | both      |
| SDN    |   2010 |      4.8e+06     |      1.6241e+06  | both      |
| SDN    |   2011 |      2.2e+06     |      2.42252e+06 | both      |
| SDN    |   2012 |      3e+06       |      1.8733e+06  | both      |
| SDN    |   2013 |      2.4267e+06  |      1.8733e+06  | both      |
| SDN    |   2014 |      3.1e+06     |      2.19283e+06 | both      |
| SDN    |   2015 |      3.18229e+06 |      3.21823e+06 | both      |
| TCD    |   2010 | 171000           | 170531           | both      |
| TCD    |   2014 |  71000           |  70000           | both      |
| TCD    |   2015 | 107157           |  80593           | both      |

### IDMC conflict stock, all countries

- Country-years or rows compared: 834; matching: 599; mismatching: 306 (including rows with a non-zero value on one side only).
- Rows only in the first source: 131; only in the second: 16 (all-zero rows that one product drops are not counted as mismatches).

Mismatches (first 40):

| iso3   |   year |   idps_left |   idps_right | _merge     |
|:-------|-------:|------------:|-------------:|:-----------|
| AB9    |   2011 |         nan |        20000 | right_only |
| AB9    |   2012 |         nan |        20000 | right_only |
| AB9    |   2013 |         nan |        20000 | right_only |
| AB9    |   2015 |       82000 |        20000 | both       |
| AFG    |   2010 |      352000 |       351907 | both       |
| AFG    |   2011 |      450000 |       447524 | both       |
| AFG    |   2012 |      492000 |       486298 | both       |
| AFG    |   2013 |      631000 |       631286 | both       |
| ARM    |   2010 |        8400 |         8399 | both       |
| ARM    |   2011 |        8400 |         8399 | both       |
| ARM    |   2012 |        8400 |         8399 | both       |
| ARM    |   2013 |        8400 |         8399 | both       |
| ARM    |   2014 |        8400 |         8399 | both       |
| ARM    |   2015 |        8400 |         8399 | both       |
| AZE    |   2013 |      543400 |       609029 | both       |
| AZE    |   2014 |      568892 |       622892 | both       |
| AZE    |   2015 |      564220 |       618220 | both       |
| BDI    |   2010 |      100000 |       157167 | both       |
| BDI    |   2011 |       78800 |        78796 | both       |
| BDI    |   2012 |       78800 |        78948 | both       |
| BDI    |   2013 |       78900 |        78948 | both       |
| BDI    |   2014 |       77600 |        78948 | both       |
| BDI    |   2015 |       99300 |       100518 | both       |
| BEN    |   2025 |       26415 |        36792 | both       |
| BGD    |   2010 |      426490 |       426070 | both       |
| BGD    |   2011 |      426490 |       426070 | both       |
| BGD    |   2012 |      426490 |       426070 | both       |
| BGD    |   2013 |      426490 |       426070 | both       |
| BGD    |   2014 |      426490 |       426070 | both       |
| BGD    |   2015 |      426438 |       426070 | both       |
| BIH    |   2013 |      103400 |        84500 | both       |
| BIH    |   2014 |      100400 |       100365 | both       |
| BRA    |   2022 |        5582 |         4898 | both       |
| BRA    |   2023 |       15602 |        13206 | both       |
| BRA    |   2024 |       19043 |        15541 | both       |
| BRA    |   2025 |       19043 |        15541 | both       |
| CAF    |   2012 |      132000 |        51679 | both       |
| CAF    |   2014 |      438500 |       438538 | both       |
| CIV    |   2010 |      521836 |       514515 | both       |
| CIV    |   2011 |      247000 |       300889 | both       |

## Outbound links that refuse scripts, checked by hand

Thirteen distinct links in this repository and the case-study page refuse automated requests
(unhcr.org, five; data.worldbank.org, one; ReliefWeb, three; UN News, four). All thirteen were
opened by hand on 21 December 2026: each page opens, does not redirect to a home page, and
carries the quoted figures or supports the timeline event's label and date. Two corrections
followed, both in `data/timeline_events.csv`: the UN News story on the 24 January 2022 coup in
Burkina Faso is dated 25 January 2022, so its source line now says so; and the UN News story cited
for the 30 September 2022 coup could not be confirmed, so the event now cites
https://news.un.org/en/story/2022/10/1129117 ("Burkina Faso: UN chief condemns any attempt to
seize power by the force of arms", 1 October 2022) and its text says what that story says. The
other eleven links were confirmed as they stood.