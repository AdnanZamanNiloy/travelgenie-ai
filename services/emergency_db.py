"""Country-specific emergency contact database.

Provides accurate emergency numbers for 60+ countries with
city-to-country mapping for common travel destinations.
"""

from typing import Dict, List, Optional, Tuple

# ─── Country flag emoji mapping (ISO 3166-1 alpha-2) ────────────────────────

COUNTRY_FLAGS: Dict[str, str] = {
    "AD": "\U0001f1e6\U0001f1e8",  # Andorra
    "AE": "\U0001f1e6\U0001f1ea",  # UAE
    "AR": "\U0001f1e6\U0001f1f7",  # Argentina
    "AT": "\U0001f1e6\U0001f1f9",  # Austria
    "AU": "\U0001f1e6\U0001f1fa",  # Australia
    "BD": "\U0001f1e7\U0001f1e9",  # Bangladesh
    "BE": "\U0001f1e7\U0001f1ea",  # Belgium
    "BR": "\U0001f1e7\U0001f1f7",  # Brazil
    "CA": "\U0001f1e8\U0001f1e6",  # Canada
    "CH": "\U0001f1e8\U0001f1ed",  # Switzerland
    "CL": "\U0001f1e8\U0001f1f1",  # Chile
    "CN": "\U0001f1e8\U0001f1f3",  # China
    "CO": "\U0001f1e8\U0001f1f4",  # Colombia
    "CR": "\U0001f1e8\U0001f1f7",  # Costa Rica
    "CU": "\U0001f1e8\U0001f1fa",  # Cuba
    "CZ": "\U0001f1e8\U0001f1ff",  # Czech Republic
    "DE": "\U0001f1e9\U0001f1ea",  # Germany
    "DK": "\U0001f1e9\U0001f1f0",  # Denmark
    "EC": "\U0001f1ea\U0001f1e8",  # Ecuador
    "EG": "\U0001f1ea\U0001f1ec",  # Egypt
    "ES": "\U0001f1ea\U0001f1f8",  # Spain
    "ET": "\U0001f1ea\U0001f1f9",  # Ethiopia
    "FI": "\U0001f1eb\U0001f1ee",  # Finland
    "FR": "\U0001f1eb\U0001f1f7",  # France
    "GB": "\U0001f1ec\U0001f1e7",  # United Kingdom
    "GR": "\U0001f1ec\U0001f1f7",  # Greece
    "GT": "\U0001f1ec\U0001f1f9",  # Guatemala
    "HK": "\U0001f1ed\U0001f1f0",  # Hong Kong
    "HN": "\U0001f1ed\U0001f1f3",  # Honduras
    "HR": "\U0001f1ed\U0001f1f7",  # Croatia
    "HU": "\U0001f1ed\U0001f1fa",  # Hungary
    "ID": "\U0001f1ee\U0001f1e9",  # Indonesia
    "IE": "\U0001f1ee\U0001f1ea",  # Ireland
    "IL": "\U0001f1ee\U0001f1f1",  # Israel
    "IN": "\U0001f1ee\U0001f1f3",  # India
    "IQ": "\U0001f1ee\U0001f1f6",  # Iraq
    "IS": "\U0001f1ee\U0001f1f8",  # Iceland
    "IT": "\U0001f1ee\U0001f1f9",  # Italy
    "JM": "\U0001f1ef\U0001f1f2",  # Jamaica
    "JO": "\U0001f1ef\U0001f1f4",  # Jordan
    "JP": "\U0001f1ef\U0001f1f5",  # Japan
    "KE": "\U0001f1f0\U0001f1ea",  # Kenya
    "KH": "\U0001f1f0\U0001f1ed",  # Cambodia
    "KR": "\U0001f1f0\U0001f1f7",  # South Korea
    "KW": "\U0001f1f0\U0001f1fc",  # Kuwait
    "LA": "\U0001f1f1\U0001f1e6",  # Laos
    "LB": "\U0001f1f1\U0001f1e7",  # Lebanon
    "LK": "\U0001f1f1\U0001f1f0",  # Sri Lanka
    "LT": "\U0001f1f1\U0001f1f9",  # Lithuania
    "LU": "\U0001f1f1\U0001f1fa",  # Luxembourg
    "MA": "\U0001f1f2\U0001f1e6",  # Morocco
    "MC": "\U0001f1f2\U0001f1e8",  # Monaco
    "MG": "\U0001f1f2\U0001f1ec",  # Madagascar
    "MU": "\U0001f1f2\U0001f1fa",  # Mauritius
    "MV": "\U0001f1f2\U0001f1fb",  # Maldives
    "MX": "\U0001f1f2\U0001f1fd",  # Mexico
    "MY": "\U0001f1f2\U0001f1fe",  # Malaysia
    "NG": "\U0001f1f3\U0001f1ec",  # Nigeria
    "NL": "\U0001f1f3\U0001f1f1",  # Netherlands
    "NO": "\U0001f1f3\U0001f1f4",  # Norway
    "NZ": "\U0001f1f3\U0001f1ff",  # New Zealand
    "OM": "\U0001f1f4\U0001f1f2",  # Oman
    "PA": "\U0001f1f5\U0001f1e6",  # Panama
    "PE": "\U0001f1f5\U0001f1ea",  # Peru
    "PH": "\U0001f1f5\U0001f1ed",  # Philippines
    "PK": "\U0001f1f5\U0001f1f0",  # Pakistan
    "PL": "\U0001f1f5\U0001f1f1",  # Poland
    "PT": "\U0001f1f5\U0001f1f9",  # Portugal
    "QA": "\U0001f1f6\U0001f1e6",  # Qatar
    "RO": "\U0001f1f7\U0001f1f4",  # Romania
    "RS": "\U0001f1f7\U0001f1f8",  # Serbia
    "RU": "\U0001f1f7\U0001f1fa",  # Russia
    "SA": "\U0001f1f8\U0001f1e6",  # Saudi Arabia
    "SE": "\U0001f1f8\U0001f1ea",  # Sweden
    "SG": "\U0001f1f8\U0001f1ec",  # Singapore
    "SI": "\U0001f1f8\U0001f1ee",  # Slovenia
    "SK": "\U0001f1f8\U0001f1f0",  # Slovakia
    "TH": "\U0001f1f9\U0001f1ed",  # Thailand
    "TN": "\U0001f1f9\U0001f1f3",  # Tunisia
    "TR": "\U0001f1f9\U0001f1f7",  # Turkey
    "TW": "\U0001f1f9\U0001f1fc",  # Taiwan
    "TZ": "\U0001f1f9\U0001f1ff",  # Tanzania
    "UA": "\U0001f1fa\U0001f1e6",  # Ukraine
    "US": "\U0001f1fa\U0001f1f8",  # United States
    "UY": "\U0001f1fa\U0001f1fe",  # Uruguay
    "VE": "\U0001f1fb\U0001f1ea",  # Venezuela
    "VN": "\U0001f1fb\U0001f1f3",  # Vietnam
    "ZA": "\U0001f1ff\U0001f1e6",  # South Africa
    "ZW": "\U0001f1ff\U0001f1fc",  # Zimbabwe
}

# ─── Emergency numbers database ──────────────────────────────────────────────
# Each entry: { "country_code": str, "country_name": str, "services": list }
# Services: [{ "service": str, "number": str, "description": str }]

EMERGENCY_DB: Dict[str, Dict] = {
    "bangladesh": {
        "country_code": "BD",
        "country_name": "Bangladesh",
        "services": [
            {"service": "National Emergency", "number": "999", "description": "All emergencies (Police, Fire, Ambulance)"},
            {"service": "Police", "number": "999", "description": "Bangladesh Police"},
            {"service": "Fire Service", "number": "999", "description": "Fire and rescue services"},
            {"service": "Ambulance", "number": "999", "description": "Medical emergency"},
            {"service": "Tourist Police", "number": "+880-2-8713-1001", "description": "Tourist assistance and safety"},
            {"service": "Medical", "number": "333", "description": "Ambulance / Medical emergency"},
            {"service": "Railway Emergency", "number": "999", "description": "Railway helpline"},
        ],
    },
    "united states": {
        "country_code": "US",
        "country_name": "United States",
        "services": [
            {"service": "Emergency (Police/Fire/Ambulance)", "number": "911", "description": "All emergencies"},
            {"service": "Non-Emergency Police", "number": "311", "description": "Non-urgent police matters"},
            {"service": "Poison Control", "number": "1-800-222-1222", "description": "Poison emergency hotline"},
            {"service": "FBI Tip Line", "number": "1-800-CALL-FBI", "description": "Report federal crimes"},
            {"service": "Coast Guard", "number": "1-800-424-8802", "description": "Maritime emergencies"},
        ],
    },
    "united kingdom": {
        "country_code": "GB",
        "country_name": "United Kingdom",
        "services": [
            {"service": "Emergency (Police/Fire/Ambulance)", "number": "999", "description": "All emergencies"},
            {"service": "Non-Emergency Police", "number": "101", "description": "Non-urgent police matters"},
            {"service": "NHS Helpline", "number": "111", "description": "Medical advice and info"},
            {"service": "Anti-Terrorist Hotline", "number": "0800 789 321", "description": "Report suspicious activity"},
            {"service": "Coastguard", "number": "999", "description": "Maritime emergencies"},
        ],
    },
    "japan": {
        "country_code": "JP",
        "country_name": "Japan",
        "services": [
            {"service": "Police", "number": "110", "description": "Police emergencies"},
            {"service": "Fire / Ambulance", "number": "119", "description": "Fire and medical emergencies"},
            {"service": "Tourist Helpline", "number": "050-3816-2787", "description": "Multilingual tourist assistance"},
            {"service": "Coast Guard", "number": "118", "description": "Maritime emergencies"},
            {"service": "Japan Helpline", "number": "0570-064-004", "description": "24/7 multilingual support"},
        ],
    },
    "france": {
        "country_code": "FR",
        "country_name": "France",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "17", "description": "Police emergencies"},
            {"service": "Fire / Medical", "number": "18", "description": "Fire brigade and medical"},
            {"service": "SAMU (Medical)", "number": "15", "description": "Medical emergency service"},
            {"service": "Anti-Poison Center", "number": "01 45 42 59 59", "description": "Poison control"},
        ],
    },
    "germany": {
        "country_code": "DE",
        "country_name": "Germany",
        "services": [
            {"service": "Police", "number": "110", "description": "Police emergencies"},
            {"service": "Fire / Ambulance", "number": "112", "description": "Fire and medical emergencies"},
            {"service": "Medical Emergency", "number": "112", "description": "Ambulance dispatch"},
            {"service": "Non-Emergency Police", "number": "116 117", "description": "Non-urgent police matters"},
            {"service": "Tourist Helpline", "number": "+49-30-25906-13", "description": "Berlin tourist assistance"},
        ],
    },
    "italy": {
        "country_code": "IT",
        "country_name": "Italy",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police (State)", "number": "113", "description": "State police emergencies"},
            {"service": "Carabinieri", "number": "112", "description": "Military police"},
            {"service": "Fire Department", "number": "115", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "118", "description": "Medical emergencies"},
            {"service": "Coast Guard", "number": "1530", "description": "Maritime emergencies"},
        ],
    },
    "spain": {
        "country_code": "ES",
        "country_name": "Spain",
        "services": [
            {"service": "Emergency (All)", "number": "112", "description": "All emergencies"},
            {"service": "Police (National)", "number": "091", "description": "National police"},
            {"service": "Police (Local)", "number": "092", "description": "Local police"},
            {"service": "Fire Department", "number": "080", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "061", "description": "Medical emergencies"},
            {"service": "Guardia Civil", "number": "062", "description": "Civil guard / highway patrol"},
        ],
    },
    "australia": {
        "country_code": "AU",
        "country_name": "Australia",
        "services": [
            {"service": "Emergency (All)", "number": "000", "description": "Police, Fire, Ambulance"},
            {"service": "Non-Emergency Police", "number": "131 444", "description": "Non-urgent police matters"},
            {"service": "Medical Advice", "number": "1800 022 222", "description": "Health advice hotline"},
            {"service": "SES (Disasters)", "number": "132 500", "description": "Storm and flood emergencies"},
            {"service": "Coast Guard", "number": "1800 815 257", "description": "Maritime emergencies"},
        ],
    },
    "india": {
        "country_code": "IN",
        "country_name": "India",
        "services": [
            {"service": "Police", "number": "100", "description": "Police emergencies"},
            {"service": "Fire", "number": "101", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "108", "description": "Medical emergencies"},
            {"service": "Tourist Helpline", "number": "1363", "description": "Tourist assistance"},
            {"service": "Women Helpline", "number": "1091", "description": "Women in distress"},
            {"service": "Disaster Management", "number": "108", "description": "Natural disasters"},
        ],
    },
    "thailand": {
        "country_code": "TH",
        "country_name": "Thailand",
        "services": [
            {"service": "Police", "number": "191", "description": "Police emergencies"},
            {"service": "Fire", "number": "199", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "1669", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "1155", "description": "Tourist assistance and safety"},
            {"service": "Highway Police", "number": "1193", "description": "Road emergencies"},
            {"service": "Immigration", "number": "1178", "description": "Immigration inquiries"},
        ],
    },
    "canada": {
        "country_code": "CA",
        "country_name": "Canada",
        "services": [
            {"service": "Emergency (All)", "number": "911", "description": "Police, Fire, Ambulance"},
            {"service": "Non-Emergency Police", "number": "311", "description": "Non-urgent police matters"},
            {"service": "Poison Control", "number": "1-844-764-7669", "description": "Poison emergency hotline"},
            {"service": "Coast Guard", "number": "1-800-267-6687", "description": "Maritime emergencies"},
        ],
    },
    "brazil": {
        "country_code": "BR",
        "country_name": "Brazil",
        "services": [
            {"service": "Police (Military)", "number": "190", "description": "Police emergencies"},
            {"service": "Fire Department", "number": "193", "description": "Fire and rescue"},
            {"service": "Ambulance (SAMU)", "number": "192", "description": "Medical emergencies"},
            {"service": "Civil Police", "number": "197", "description": "Criminal investigations"},
            {"service": "Tourist Police", "number": "190", "description": "Tourist assistance"},
        ],
    },
    "mexico": {
        "country_code": "MX",
        "country_name": "Mexico",
        "services": [
            {"service": "Emergency (All)", "number": "911", "description": "All emergencies"},
            {"service": "Tourist Police (SECTUR)", "number": "078", "description": "Tourist assistance"},
            {"service": "Red Cross", "number": "065", "description": "Medical emergencies"},
            {"service": "Fire Department", "number": "068", "description": "Fire emergencies"},
            {"service": "Federal Police", "number": "078", "description": "Federal crimes"},
        ],
    },
    "china": {
        "country_code": "CN",
        "country_name": "China",
        "services": [
            {"service": "Police", "number": "110", "description": "Police emergencies"},
            {"service": "Fire", "number": "119", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "120", "description": "Medical emergencies"},
            {"service": "Traffic Accidents", "number": "122", "description": "Road accidents"},
            {"service": "Tourist Complaints", "number": "12345", "description": "Tourist service hotline"},
            {"service": "Weather", "number": "12121", "description": "Weather forecast"},
        ],
    },
    "south korea": {
        "country_code": "KR",
        "country_name": "South Korea",
        "services": [
            {"service": "Police", "number": "112", "description": "Police emergencies"},
            {"service": "Fire / Ambulance", "number": "119", "description": "Fire and medical emergencies"},
            {"service": "Tourist Helpline", "number": "1330", "description": "Multilingual tourist assistance"},
            {"service": "Coast Guard", "number": "119", "description": "Maritime emergencies"},
            {"service": "Immigration", "number": "1345", "description": "Immigration inquiries"},
        ],
    },
    "singapore": {
        "country_code": "SG",
        "country_name": "Singapore",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire / Ambulance", "number": "995", "description": "Fire and medical emergencies"},
            {"service": "Non-Emergency Police", "number": "1800-255-0000", "description": "Non-urgent police matters"},
            {"service": "Tourist Helpline", "number": "1800-736-2000", "description": "Tourist assistance"},
            {"service": "SCDF (Rescue)", "number": "995", "description": "Singapore Civil Defence Force"},
        ],
    },
    "uae": {
        "country_code": "AE",
        "country_name": "United Arab Emirates",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "997", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "998", "description": "Medical emergencies"},
            {"service": "Coast Guard", "number": "996", "description": "Maritime emergencies"},
            {"service": "Tourist Security", "number": "901", "description": "Tourist assistance"},
        ],
    },
    "turkey": {
        "country_code": "TR",
        "country_name": "Turkey",
        "services": [
            {"service": "Police", "number": "155", "description": "Police emergencies"},
            {"service": "Fire", "number": "110", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "112", "description": "Medical emergencies"},
            {"service": "Gendarmerie", "number": "156", "description": "Rural police / highway patrol"},
            {"service": "Tourist Police", "number": "153", "description": "Tourist assistance"},
            {"service": "Coast Guard", "number": "158", "description": "Maritime emergencies"},
        ],
    },
    "egypt": {
        "country_code": "EG",
        "country_name": "Egypt",
        "services": [
            {"service": "Police", "number": "122", "description": "Police emergencies"},
            {"service": "Fire", "number": "180", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "123", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "126", "description": "Tourist assistance"},
            {"service": "Tourism Complaints", "number": "19654", "description": "Tourism complaints hotline"},
        ],
    },
    "morocco": {
        "country_code": "MA",
        "country_name": "Morocco",
        "services": [
            {"service": "Police", "number": "19", "description": "Police emergencies"},
            {"service": "Fire", "number": "15", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "15", "description": "Medical emergencies"},
            {"service": "Gendarmerie", "number": "177", "description": "Rural / highway police"},
            {"service": "Tourist Police", "number": "0524-384-601", "description": "Tourist assistance (Marrakech)"},
        ],
    },
    "greece": {
        "country_code": "GR",
        "country_name": "Greece",
        "services": [
            {"service": "Police", "number": "100", "description": "Police emergencies"},
            {"service": "Fire", "number": "199", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "166", "description": "Medical emergencies"},
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Tourist Police", "number": "171", "description": "Tourist assistance"},
            {"service": "Coast Guard", "number": "108", "description": "Maritime emergencies"},
        ],
    },
    "portugal": {
        "country_code": "PT",
        "country_name": "Portugal",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police (PSP)", "number": "112", "description": "Public safety police"},
            {"service": "GNR (Gendarmerie)", "number": "112", "description": "National guard"},
            {"service": "Fire", "number": "112", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "112", "description": "Medical emergencies"},
        ],
    },
    "netherlands": {
        "country_code": "NL",
        "country_name": "Netherlands",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "112", "description": "Police emergencies"},
            {"service": "Fire", "number": "112", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "112", "description": "Medical emergencies"},
            {"service": "Animal Emergency", "number": "144", "description": "Animal rescue"},
        ],
    },
    "switzerland": {
        "country_code": "CH",
        "country_name": "Switzerland",
        "services": [
            {"service": "Police", "number": "117", "description": "Police emergencies"},
            {"service": "Fire", "number": "118", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "144", "description": "Medical emergencies"},
            {"service": "REGA (Air Rescue)", "number": "1414", "description": "Helicopter air rescue"},
            {"service": "Poison Control", "number": "145", "description": "Poison emergencies"},
            {"service": "Child Emergency", "number": "147", "description": "Child and youth help"},
        ],
    },
    "argentina": {
        "country_code": "AR",
        "country_name": "Argentina",
        "services": [
            {"service": "Police (Federal)", "number": "101", "description": "Federal police emergencies"},
            {"service": "Fire", "number": "100", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "107", "description": "Medical emergencies"},
            {"service": "Gendarmerie", "number": "101", "description": "Border / highway police"},
            {"service": "Tourist Police", "number": "0800-999-5000", "description": "Tourist assistance"},
        ],
    },
    "south africa": {
        "country_code": "ZA",
        "country_name": "South Africa",
        "services": [
            {"service": "Police", "number": "10111", "description": "Police emergencies"},
            {"service": "Fire / Ambulance", "number": "10177", "description": "Fire and medical emergencies"},
            {"service": "Ambulance", "number": "10177", "description": "Medical emergencies"},
            {"service": "Tourist Emergency", "number": "0860 111 007", "description": "Tourist assistance"},
            {"service": "Private Ambulance", "number": "082 911", "description": "Private medical response"},
        ],
    },
    "indonesia": {
        "country_code": "ID",
        "country_name": "Indonesia",
        "services": [
            {"service": "Police", "number": "110", "description": "Police emergencies"},
            {"service": "Fire", "number": "113", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "118", "description": "Medical emergencies"},
            {"service": "Search and Rescue", "number": "115", "description": "SAR operations"},
            {"service": "Tourist Police", "number": "021-5765757", "description": "Tourist assistance (Jakarta)"},
            {"service": "Natural Disasters", "number": "129", "description": "Disaster management"},
        ],
    },
    "vietnam": {
        "country_code": "VN",
        "country_name": "Vietnam",
        "services": [
            {"service": "Police", "number": "113", "description": "Police emergencies"},
            {"service": "Fire", "number": "114", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "115", "description": "Medical emergencies"},
            {"service": "Tourist Helpline", "number": "1900 6045", "description": "Tourist assistance"},
            {"service": "Traffic Police", "number": "113", "description": "Road emergencies"},
        ],
    },
    "malaysia": {
        "country_code": "MY",
        "country_name": "Malaysia",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "994", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "999", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "03-2149 6590", "description": "Tourist assistance (KL)"},
            {"service": "MERS 999", "number": "999", "description": "Multi Emergency Response"},
        ],
    },
    "philippines": {
        "country_code": "PH",
        "country_name": "Philippines",
        "services": [
            {"service": "Police", "number": "117", "description": "Police emergencies"},
            {"service": "Fire", "number": "117", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "117", "description": "Medical emergencies"},
            {"service": "NBI (Criminal)", "number": "(02) 8523-8231", "description": "National Bureau of Investigation"},
            {"service": "Tourist Assistance", "number": "(02) 8524-1660", "description": "DOT tourist hotline"},
        ],
    },
    "ireland": {
        "country_code": "IE",
        "country_name": "Ireland",
        "services": [
            {"service": "Emergency (All)", "number": "999", "description": "Police, Fire, Ambulance"},
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Non-Emergency Police", "number": "1890 250 250", "description": "Non-urgent police matters"},
            {"service": "Coast Guard", "number": "1890 555 815", "description": "Maritime emergencies"},
        ],
    },
    "new zealand": {
        "country_code": "NZ",
        "country_name": "New Zealand",
        "services": [
            {"service": "Emergency (All)", "number": "111", "description": "Police, Fire, Ambulance"},
            {"service": "Non-Emergency Police", "number": "105", "description": "Non-urgent police matters"},
            {"service": "Health Advice", "number": "0800 611 116", "description": "Healthline advice"},
            {"service": "Search and Rescue", "number": "111", "description": "SAR coordination"},
        ],
    },
    "russia": {
        "country_code": "RU",
        "country_name": "Russia",
        "services": [
            {"service": "Police", "number": "102", "description": "Police emergencies"},
            {"service": "Fire", "number": "101", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "103", "description": "Medical emergencies"},
            {"service": "Universal Emergency", "number": "112", "description": "All emergencies"},
            {"service": "Tourist Police", "number": "+7-495-620-4848", "description": "Tourist assistance (Moscow)"},
        ],
    },
    "saudi arabia": {
        "country_code": "SA",
        "country_name": "Saudi Arabia",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "998", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "997", "description": "Medical emergencies"},
            {"service": "Traffic Police", "number": "993", "description": "Road emergencies"},
            {"service": "Civil Defense", "number": "998", "description": "Disaster management"},
        ],
    },
    "qatar": {
        "country_code": "QA",
        "country_name": "Qatar",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "999", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "999", "description": "Medical emergencies"},
            {"service": "Coast Guard", "number": "999", "description": "Maritime emergencies"},
        ],
    },
    "kuwait": {
        "country_code": "KW",
        "country_name": "Kuwait",
        "services": [
            {"service": "Police", "number": "112", "description": "Police emergencies"},
            {"service": "Fire", "number": "112", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "112", "description": "Medical emergencies"},
            {"service": "Fire (Direct)", "number": "992", "description": "Fire department direct"},
            {"service": "Ambulance (Direct)", "number": "991", "description": "Ambulance direct"},
        ],
    },
    "oman": {
        "country_code": "OM",
        "country_name": "Oman",
        "services": [
            {"service": "Police", "number": "9999", "description": "Police emergencies"},
            {"service": "Fire", "number": "9999", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "9999", "description": "Medical emergencies"},
            {"service": "Civil Defense", "number": "9999", "description": "All emergencies"},
        ],
    },
    "cambodia": {
        "country_code": "KH",
        "country_name": "Cambodia",
        "services": [
            {"service": "Police", "number": "117", "description": "Police emergencies"},
            {"service": "Fire", "number": "118", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "119", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "012-969-991", "description": "Tourist assistance"},
            {"service": "Anti-Tourism Crime", "number": "012-969-991", "description": "Tourism crime unit"},
        ],
    },
    "sri lanka": {
        "country_code": "LK",
        "country_name": "Sri Lanka",
        "services": [
            {"service": "Police", "number": "119", "description": "Police emergencies"},
            {"service": "Fire", "number": "111", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "110", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "1912", "description": "Tourist assistance"},
            {"service": "General Emergency", "number": "112", "description": "All emergencies"},
        ],
    },
    "nepal": {
        "country_code": "NP",
        "country_name": "Nepal",
        "services": [
            {"service": "Police", "number": "100", "description": "Police emergencies"},
            {"service": "Fire", "number": "101", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "102", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "1144", "description": "Tourist assistance"},
            {"service": "Disaster Management", "number": "1122", "description": "Natural disasters"},
        ],
    },
    "pakistan": {
        "country_code": "PK",
        "country_name": "Pakistan",
        "services": [
            {"service": "Police", "number": "15", "description": "Police emergencies"},
            {"service": "Fire", "number": "16", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "115", "description": "Medical emergencies"},
            {"service": "Edhi Ambulance", "number": "115", "description": "Edhi Foundation ambulance"},
            {"service": "Rescue", "number": "1122", "description": "Rescue and emergency"},
            {"service": "Tourist Helpline", "number": "051-9205827", "description": "Tourist assistance"},
        ],
    },
    "myanmar": {
        "country_code": "MM",
        "country_name": "Myanmar",
        "services": [
            {"service": "Police", "number": "199", "description": "Police emergencies"},
            {"service": "Fire", "number": "191", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "192", "description": "Medical emergencies"},
            {"service": "General Emergency", "number": "199", "description": "All emergencies"},
        ],
    },
    "laos": {
        "country_code": "LA",
        "country_name": "Laos",
        "services": [
            {"service": "Police", "number": "191", "description": "Police emergencies"},
            {"service": "Fire", "number": "190", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "195", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "+856-21-260-644", "description": "Tourist assistance"},
        ],
    },
    "taiwan": {
        "country_code": "TW",
        "country_name": "Taiwan",
        "services": [
            {"service": "Police", "number": "110", "description": "Police emergencies"},
            {"service": "Fire / Ambulance", "number": "119", "description": "Fire and medical emergencies"},
            {"service": "Coast Guard", "number": "118", "description": "Maritime emergencies"},
            {"service": "Tourist Helpline", "number": "0800-011-765", "description": "Multilingual tourist assistance"},
        ],
    },
    "hong kong": {
        "country_code": "HK",
        "country_name": "Hong Kong",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "999", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "999", "description": "Medical emergencies"},
            {"service": "Anti-Corruption", "number": "2526 6366", "description": "ICAC hotline"},
            {"service": "Tourist Assistance", "number": "2508 1234", "description": "HKTB tourist hotline"},
        ],
    },
    "macau": {
        "country_code": "MO",
        "country_name": "Macau",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "999", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "999", "description": "Medical emergencies"},
        ],
    },
    "croatia": {
        "country_code": "HR",
        "country_name": "Croatia",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "192", "description": "Police emergencies"},
            {"service": "Fire", "number": "193", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "194", "description": "Medical emergencies"},
            {"service": "Coast Guard", "number": "195", "description": "Maritime emergencies"},
        ],
    },
    "czech republic": {
        "country_code": "CZ",
        "country_name": "Czech Republic",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "158", "description": "Police emergencies"},
            {"service": "Fire", "number": "150", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "155", "description": "Medical emergencies"},
            {"service": "Municipal Police", "number": "156", "description": "City / municipal matters"},
        ],
    },
    "austria": {
        "country_code": "AT",
        "country_name": "Austria",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "133", "description": "Police emergencies"},
            {"service": "Fire", "number": "122", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "144", "description": "Medical emergencies"},
            {"service": "Mountain Rescue", "number": "140", "description": "Alpine rescue"},
            {"service": "Poison Control", "number": "01-406 43 43", "description": "Poison emergencies"},
        ],
    },
    "belgium": {
        "country_code": "BE",
        "country_name": "Belgium",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "101", "description": "Police emergencies"},
            {"service": "Fire / Ambulance", "number": "112", "description": "Fire and medical emergencies"},
        ],
    },
    "denmark": {
        "country_code": "DK",
        "country_name": "Denmark",
        "services": [
            {"service": "Emergency (All)", "number": "112", "description": "Police, Fire, Ambulance"},
            {"service": "Police", "number": "112", "description": "Police emergencies"},
            {"service": "Non-Emergency Police", "number": "114", "description": "Non-urgent police matters"},
        ],
    },
    "finland": {
        "country_code": "FI",
        "country_name": "Finland",
        "services": [
            {"service": "Emergency (All)", "number": "112", "description": "Police, Fire, Ambulance"},
            {"service": "Non-Emergency Police", "number": "0295 419 800", "description": "Non-urgent police matters"},
        ],
    },
    "norway": {
        "country_code": "NO",
        "country_name": "Norway",
        "services": [
            {"service": "Emergency (All)", "number": "112", "description": "Police, Fire, Ambulance"},
            {"service": "Non-Emergency Police", "number": "02800", "description": "Non-urgent police matters"},
            {"service": "Medical Helpline", "number": "116 117", "description": "Health advice"},
        ],
    },
    "sweden": {
        "country_code": "SE",
        "country_name": "Sweden",
        "services": [
            {"service": "Emergency (All)", "number": "112", "description": "Police, Fire, Ambulance"},
            {"service": "Non-Emergency Police", "number": "114 14", "description": "Non-urgent police matters"},
            {"service": "Medical Helpline", "number": "1177", "description": "Health advice"},
        ],
    },
    "poland": {
        "country_code": "PL",
        "country_name": "Poland",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "997", "description": "Police emergencies"},
            {"service": "Fire", "number": "998", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "999", "description": "Medical emergencies"},
            {"service": "Mountain Rescue", "number": "985", "description": "Mountain rescue"},
            {"service": "Coast Guard", "number": "987", "description": "Maritime emergencies"},
        ],
    },
    "hungary": {
        "country_code": "HU",
        "country_name": "Hungary",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "107", "description": "Police emergencies"},
            {"service": "Fire", "number": "105", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "104", "description": "Medical emergencies"},
        ],
    },
    "romania": {
        "country_code": "RO",
        "country_name": "Romania",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "112", "description": "Police emergencies"},
            {"service": "Fire", "number": "112", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "112", "description": "Medical emergencies"},
            {"service": "Gendarmerie", "number": "112", "description": "Rural police"},
        ],
    },
    "chile": {
        "country_code": "CL",
        "country_name": "Chile",
        "services": [
            {"service": "Police (Carabineros)", "number": "133", "description": "Police emergencies"},
            {"service": "Fire", "number": "132", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "131", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "134", "description": "Tourist assistance"},
        ],
    },
    "colombia": {
        "country_code": "CO",
        "country_name": "Colombia",
        "services": [
            {"service": "Police", "number": "123", "description": "Police emergencies"},
            {"service": "Fire", "number": "119", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "125", "description": "Medical emergencies"},
            {"service": "Civil Defense", "number": "144", "description": "Disaster management"},
            {"service": "Tourist Police", "number": "(1) 337-4413", "description": "Tourist assistance"},
        ],
    },
    "peru": {
        "country_code": "PE",
        "country_name": "Peru",
        "services": [
            {"service": "Police", "number": "105", "description": "Police emergencies"},
            {"service": "Fire", "number": "116", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "116", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "0800-22221", "description": "Tourist assistance"},
        ],
    },
    "ecuador": {
        "country_code": "EC",
        "country_name": "Ecuador",
        "services": [
            {"service": "Police", "number": "101", "description": "Police emergencies"},
            {"service": "Fire", "number": "102", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "131", "description": "Medical emergencies"},
        ],
    },
    "jordan": {
        "country_code": "JO",
        "country_name": "Jordan",
        "services": [
            {"service": "Police", "number": "199", "description": "Police emergencies"},
            {"service": "Fire", "number": "199", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "199", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "191", "description": "Tourist assistance"},
        ],
    },
    "lebanon": {
        "country_code": "LB",
        "country_name": "Lebanon",
        "services": [
            {"service": "Police", "number": "112", "description": "Police emergencies"},
            {"service": "Fire", "number": "175", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "140", "description": "Medical emergencies"},
            {"service": "Red Cross", "number": "140", "description": "Lebanese Red Cross"},
        ],
    },
    "kenya": {
        "country_code": "KE",
        "country_name": "Kenya",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "999", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "999", "description": "Medical emergencies"},
            {"service": "Tourist Helpline", "number": "+254-20-2717566", "description": "Tourist assistance"},
            {"service": "Anti-Poaching", "number": "0800-723-253", "description": "Wildlife crime hotline"},
        ],
    },
    "tanzania": {
        "country_code": "TZ",
        "country_name": "Tanzania",
        "services": [
            {"service": "Police", "number": "112", "description": "Police emergencies"},
            {"service": "Fire", "number": "114", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "114", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "+255-22-211-7500", "description": "Tourist assistance"},
        ],
    },
    "ethiopia": {
        "country_code": "ET",
        "country_name": "Ethiopia",
        "services": [
            {"service": "Police", "number": "991", "description": "Police emergencies"},
            {"service": "Fire", "number": "993", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "992", "description": "Medical emergencies"},
        ],
    },
    "madagascar": {
        "country_code": "MG",
        "country_name": "Madagascar",
        "services": [
            {"service": "Police", "number": "117", "description": "Police emergencies"},
            {"service": "Fire", "number": "118", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "118", "description": "Medical emergencies"},
        ],
    },
    "mauritius": {
        "country_code": "MU",
        "country_name": "Mauritius",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "995", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "999", "description": "Medical emergencies"},
            {"service": "Coast Guard", "number": "217-5353", "description": "Maritime emergencies"},
        ],
    },
    "maldives": {
        "country_code": "MV",
        "country_name": "Maldives",
        "services": [
            {"service": "Police", "number": "119", "description": "Police emergencies"},
            {"service": "Fire", "number": "118", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "102", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "+960-332-2111", "description": "Tourist assistance"},
        ],
    },
    "tunisia": {
        "country_code": "TN",
        "country_name": "Tunisia",
        "services": [
            {"service": "Police", "number": "197", "description": "Police emergencies"},
            {"service": "Fire", "number": "198", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "190", "description": "Medical emergencies"},
            {"service": "National Guard", "number": "193", "description": "National guard"},
        ],
    },
    "iceland": {
        "country_code": "IS",
        "country_name": "Iceland",
        "services": [
            {"service": "Emergency (All)", "number": "112", "description": "Police, Fire, Ambulance"},
            {"service": "Search and Rescue", "number": "112", "description": "ICE-SAR volunteers"},
            {"service": "Medical Helpline", "number": "1770", "description": "Health advice"},
        ],
    },
    "luxembourg": {
        "country_code": "LU",
        "country_name": "Luxembourg",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "113", "description": "Police emergencies"},
        ],
    },
    "lithuania": {
        "country_code": "LT",
        "country_name": "Lithuania",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "112", "description": "Police emergencies"},
            {"service": "Fire", "number": "112", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "112", "description": "Medical emergencies"},
        ],
    },
    "slovenia": {
        "country_code": "SI",
        "country_name": "Slovenia",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "113", "description": "Police emergencies"},
            {"service": "Fire", "number": "112", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "112", "description": "Medical emergencies"},
            {"service": "Mountain Rescue", "number": "112", "description": "Mountain rescue"},
        ],
    },
    "slovakia": {
        "country_code": "SK",
        "country_name": "Slovakia",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "158", "description": "Police emergencies"},
            {"service": "Fire", "number": "150", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "155", "description": "Medical emergencies"},
        ],
    },
    "ukraine": {
        "country_code": "UA",
        "country_name": "Ukraine",
        "services": [
            {"service": "Police", "number": "102", "description": "Police emergencies"},
            {"service": "Fire", "number": "101", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "103", "description": "Medical emergencies"},
            {"service": "Universal Emergency", "number": "112", "description": "All emergencies"},
        ],
    },
    "serbia": {
        "country_code": "RS",
        "country_name": "Serbia",
        "services": [
            {"service": "Police", "number": "192", "description": "Police emergencies"},
            {"service": "Fire", "number": "193", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "194", "description": "Medical emergencies"},
            {"service": "General Emergency", "number": "112", "description": "All emergencies"},
        ],
    },
    "cuba": {
        "country_code": "CU",
        "country_name": "Cuba",
        "services": [
            {"service": "Police", "number": "106", "description": "Police emergencies"},
            {"service": "Fire", "number": "105", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "104", "description": "Medical emergencies"},
        ],
    },
    "costa rica": {
        "country_code": "CR",
        "country_name": "Costa Rica",
        "services": [
            {"service": "Police", "number": "911", "description": "Police emergencies"},
            {"service": "Fire", "number": "911", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "911", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "1192", "description": "Tourist assistance"},
        ],
    },
    "guatemala": {
        "country_code": "GT",
        "country_name": "Guatemala",
        "services": [
            {"service": "Police", "number": "110", "description": "Police emergencies"},
            {"service": "Fire", "number": "122", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "123", "description": "Medical emergencies"},
        ],
    },
    "honduras": {
        "country_code": "HN",
        "country_name": "Honduras",
        "services": [
            {"service": "Police", "number": "199", "description": "Police emergencies"},
            {"service": "Fire", "number": "198", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "195", "description": "Medical emergencies"},
        ],
    },
    "panama": {
        "country_code": "PA",
        "country_name": "Panama",
        "services": [
            {"service": "Police", "number": "104", "description": "Police emergencies"},
            {"service": "Fire", "number": "103", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "911", "description": "Medical emergencies"},
        ],
    },
    "jamaica": {
        "country_code": "JM",
        "country_name": "Jamaica",
        "services": [
            {"service": "Police", "number": "119", "description": "Police emergencies"},
            {"service": "Fire", "number": "110", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "110", "description": "Medical emergencies"},
            {"service": "Tourist Police", "number": "(876) 929-9200", "description": "Tourist assistance"},
        ],
    },
    "uruguay": {
        "country_code": "UY",
        "country_name": "Uruguay",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "994", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "998", "description": "Medical emergencies"},
        ],
    },
    "venezuela": {
        "country_code": "VE",
        "country_name": "Venezuela",
        "services": [
            {"service": "Police", "number": "171", "description": "Police emergencies"},
            {"service": "Fire", "number": "166", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "171", "description": "Medical emergencies"},
        ],
    },
    "zimbabwe": {
        "country_code": "ZW",
        "country_name": "Zimbabwe",
        "services": [
            {"service": "Police", "number": "995", "description": "Police emergencies"},
            {"service": "Fire", "number": "993", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "994", "description": "Medical emergencies"},
        ],
    },
    "iraq": {
        "country_code": "IQ",
        "country_name": "Iraq",
        "services": [
            {"service": "Police", "number": "104", "description": "Police emergencies"},
            {"service": "Fire", "number": "115", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "115", "description": "Medical emergencies"},
        ],
    },
    "israel": {
        "country_code": "IL",
        "country_name": "Israel",
        "services": [
            {"service": "Police", "number": "100", "description": "Police emergencies"},
            {"service": "Fire", "number": "102", "description": "Fire emergencies"},
            {"service": "Ambulance (Magen David Adom)", "number": "101", "description": "Medical emergencies"},
            {"service": "General Emergency", "number": "112", "description": "All emergencies"},
        ],
    },
    "qatar": {
        "country_code": "QA",
        "country_name": "Qatar",
        "services": [
            {"service": "Police", "number": "999", "description": "Police emergencies"},
            {"service": "Fire", "number": "999", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "999", "description": "Medical emergencies"},
        ],
    },
    "monaco": {
        "country_code": "MC",
        "country_name": "Monaco",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "17", "description": "Police emergencies"},
            {"service": "Fire", "number": "18", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "15", "description": "Medical emergencies"},
        ],
    },
    "andorra": {
        "country_code": "AD",
        "country_name": "Andorra",
        "services": [
            {"service": "European Emergency", "number": "112", "description": "All emergencies (EU standard)"},
            {"service": "Police", "number": "110", "description": "Police emergencies"},
            {"service": "Fire", "number": "118", "description": "Fire emergencies"},
            {"service": "Ambulance", "number": "118", "description": "Medical emergencies"},
        ],
    },
}

# ─── City-to-country mapping ─────────────────────────────────────────────────

CITY_TO_COUNTRY: Dict[str, str] = {
    # Bangladesh
    "dhaka": "bangladesh", "chittagong": "bangladesh", "sylhet": "bangladesh",
    "cox's bazar": "bangladesh", "coxs bazar": "bangladesh", "rajshahi": "bangladesh",
    "khulna": "bangladesh", "barishal": "bangladesh", "rangpur": "bangladesh",
    "comilla": "bangladesh", " Gazipur": "bangladesh", "narayanganj": "bangladesh",
    # United States
    "new york": "united states", "los angeles": "united states", "chicago": "united states",
    "san francisco": "united states", "miami": "united states", "las vegas": "united states",
    "washington": "united states", "boston": "united states", "seattle": "united states",
    "honolulu": "united states", "orlando": "united states", "san diego": "united states",
    "austin": "united states", "denver": "united states", "nashville": "united states",
    "atlanta": "united states", "dallas": "united states", "houston": "united states",
    "philadelphia": "united states", "phoenix": "united states", "san antonio": "united states",
    # United Kingdom
    "london": "united kingdom", "edinburgh": "united kingdom", "manchester": "united kingdom",
    "liverpool": "united kingdom", "glasgow": "united kingdom", "birmingham": "united kingdom",
    "bristol": "united kingdom", "oxford": "united kingdom", "cambridge": "united kingdom",
    "cardiff": "united kingdom", "belfast": "united kingdom", "york": "united kingdom",
    # Japan
    "tokyo": "japan", "osaka": "japan", "kyoto": "japan", "hiroshima": "japan",
    "nagoya": "japan", "fukuoka": "japan", "sapporo": "japan", "okinawa": "japan",
    "nara": "japan", "kobe": "japan", "yokohama": "japan", "kanazawa": "japan",
    "nikko": "japan", "hakone": "japan", "mount fuji": "japan", "fuji": "japan",
    # France
    "paris": "france", "nice": "france", "lyon": "france", "marseille": "france",
    "bordeaux": "france", "strasbourg": "france", "cannes": "france", "toulouse": "france",
    "mont saint michel": "france", "annecy": "france", "chamonix": "france",
    "loire valley": "france", "provence": "france", "normandy": "france",
    # Germany
    "berlin": "germany", "munich": "germany", "hamburg": "germany", "frankfurt": "germany",
    "cologne": "germany", "dresden": "germany", "stuttgart": "germany", "heidelberg": "germany",
    "nuremberg": "germany", "dusseldorf": "germany", "fussen": "germany",
    # Italy
    "rome": "italy", "florence": "italy", "venice": "italy", "milan": "italy",
    "naples": "italy", "amalfi": "italy", "cinque terre": "italy", "pompeii": "italy",
    "verona": "italy", "pisa": "italy", "siena": "italy", "bologna": "italy",
    "capri": "italy", "sicily": "italy", "sardinia": "italy", "turin": "italy",
    # Spain
    "barcelona": "spain", "madrid": "spain", "seville": "spain", "granada": "spain",
    "valencia": "spain", "malaga": "spain", "bilbao": "spain", "san sebastian": "spain",
    "ibiza": "spain", "majorca": "spain", "mallorca": "spain", "tenerife": "spain",
    "ibiza": "spain", "zaragoza": "spain",
    # Australia
    "sydney": "australia", "melbourne": "australia", "brisbane": "australia",
    "perth": "australia", "gold coast": "australia", "cairns": "australia",
    "adelaide": "australia", "darwin": "australia", "hobart": "australia",
    "great barrier reef": "australia", "alice springs": "australia",
    # India
    "delhi": "india", "mumbai": "india", "jaipur": "india", "agra": "india",
    "bangalore": "india", "chennai": "india", "kolkata": "india", "goa": "india",
    "varanasi": "india", "udaipur": "india", "jodhpur": "india", "kochi": "india",
    "himachal pradesh": "india", "kashmir": "india", "rishikesh": "india",
    # Thailand
    "bangkok": "thailand", "phuket": "thailand", "chiang mai": "thailand",
    "pattaya": "thailand", "krabi": "thailand", "koh samui": "thailand",
    "koh phi phi": "thailand", "pai": "thailand", "ayutthaya": "thailand",
    "sukhothai": "thailand", "kanchanaburi": "thailand",
    # Canada
    "toronto": "canada", "vancouver": "canada", "montreal": "canada",
    "calgary": "canada", "ottawa": "canada", "quebec": "canada", "victoria": "canada",
    "whistler": "canada", "banff": "canada", "jasper": "canada",
    # Brazil
    "rio de janeiro": "brazil", "sao paulo": "brazil", "salvador": "brazil",
    "brasilia": "brazil", "fortaleza": "brazil", "recife": "brazil",
    "manaus": "brazil", "curitiba": "brazil",
    # Mexico
    "mexico city": "mexico", "cancun": "mexico", "playa del carmen": "mexico",
    "tulum": "mexico", "puerto vallarta": "mexico", "guadalajara": "mexico",
    "oaxaca": "mexico", "san miguel de allende": "mexico", "los cabos": "mexico",
    # China
    "beijing": "china", "shanghai": "china", "hong kong": "hong kong",
    "guangzhou": "china", "shenzhen": "china", "chengdu": "china", "xian": "china",
    "hangzhou": "china", "suzhou": "china", "lhasa": "china",
    # South Korea
    "seoul": "south korea", "busan": "south korea", "jeju": "south korea",
    "gyeongju": "south korea", "incheon": "south korea",
    # Singapore
    "singapore": "singapore",
    # UAE
    "dubai": "uae", "abu dhabi": "uae", "sharjah": "uae",
    # Turkey
    "istanbul": "turkey", "ankara": "turkey", "cappadocia": "turkey",
    "antalya": "turkey", "izmir": "turkey", "bodrum": "turkey",
    "pamukkale": "turkey", "ephesus": "turkey",
    # Egypt
    "cairo": "egypt", "luxor": "egypt", "aswan": "egypt", "sharm el sheikh": "egypt",
    "hurghada": "egypt", "alexandria": "egypt",
    # Morocco
    "marrakech": "morocco", "casablanca": "morocco", "fes": "morocco",
    "chefchaouen": "morocco", "essaouira": "morocco", "tangier": "morocco",
    "merzouga": "morocco",
    # Greece
    "athens": "greece", "santorini": "greece", "mykonos": "greece",
    "crete": "greece", "rhodes": "greece", "corfu": "greece",
    "thessaloniki": "greece", "zakynthos": "greece",
    # Portugal
    "lisbon": "portugal", "porto": "portugal", "faro": "portugal",
    "madeira": "portugal", "azores": "portugal", "sintra": "portugal",
    # Netherlands
    "amsterdam": "netherlands", "rotterdam": "netherlands", "the hague": "netherlands",
    "utrecht": "netherlands",
    # Switzerland
    "zurich": "switzerland", "geneva": "switzerland", "lucerne": "switzerland",
    "interlaken": "switzerland", "bern": "switzerland", "zermatt": "switzerland",
    "grindelwald": "switzerland", "basel": "switzerland",
    # Argentina
    "buenos aires": "argentina", "bariloche": "argentina", "mendoza": "argentina",
    "ushuaia": "argentina", "salta": "argentina",
    # South Africa
    "cape town": "south africa", "johannesburg": "south africa",
    "durban": "south africa", "kruger": "south africa",
    # Indonesia
    "bali": "indonesia", "jakarta": "indonesia", "yogyakarta": "indonesia",
    "lombok": "indonesia", "komodo": "indonesia", "raja ampat": "indonesia",
    # Vietnam
    "hanoi": "vietnam", "ho chi minh": "vietnam", "da nang": "vietnam",
    "hoi an": "vietnam", "nha trang": "vietnam", "phu quoc": "vietnam",
    "ha long bay": "vietnam", "sapa": "vietnam",
    # Malaysia
    "kuala lumpur": "malaysia", "penang": "malaysia", "langkawi": "malaysia",
    "kota kinabalu": "malaysia", "malacca": "malaysia", "melaka": "malaysia",
    # Philippines
    "manila": "philippines", "cebu": "philippines", "palawan": "philippines",
    "boracay": "philippines", "siargao": "philippines", "bohol": "philippines",
    # Ireland
    "dublin": "ireland", "galway": "ireland", "cork": "ireland",
    "killarney": "ireland", "belfast": "united kingdom",
    # New Zealand
    "auckland": "new zealand", "queenstown": "new zealand", "wellington": "new zealand",
    "christchurch": "new zealand", "rotorua": "new zealand", "fiordland": "new zealand",
    # Russia
    "moscow": "russia", "st. petersburg": "russia", "saint petersburg": "russia",
    # Saudi Arabia
    "riyadh": "saudi arabia", "jeddah": "saudi arabia", "mecca": "saudi arabia",
    "medina": "saudi arabia",
    # Cambodia
    "phnom penh": "cambodia", "siem reap": "cambodia", "angkor wat": "cambodia",
    # Sri Lanka
    "colombo": "sri lanka", "kandy": "sri lanka", "galle": "sri lanka",
    "sigiriya": "sri lanka", "ella": "sri lanka",
    # Nepal
    "kathmandu": "nepal", "pokhara": "nepal", "lumbini": "nepal",
    # Pakistan
    "islamabad": "pakistan", "karachi": "pakistan", "lahore": "pakistan",
    "lahore": "pakistan",
    # Taiwan
    "taipei": "taiwan", "kaohsiung": "taiwan", "taichung": "taiwan",
    # Hong Kong
    "hong kong": "hong kong",
    # Macau
    "macau": "macau", "macao": "macau",
    # Iceland
    "reykjavik": "iceland",
    # Cuba
    "havana": "cuba", "varadero": "cuba", "trinidad": "cuba",
    # Costa Rica
    "san jose": "costa rica", "arenal": "costa rica", "manuel antonio": "costa rica",
    # Jordan
    "amman": "jordan", "petra": "jordan", "wadi rum": "jordan", "aqaba": "jordan",
    # Kenya
    "nairobi": "kenya", "mombasa": "kenya", "masai mara": "kenya",
    # Tanzania
    "dar es salaam": "tanzania", "zanzibar": "tanzania", "kilimanjaro": "tanzania",
    "serengeti": "tanzania",
    # Peru
    "lima": "peru", "cusco": "peru", "machu picchu": "peru", "arequipa": "peru",
    # Chile
    "santiago": "chile", "valparaiso": "chile", "atacama": "chile",
    # Colombia
    "bogota": "colombia", "cartagena": "colombia", "medellin": "colombia",
    # Ecuador
    "quito": "ecuador", "galapagos": "ecuador", "guayaquil": "ecuador",
    # Lebanon
    "beirut": "lebanon", "baalbek": "lebanon", "byblos": "lebanon",
    # Maldives
    "male": "maldives",
    # Mauritius
    "port louis": "mauritius",
    # Madagascar
    "antananarivo": "madagascar",
    # Zimbabwe
    "harare": "zimbabwe", "victoria falls": "zimbabwe",
    # Qatar
    "doha": "qatar",
    # Kuwait
    "kuwait city": "kuwait",
    # Oman
    "muscat": "oman",
    # Myanmar
    "yangon": "myanmar", "mandalay": "myanmar", "bagan": "myanmar",
    # Laos
    "luang prabang": "laos", "vientiane": "laos", "vang vieng": "laos",
    # Russia
    "moscow": "russia", "st petersburg": "russia",
    # Tunisia
    "tunis": "tunisia", "sousse": "tunisia", "djerba": "tunisia",
    # Serbia
    "belgrade": "serbia",
    # Croatia
    "dubrovnik": "croatia", "split": "croatia", "zagreb": "croatia",
    # Czech Republic
    "prague": "czech republic", "cesky krumlov": "czech republic",
    # Austria
    "vienna": "austria", "salzburg": "austria", "hallstatt": "austria",
    # Belgium
    "brussels": "belgium", "bruges": "belgium", "ghent": "belgium",
    # Hungary
    "budapest": "hungary",
    # Romania
    "bucharest": "romania", "brasov": "romania", "transylvania": "romania",
    # Poland
    "warsaw": "poland", "krakow": "poland", "gdansk": "poland",
    # Denmark
    "copenhagen": "denmark",
    # Finland
    "helsinki": "finland",
    # Norway
    "oslo": "norway", "bergen": "norway", "tromso": "norway",
    # Sweden
    "stockholm": "sweden", "gothenburg": "sweden",
    # Luxembourg
    "luxembourg city": "luxembourg",
    # Slovenia
    "ljubljana": "slovenia", "bled": "slovenia",
    # Slovakia
    "bratislava": "slovakia",
    # Lithuania
    "vilnius": "lithuania",
    # Ukraine
    "kyiv": "ukraine", "lviv": "ukraine",
    # Andorra
    "andorra la vella": "andorra",
    # Monaco
    "monaco": "monaco",
}


def _resolve_country(destination: str) -> Optional[Tuple[str, str]]:
    """Resolve a destination string to (country_key, country_name).

    Tries exact match first, then city-to-country mapping, then partial match.

    Returns:
        Tuple of (country_key, country_name) or None if not found.
    """
    dest_lower = destination.lower().strip()

    # 1. Direct match against country names in EMERGENCY_DB
    if dest_lower in EMERGENCY_DB:
        entry = EMERGENCY_DB[dest_lower]
        return dest_lower, entry["country_name"]

    # 2. Partial match: check if any country name is contained in the destination
    for country_key, entry in EMERGENCY_DB.items():
        if country_key in dest_lower or dest_lower in country_key:
            return country_key, entry["country_name"]

    # 3. City-to-country mapping
    for city, country_key in CITY_TO_COUNTRY.items():
        if city in dest_lower or dest_lower in city:
            if country_key in EMERGENCY_DB:
                entry = EMERGENCY_DB[country_key]
                return country_key, entry["country_name"]

    return None


def get_emergency_contacts(destination: str) -> List[Dict[str, str]]:
    """Get emergency contacts for a destination.

    Resolves the destination to a country and returns country-specific
    emergency numbers. Falls back to international numbers if country
    is not found.

    Args:
        destination: City, country, or region name.

    Returns:
        List of dicts with keys: service, number, description, country, flag.
    """
    resolved = _resolve_country(destination)

    if resolved:
        country_key, country_name = resolved
        entry = EMERGENCY_DB[country_key]
        flag = COUNTRY_FLAGS.get(entry.get("country_code", ""), "")

        result = []
        for svc in entry["services"]:
            result.append({
                "service": svc["service"],
                "number": svc["number"],
                "description": svc["description"],
                "country": country_name,
                "flag": flag,
            })
        return result

    # Fallback: international emergency number
    return [
        {
            "service": "International Emergency",
            "number": "112",
            "description": "Works in most countries. For Police, Fire, and Ambulance.",
            "country": destination,
            "flag": "",
        },
        {
            "service": "Local Police",
            "number": "112",
            "description": "Dial 112 for emergency services in most countries",
            "country": destination,
            "flag": "",
        },
        {
            "service": "Your Embassy",
            "number": "Check embassy website",
            "description": "Contact your country's embassy for assistance abroad",
            "country": destination,
            "flag": "",
        },
    ]
