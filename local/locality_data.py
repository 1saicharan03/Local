# Static directory for the "Know Your Locality" page.
# Add a city by copying the Hyderabad block. Keys are lowercase.
# Leave "phone" empty until you've verified the number.

CATEGORIES = ["Hospitals", "Police Stations", "Coaching Centers"]

# National numbers for India: shown for every city
EMERGENCY_NUMBERS = [
    {"name": "National Emergency (Police, Fire, Ambulance)", "number": "112"},
    {"name": "Police", "number": "100"},
    {"name": "Fire", "number": "101"},
    {"name": "Ambulance", "number": "102"},
    {"name": "Emergency Ambulance", "number": "108"},
    {"name": "Women Helpline", "number": "1091"},
    {"name": "Child Helpline", "number": "1098"},
]

DIRECTORY = {
    "telangana": {
        "hyderabad": {
            "Hospitals": [
                {"name": "Osmania General Hospital", "area": "Afzalgunj", "phone": ""},
                {"name": "Gandhi Hospital", "area": "Musheerabad", "phone": ""},
                {"name": "NIMS", "area": "Punjagutta", "phone": ""},
                {"name": "Niloufer Hospital", "area": "Red Hills", "phone": ""},
            ],
            "Police Stations": [
                {"name": "Abids Police Station", "area": "Abids", "phone": ""},
                {"name": "Banjara Hills Police Station", "area": "Banjara Hills", "phone": ""},
                {"name": "Begumpet Police Station", "area": "Begumpet", "phone": ""},
            ],
            "Coaching Centers": [],   # add your own entries
        },
    },
}


def get_locality(state, city):
    """Return {category: [entries]} for a city, or None if we have no data for it."""
    state = (state or "").strip().lower()
    city = (city or "").strip().lower()
    if state:
        return DIRECTORY.get(state, {}).get(city)
    # State not given: search every state for the city name
    for cities in DIRECTORY.values():
        if city in cities:
            return cities[city]
    return None