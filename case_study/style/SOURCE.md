# Where these files come from

`jp-viz.css` and `jp-viz.js` are verbatim copies of the shared house style for charts and maps on
jackphilpott.github.io, taken from that site's repository (`styles/viz/`) at its commit `48226ce`
(20 December 2026); both last changed there in commit `10e9319`. `theme.scss` and `theme-dark.scss`
are verbatim copies of the site's Quarto theme (`styles/`) at the same commit. They are copied rather
than linked so that this repo stands on its own; when the site's copy changes, re-copy, never edit.

`viz-modules.css` (the visuals' own styles, scoped to `.jpv`) is this repo's own, adapted from the
same file in south-sudan-food-security-early-warning.

The site switches light and dark with the classes `quarto-light` and `quarto-dark` on `<body>`;
the case-study page lets Quarto set that class from the reader's `prefers-color-scheme`, and a
`?theme=light|dark` query overrides it (used for the screenshots). The fonts (Source Sans 3,
Archivo, IBM Plex Mono, all under the SIL Open Font Licence) load from Google Fonts, as on the site.
