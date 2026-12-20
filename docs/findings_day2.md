# Day 2 findings: what the data says

From `notebooks/day2_hypotheses.ipynb`, run on 20 December 2026 on the files pinned in
`data/manifest.csv`. Every number here is from that run. "Abroad" means UNHCR's year-end stock of refugees
and asylum-seekers from the origin country living in any other country (decision B2). IDMC figures are
licensed CC BY-NC-SA 3.0 IGO. Associations are associations; events are context.

**Years:** 2010 to 2025. End-2025 is published (UNHCR Global Trends, mid-2026), so it is used (D5).

## The seven origins in one line

People from the seven origins living abroad rose from 518,724 (end-2010) to 5,577,755 (end-2025). Sudan
alone went from 924,026 (2022) to 3,761,034 (2025): 56% of the whole period's net increase.

| Group | 2010 | 2015 | 2020 | 2022 | 2023 | 2024 | 2025 |
| :- | -: | -: | -: | -: | -: | -: | -: |
| Sahel (Mali, Burkina Faso, Niger) | 6,797 | 171,060 | 219,481 | 328,240 | 448,762 | 708,208 | 1,071,646 |
| Lake Chad (Nigeria, Chad, Cameroon) | 100,963 | 255,436 | 544,299 | 663,703 | 691,656 | 767,251 | 745,075 |
| Sudan | 410,964 | 669,989 | 857,872 | 924,026 | 1,750,825 | 2,776,908 | 3,761,034 |

## H1. Spreading: Sahel refugees reach the coastal states. **Partly holds.**

- Share of people from Mali, Burkina Faso and Niger living in Côte d'Ivoire, Ghana, Togo or Benin:
  under 0.2% every year to 2020, then 1.0% (2021), 1.8% (2022), 15.5% (2023), 18.5% (2024), 15.1% (2025).
- It is one origin: people from Burkina Faso make up 154,000 of the 161,677 in the coastal states in 2025.
  For Burkina Faso alone the coastal share was 47% in 2023, 45% in 2024 and 37% in 2025.
- But the biggest Sahel movements of 2024 and 2025 went sideways, not south: Malians in Mauritania
  (114,732 in 2023 to 304,238 in 2025) and Burkinabè in Mali (29,146 to 200,776). That is why the coastal
  share fell in 2025 even as the coastal count rose.
- *Verdict:* the creep south is real, late (2023 onwards) and almost entirely Burkinabè. The spreading
  story is better told as "from one host in 2012 (Mauritania, Niger, Burkina Faso) to ten hosts of more
  than 10,000 each in 2025", with the coastal states as the newest ring.
- *Caveat:* the 2025 jumps in Mauritania and Mali may include registration and verification exercises;
  they are changes in stock, not counted arrivals.

## H2. Stalling: Nigerians abroad rise fast in 2013-15, then plateau. **Partly holds.**

People from Nigeria living in each Lake Chad neighbour, with the average yearly change:

| Host | 2013 | 2016 | 2020 | 2025 | change/year 2013-16 | change/year 2016-25 |
| :- | -: | -: | -: | -: | -: | -: |
| Niger | 8,393 | 105,501 | 171,028 | 258,402 | +32,369 | +16,989 |
| Cameroon | 7,468 | 88,711 | 117,463 | 127,858 | +27,081 | +4,350 |
| Chad | 553 | 8,596 | 16,458 | 22,811 | +2,681 | +1,579 |

- Cameroon and Chad stalled: Cameroon's stock in 2025 is below 2024's. Niger did not: it kept rising, with
  jumps in 2019 (+36,000) and 2024 (+45,000).
- *Verdict:* "stalling" holds for two of the three hosts. The visual should show the fork: Cameroon flat,
  Niger still climbing.

## H3. Exploding: the 2023 Sudan war is the largest single change in the period. **Holds.**

- Sudan → Chad in 2023 (+519,417, from 405,896 to 925,313) is the largest one-year change of any
  origin-host pair among the seven origins, 2011-2025. The next seven largest are all Sudanese too:
  Egypt 2024 (+394,869), Libya 2025 (+383,518), Egypt 2025 (+231,499), Libya 2024 (+224,545), Chad 2025
  (+222,134), Chad 2024 (+187,148), Egypt 2023 (+149,596). The largest non-Sudanese change is Mali →
  Mauritania 2025 (+145,745).
- Sudan → Chad went from 405,896 (2022) to 1,334,595 (2025): +928,699 in three years.
- Worldwide, Sudan → Chad 2023 ranks 10th of 121,800 pair-years with a known origin country (2011-2025),
  behind Afghanistan → Iran 2022, four Ukraine pairs of 2022, Syria → Türkiye and Lebanon (2013-17) and
  Myanmar → Bangladesh 2017.
- Every direction counts: Sudanese were living in 31 countries with at least 1,000 people in 2025. Chad is
  the featured corridor, not the only one.
- *Returns (table, never arcs):* UNHCR records 405,666 Sudanese returned from Egypt and 208,735 from South
  Sudan during 2025, plus 33,436 from Chad. The year-end stocks in Egypt and Chad still rose, so the net
  changes understate the movement in both directions.
- *Caveat:* Libya's Sudanese stock went 31,103 (2023), 255,648 (2024), 639,166 (2025); a jump like that
  reads as registration catching up as much as arrivals. Label it as a change in registered stock.

## H4. What the arcs hide: far more people are displaced inside than abroad. **Holds, with one exception.**

Conflict IDPs (IDMC year-end stock) per person abroad (UNHCR), median over the years with both figures,
and the 2025 value:

| Country | Median | Range | 2025 |
| :- | -: | -: | -: |
| Burkina Faso | 10.8 | 0.1 to 61.3 | 4.9 |
| Niger | 10.1 | 3.7 to 71.3 | 3.7 |
| Chad | 7.2 | 1.4 to 20.6 | 18.3 |
| Cameroon | 6.6 | 2.5 to 11.0 | 5.3 |
| Nigeria | 6.6 | 5.1 to 62.9 | 6.5 |
| Sudan | 4.0 | 2.4 to 11.7 | 2.4 |
| Mali | 1.1 | 0.2 to 1.9 | 0.8 |

- Six of seven countries have several internally displaced people for every one abroad. Mali is the
  exception: since 2012 roughly as many Malians have been abroad as displaced inside, and in 2025 more
  (543,367 abroad against 408,646 IDPs).
- Sudan 2025: 9,116,896 IDPs against 3,761,034 abroad, 2.4 to one. The ratio fell from 3.8 (2022) because
  the stock abroad grew faster than the IDP stock, which peaked in 2024 (11,559,970).
- *Data quirks to show, not hide:* Burkina Faso's IDMC stock is 2,062,534 in 2023, 2024 and 2025 (the
  government's last count, March 2023, carried forward), so its falling ratio is an artefact. Nigeria 2013
  (3,300,000 IDPs, ratio 62.9) is far above the 1,033,000 in UNHCR's copy of IDMC's figures; treat it as a
  revision between releases. Both are logged in `docs/checks.md`.

## H6. Conflict versus disaster: disasters move people within their country; conflict pushes across
borders. **Holds as a description.**

- The 2024 floods: new disaster displacements of 1,172,018 in Niger, 1,325,070 in Chad and 1,244,676 in
  Nigeria (3,741,764 across the three, all floods). The same year's change in the stock abroad: Niger
  +14,583, Chad −8,090, Nigeria +75,734 (Nigeria also had 447,339 new conflict displacements).
- Across 105 country-years (seven countries, 2011-2025), the rank correlation between the year's new
  conflict displacements and the year's change in the stock abroad is 0.61 (0.68 after removing each
  country's mean); for new disaster displacements it is 0.02 (−0.11 within country). Country by country,
  conflict is positive everywhere (0.16 to 0.68) and disaster is near zero or negative everywhere except
  Cameroon (0.21).
- *Verdict:* in these data, years with more conflict displacement are years with more growth abroad;
  years with more disaster displacement are not. Descriptive only: IDMC's disaster figure counts
  movements, many short, while the stock abroad is a year-end count, so the two measures differ in kind as
  well as in cause.

## Hosting load: refugees per 1,000 residents. **Chad, Libya, Mauritania and South Sudan carry the most.**

All origins, 2025 (World Bank population, same year):

| Host | Hosted (all origins) | From the seven origins | Per 1,000 residents (all) | Per 1,000 (seven origins) |
| :- | -: | -: | -: | -: |
| Lebanon | 542,785 | 3,421 | 92.8 | 0.6 |
| Libya | 658,477 | 639,171 | 88.3 | 85.7 |
| Chad | 1,511,634 | 1,366,097 | 72.0 | 65.0 |
| Mauritania | 308,868 | 305,210 | 58.1 | 57.4 |
| South Sudan | 605,064 | 571,125 | 49.6 | 46.9 |
| Uganda | 1,971,968 | 92,933 | 38.4 | 1.8 |

- Chad, Libya, Mauritania and South Sudan are four of the seven heaviest hosting loads in the world in
  2025, and in each the load is almost entirely from the seven origins. Chad's load from the seven origins
  has been high since 2010 (22.6 per 1,000, Darfur's refugees of the 2000s) and tripled after 2022
  (22.3 in 2020, 50.4 in 2023, 65.0 in 2025).
- Niger (15.6) and Cameroon (4.8) carry the Lake Chad load; the coastal states are at 2.4 (Côte d'Ivoire)
  and 5.7 (Togo).
- *Caveat:* Libya's rate rests on the registration jump noted under H3 and a World Bank population of
  7.46 million.

## Context: conflict deaths

UCDP best-estimate deaths in the origin country and the same year's change in its stock abroad: rank
correlation 0.65 across country-years (0.66 within country). Sudan's deaths: 1,407 (2022), 14,770 (2023),
7,103 (2024), 75,174 (2025). Context, never cause.

## The strongest visuals

1. **Sudan in every direction, 2022 to 2025** (H3 and the hosting load): arcs from Sudan to 31 hosts,
   with Chad featured, and a circle per host sized by refugees per 1,000 residents. Chad's and Libya's
   circles grow while Egypt's and South Sudan's show the 2025 returns in the table.
2. **What the arcs hide, 2024** (H4 and H6): the floods. 3.7 million flood displacements in Niger, Chad and
   Nigeria beside a stock abroad that barely moved, against Sudan's conflict displacement that moved both.
   A toggle from arcs to "inside the country" bars.
3. **Burkina Faso turns south, 2021 to 2025** (H1): four small multiples (2012, 2016, 2020, 2025) of the
   Sahel arcs, with the coastal ring lighting up in the last frame, and the honest footnote that the
   larger 2025 moves went to Mauritania and Mali.

## Is a simple statistical layer worth it?

Yes, one, and labelled as association: rank correlations between the year's new internal displacement by
cause (and UCDP deaths) and the year's change in the stock abroad, across the 105 country-years, with a
bootstrap interval, shown as a small dot plot. The signal is clear (0.6 for conflict, about 0 for
disaster) and robust to removing country means. Nothing more: the panel is short (15 years), the series
are autocorrelated, stocks and new displacements differ in kind, and no design here can separate cause
from co-movement.
