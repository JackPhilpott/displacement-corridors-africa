# Checks against published figures

Written by `scripts/check_totals.py` from the files pinned in `data/manifest.csv`. Both source
websites refuse automated fetches, so each check uses the same figures as published through a
second channel (decision B4 in `decisions.md`). Jack is asked to spot-check a few figures by hand
on the websites.

**Latest UNHCR year with data: 2025.** The project uses 2010 to 2025 (decision D5).

## UNHCR: API extract against the per-country CSVs on HDX

Asylum countries checked: TCD, NER, CMR, MRT, EGY, SSD, BFA, MLI, NGA, SDN, CIV, TGO; years 2010 to 2025.

### UNHCR rows

- Country-years or rows compared: 4,249; matching: 4,249; mismatching: 0 (including rows with a non-zero value on one side only).
- Rows only in the first source: 0; only in the second: 0 (all-zero rows that one product drops are not counted as mismatches).
- The HDX files write the origin codes UKN (unknown) and STA (stateless) where the API writes UNK and XXA; the check maps them before comparing.

### UNHCR asylum-country totals

- Country-years or rows compared: 191; matching: 191; mismatching: 0 (including rows with a non-zero value on one side only).
- Rows only in the first source: 0; only in the second: 0 (all-zero rows that one product drops are not counted as mismatches).

## IDMC: GIDD conflict stock (HDX) against IDMC's figures as republished by UNHCR

### IDMC conflict stock, seven origins

- Country-years or rows compared: 95; matching: 72; mismatching: 28 (including rows with a non-zero value on one side only).
- Rows only in the first source: 5; only in the second: 0 (all-zero rows that one product drops are not counted as mismatches).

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
