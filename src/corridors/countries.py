"""Country scope and labels. ISO 3166-1 alpha-3 codes throughout (the UNHCR API
is called with cf_type=ISO)."""

from __future__ import annotations

# Origins, grouped by crisis. Niger sits in both the Sahel and Lake Chad groups; the plan keeps it in the
# Sahel group for H1 and treats it as a host for H2 (refugees from Nigeria), so no refugee is counted twice.
SAHEL_ORIGINS = ["MLI", "BFA", "NER"]
LAKE_CHAD_ORIGINS = ["NGA"]  # Nigeria as origin; Niger, Chad and Cameroon are its hosts (H2)
SUDAN_ORIGINS = ["SDN"]
ORIGINS = ["MLI", "BFA", "NER", "NGA", "TCD", "CMR", "SDN"]  # every country the brief names as an origin

# Coastal West African states for H1 ("spreading" towards the coast).
COASTAL_HOSTS = ["CIV", "GHA", "TGO", "BEN"]

# Lake Chad hosts of refugees from Nigeria (H2).
LAKE_CHAD_HOSTS = ["NER", "CMR", "TCD"]

CRISIS_OF_ORIGIN = {
    "MLI": "Sahel",
    "BFA": "Sahel",
    "NER": "Sahel",
    "NGA": "Lake Chad",
    "TCD": "Lake Chad",
    "CMR": "Lake Chad",
    "SDN": "Sudan",
}

NAMES = {
    "MLI": "Mali",
    "BFA": "Burkina Faso",
    "NER": "Niger",
    "NGA": "Nigeria",
    "TCD": "Chad",
    "CMR": "Cameroon",
    "SDN": "Sudan",
    "CIV": "Côte d'Ivoire",
    "GHA": "Ghana",
    "TGO": "Togo",
    "BEN": "Benin",
    "MRT": "Mauritania",
    "EGY": "Egypt",
    "SSD": "South Sudan",
    "LBY": "Libya",
    "ETH": "Ethiopia",
    "CAF": "Central African Republic",
    "UGA": "Uganda",
    "DZA": "Algeria",
    "SEN": "Senegal",
    "GIN": "Guinea",
}

# UNHCR's own codes for the countries where they differ from ISO (for reading old files or URLs).
UNHCR_TO_ISO = {"NGR": "NER", "NIG": "NGA", "CHD": "TCD", "BKF": "BFA", "SUD": "SDN", "ARE": "EGY"}


def crisis_of(iso3: str) -> str | None:
    return CRISIS_OF_ORIGIN.get(iso3)


def name_of(iso3: str) -> str:
    return NAMES.get(iso3, iso3)
