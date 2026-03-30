import re
from typing import Tuple

# UK postcode regex pattern
UK_POSTCODE_REGEX = re.compile(
    r'^([A-Z]{1,2}\d[A-Z\d]?\s*\d[A-Z]{2})$',
    re.IGNORECASE
)


def validate_postcode(postcode: str) -> Tuple[bool, str]:
    """
    Validate and format a UK postcode.
    
    Returns:
        Tuple of (is_valid, formatted_postcode)
    """
    # Remove extra whitespace
    cleaned = postcode.strip().upper()
    
    # Check against regex
    match = UK_POSTCODE_REGEX.match(cleaned)
    if not match:
        return False, postcode
    
    # Format with proper spacing (e.g., "SW1A 1AA")
    no_space = cleaned.replace(" ", "")
    if len(no_space) > 3:
        formatted = f"{no_space[:-3]} {no_space[-3:]}"
    else:
        formatted = no_space
    
    return True, formatted


def get_postcode_area(postcode: str) -> str:
    """
    Extract the outward code (area) from a postcode.
    e.g., "SW1A 1AA" -> "SW1A"
    """
    parts = postcode.strip().split()
    if parts:
        return parts[0].upper()
    return postcode.upper()


def get_postcode_district(postcode: str) -> str:
    """
    Extract the district from a postcode.
    e.g., "SW1A 1AA" -> "SW1"
    """
    area = get_postcode_area(postcode)
    # Remove trailing letters to get district
    for i, char in enumerate(area):
        if char.isalpha() and i > 0 and area[i-1].isdigit():
            return area[:i]
    return area


# Common UK regions based on postcode prefix
POSTCODE_REGIONS = {
    "AB": "Aberdeen",
    "AL": "St Albans",
    "B": "Birmingham",
    "BA": "Bath",
    "BB": "Blackburn",
    "BD": "Bradford",
    "BH": "Bournemouth",
    "BL": "Bolton",
    "BN": "Brighton",
    "BR": "Bromley",
    "BS": "Bristol",
    "BT": "Belfast",
    "CA": "Carlisle",
    "CB": "Cambridge",
    "CF": "Cardiff",
    "CH": "Chester",
    "CM": "Chelmsford",
    "CO": "Colchester",
    "CR": "Croydon",
    "CT": "Canterbury",
    "CV": "Coventry",
    "CW": "Crewe",
    "DA": "Dartford",
    "DD": "Dundee",
    "DE": "Derby",
    "DG": "Dumfries",
    "DH": "Durham",
    "DL": "Darlington",
    "DN": "Doncaster",
    "DT": "Dorchester",
    "DY": "Dudley",
    "E": "East London",
    "EC": "East Central London",
    "EH": "Edinburgh",
    "EN": "Enfield",
    "EX": "Exeter",
    "FK": "Falkirk",
    "FY": "Blackpool",
    "G": "Glasgow",
    "GL": "Gloucester",
    "GU": "Guildford",
    "HA": "Harrow",
    "HD": "Huddersfield",
    "HG": "Harrogate",
    "HP": "Hemel Hempstead",
    "HR": "Hereford",
    "HS": "Outer Hebrides",
    "HU": "Hull",
    "HX": "Halifax",
    "IG": "Ilford",
    "IP": "Ipswich",
    "IV": "Inverness",
    "KA": "Kilmarnock",
    "KT": "Kingston upon Thames",
    "KW": "Kirkwall",
    "KY": "Kirkcaldy",
    "L": "Liverpool",
    "LA": "Lancaster",
    "LD": "Llandrindod Wells",
    "LE": "Leicester",
    "LL": "Llandudno",
    "LN": "Lincoln",
    "LS": "Leeds",
    "LU": "Luton",
    "M": "Manchester",
    "ME": "Medway",
    "MK": "Milton Keynes",
    "ML": "Motherwell",
    "N": "North London",
    "NE": "Newcastle upon Tyne",
    "NG": "Nottingham",
    "NN": "Northampton",
    "NP": "Newport",
    "NR": "Norwich",
    "NW": "North West London",
    "OL": "Oldham",
    "OX": "Oxford",
    "PA": "Paisley",
    "PE": "Peterborough",
    "PH": "Perth",
    "PL": "Plymouth",
    "PO": "Portsmouth",
    "PR": "Preston",
    "RG": "Reading",
    "RH": "Redhill",
    "RM": "Romford",
    "S": "Sheffield",
    "SA": "Swansea",
    "SE": "South East London",
    "SG": "Stevenage",
    "SK": "Stockport",
    "SL": "Slough",
    "SM": "Sutton",
    "SN": "Swindon",
    "SO": "Southampton",
    "SP": "Salisbury",
    "SR": "Sunderland",
    "SS": "Southend-on-Sea",
    "ST": "Stoke-on-Trent",
    "SW": "South West London",
    "SY": "Shrewsbury",
    "TA": "Taunton",
    "TD": "Galashiels",
    "TF": "Telford",
    "TN": "Tonbridge",
    "TQ": "Torquay",
    "TR": "Truro",
    "TS": "Cleveland",
    "TW": "Twickenham",
    "UB": "Southall",
    "W": "West London",
    "WA": "Warrington",
    "WC": "West Central London",
    "WD": "Watford",
    "WF": "Wakefield",
    "WN": "Wigan",
    "WR": "Worcester",
    "WS": "Walsall",
    "WV": "Wolverhampton",
    "YO": "York",
    "ZE": "Lerwick",
}


def get_region_from_postcode(postcode: str) -> str:
    """Get the region name from a postcode"""
    area = get_postcode_area(postcode)
    
    # Try full area first, then prefix
    if area in POSTCODE_REGIONS:
        return POSTCODE_REGIONS[area]
    
    # Try first two letters
    prefix2 = area[:2] if len(area) >= 2 else area
    if prefix2 in POSTCODE_REGIONS:
        return POSTCODE_REGIONS[prefix2]
    
    # Try first letter
    prefix1 = area[0] if area else ""
    if prefix1 in POSTCODE_REGIONS:
        return POSTCODE_REGIONS[prefix1]
    
    return "United Kingdom"
