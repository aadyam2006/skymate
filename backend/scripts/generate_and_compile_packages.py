"""
SkyMate Multi-Destination Package Generator & Compiler
Generates complete schema-compliant JSON packages and compiles high-speed SQLite FTS5 bundles
with rich Hotels, Airport Transit, Sights, Food, Etiquette, and Safety for Tokyo, Paris, NYC, Bali, Rome, Dubai, Goa, and London.
"""

import json
from pathlib import Path
import sys
import subprocess

BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.app.services.package_compiler import compile_package_to_sqlite

PACKAGES_DIR = BASE_DIR / "shared" / "packages"

PACKAGES_DATA = {
    "nyc": {
        "manifest": {
            "package_id": "nyc_us_v1",
            "destination_id": "nyc",
            "name": "New York City",
            "country": "USA",
            "version": 1,
            "schema_version": "1.0.0",
            "created_at": "2026-11-19T12:00:00Z",
            "size_bytes": 172000,
            "checksum_sha256": "nyc_sha256_verified",
            "capabilities": {
                "offline_fts": True,
                "offline_slm_rag": True,
                "offline_maps": True,
                "audio_phrases": False
            }
        },
        "overview": {
            "tagline": "The City That Never Sleeps: iconic skylines, world-class theater, and endless culture across five boroughs.",
            "summary": "New York City comprises 5 boroughs sitting where the Hudson River meets the Atlantic Ocean. At its core is Manhattan, among the world's major commercial, financial and cultural centers.",
            "currency": {
                "name": "US Dollar",
                "code": "USD",
                "symbol": "$",
                "tipping_culture": "Tipping is customary and expected. 18% to 22% is standard in sit-down restaurants, 10-15% for yellow cabs, and $1-$2 per drink at bars."
            },
            "language": "English",
            "timezone": "EST (UTC-5)",
            "emergency_numbers": {
                "police": "911",
                "ambulance": "911",
                "tourist_helpline": "311 (NYC City Services)"
            },
            "cultural_dos_and_donts": {
                "dos": [
                    "Walk briskly and keep to the right on sidewalks and subway stairs.",
                    "Tip 18-20% at restaurants, diners, and yellow cabs.",
                    "Use OMNY contactless payment by tapping your phone or credit card at subway turnstiles."
                ],
                "donts": [
                    "Do not stop abruptly in the middle of busy Manhattan sidewalks to look at your phone.",
                    "Do not enter an empty subway car on a crowded train—it usually means the AC is broken or there is a strong odor.",
                    "Do not accept rides from unlicensed gypsy cab touts inside JFK or LGA airport terminals; always use the official taxi dispatch stand."
                ]
            }
        },
        "airports": [
            {
                "id": "jfk_nyc",
                "name": "John F. Kennedy International Airport",
                "code": "JFK",
                "distance_to_center": "26 km southeast of Midtown Manhattan",
                "express_train": "AirTrain ($8.50) + Long Island Rail Road (LIRR) to Grand Central or Penn Station (35 mins total, $5-$11 off-peak) or E subway line.",
                "taxi_estimate": "Official Yellow Cab flat rate to Manhattan: $70.00 + $2.50 peak surcharge + tolls and tip (~$95-$105 total).",
                "arrival_tips": "Tap your phone or credit card at OMNY gates when exiting the AirTrain; ignore unlicensed drivers calling out 'Taxi?' in the terminal."
            },
            {
                "id": "lga_nyc",
                "name": "LaGuardia Airport",
                "code": "LGA",
                "distance_to_center": "15 km east of Midtown Manhattan",
                "express_train": "Free Q70-SBS LaGuardia Link bus direct to Jackson Heights subway hub (10 mins, free transfer to E/F/7 subway trains).",
                "taxi_estimate": "Metered taxi to Midtown: $45 - $65 (plus tolls and 20% tip).",
                "arrival_tips": "LaGuardia was recently rebuilt and Terminal B is rated among the best in North America. The free Q70 bus is the fastest and cheapest route into Manhattan."
            }
        ],
        "hotels": [
            {
                "id": "citizenm_bowery",
                "name": "citizenM New York Bowery",
                "neighborhood": "Lower East Side / Bowery",
                "tier": "Modern Tech Boutique • 4-Star",
                "price_night": "$220 - $380",
                "rating": 4.8,
                "airport_distance": "22 km from JFK (45m via AirTrain + J train to Bowery Station) | 16 km from LGA",
                "nearest_transit": "Bowery Station (J/Z trains, 1m walk) or Grand St (B/D trains)",
                "description": "Tallest modular hotel in the world featuring CloudM 360-degree rooftop bar overlooking the Manhattan skyline, MoodPad room controls, and XL king beds.",
                "tips": "Head up to the CloudM rooftop bar at sunset for panoramic views without paying $40 observation deck fees."
            },
            {
                "id": "arlo_midtown",
                "name": "Arlo Midtown Manhattan",
                "neighborhood": "Hell's Kitchen / Midtown West",
                "tier": "Design Lifestyle • 4-Star",
                "price_night": "$240 - $420",
                "rating": 4.7,
                "airport_distance": "25 km from JFK (40m via LIRR into Penn Station, then 6m walk) | 15 km from LGA",
                "nearest_transit": "34th St - Penn Station (A/C/E, 1/2/3 lines, 5m walk)",
                "description": "Chic Midtown hub with sunlit outdoor terraces, artisan coffee shop, and walking access to Broadway theaters and High Line park.",
                "tips": "Request a room above the 18th floor for quiet nights away from Midtown street sirens."
            },
            {
                "id": "pod_51",
                "name": "Pod 51 Hotel",
                "neighborhood": "Midtown East",
                "tier": "Smart Micro-Budget • 3-Star",
                "price_night": "$120 - $190",
                "rating": 4.5,
                "airport_distance": "24 km from JFK (45m direct via E train to Lexington Ave/53rd St) | 14 km from LGA",
                "nearest_transit": "Lexington Ave / 51st-53rd St (E/M/6 lines, 2m walk)",
                "description": "Efficient, colorful micro-rooms in an ultra-prime location near Rockefeller Center with a leafy rooftop terrace and Clinton Hall beer garden.",
                "tips": "Incredible value for solo travelers or budget duos who want Manhattan location at half normal prices."
            },
            {
                "id": "twa_hotel_jfk",
                "name": "TWA Hotel at JFK Airport",
                "neighborhood": "JFK Airport Terminal 5",
                "tier": "Iconic Jet-Age Transit • 4-Star",
                "price_night": "$280 - $450",
                "rating": 4.8,
                "airport_distance": "0 km (Directly connected to JFK Terminal 5 via vintage flight tubes)",
                "nearest_transit": "JFK AirTrain (Terminal 5 station)",
                "description": "Eero Saarinen's 1962 flight center transformed into a retro masterpiece with a rooftop infinity pool overlooking active jet runways, and cocktail lounge inside a 1958 Lockheed Constellation 'Connie'.",
                "tips": "Book runway-view rooms for floor-to-ceiling ultra-thick glass that blocks 100% of jet engine noise."
            }
        ],
        "landmarks": [
            {
                "id": "statue_of_liberty",
                "name": "Statue of Liberty & Ellis Island",
                "local_name": "Lady Liberty",
                "category": "Historical Monument",
                "neighborhood": "New York Harbor",
                "description": "A colossal neoclassical sculpture on Liberty Island, gifted by France in 1886 to commemorate the centenary of the US Declaration of Independence.",
                "coordinates": { "lat": 40.6892, "lng": -74.0445 },
                "tips": ["Take the free Staten Island Ferry from Whitehall Terminal for incredible skyline and Statue views without paying tour boat fees."],
                "tags": ["monument", "historic", "viewpoint"]
            },
            {
                "id": "central_park",
                "name": "Central Park",
                "local_name": "Central Park",
                "category": "Urban Park",
                "neighborhood": "Manhattan",
                "description": "843 acres of tranquil green landscape nestled between the Upper West and Upper East Sides of Manhattan.",
                "coordinates": { "lat": 40.785091, "lng": -73.968285 },
                "tips": ["Visit Bethesda Terrace, Bow Bridge, and the Strawberry Fields Imagine mosaic honoring John Lennon."],
                "tags": ["park", "nature", "walk"]
            },
            {
                "id": "brooklyn_bridge",
                "name": "Brooklyn Bridge",
                "local_name": "Brooklyn Bridge",
                "category": "Historic Suspension Bridge",
                "neighborhood": "Lower Manhattan to DUMBO",
                "description": "A hybrid cable-stayed/suspension bridge completed in 1883, connecting Manhattan and Brooklyn over the East River.",
                "coordinates": { "lat": 40.7061, "lng": -73.9969 },
                "tips": ["Walk from Brooklyn toward Manhattan at golden hour for stunning views of the Lower Manhattan skyline."],
                "tags": ["architecture", "views", "bridge"]
            }
        ],
        "foods": [
            {
                "id": "ny_pizza",
                "name": "New York Style Pizza",
                "local_name": "NY Slice",
                "category": "Iconic Street Food",
                "price_estimate": "$3.00 - $5.00 per slice",
                "description": "Wide, thin-crust, foldable slices topped with tomato sauce and shredded mozzarella cheese, baked in gas deck ovens.",
                "recommended_spots": ["Joe's Pizza (Greenwich Village)", "Scarr's Pizza (Lower East Side)"],
                "dietary": ["Vegetarian option readily available"]
            },
            {
                "id": "ny_bagel",
                "name": "New York Bagel with Schmear & Lox",
                "local_name": "Bagel and Lox",
                "category": "Breakfast & Deli",
                "price_estimate": "$5.00 - $16.00",
                "description": "Kettle-boiled then baked malt bagel with cream cheese, thinly sliced smoked salmon, capers, and red onion.",
                "recommended_spots": ["Ess-a-Bagel", "Russ & Daughters (Houston St)"],
                "dietary": ["Pescatarian", "Dairy"]
            }
        ],
        "transit": {
            "metro": {
                "name": "MTA New York City Subway",
                "payment": "OMNY contactless tap-to-pay ($2.90 per ride with 7-day fare cap).",
                "operating_hours": "Operates 24/7, 365 days a year.",
                "etiquette": ["Stand on the right on escalators.", "Let arriving passengers exit the train before stepping on."]
            }
        },
        "phrases": [
            { "english": "Regular coffee", "phrase": "Coffee with milk and sugar", "pronunciation": "In NYC diners, 'regular' implies milk and two sugars", "category": "Diner Slang" },
            { "english": "Where is the subway?", "phrase": "Where's the nearest train station?", "pronunciation": "New Yorkers say 'train' or 'subway', not 'metro'", "category": "Transit" },
            { "english": "To go or for here?", "phrase": "Take out or dine in?", "pronunciation": "Standard question at deli and bodega counters", "category": "Dining" }
        ],
        "quizzes": [
            {
                "id": "q_nyc_1",
                "question": "What is the standard tipping percentage expected at sit-down restaurants in New York City?",
                "options": ["No tipping required", "5% to 10%", "18% to 22%", "Round up loose coins only"],
                "correct_option_index": 2,
                "explanation": "In New York City, 18% to 22% is the standard social expectation for restaurant service staff."
            }
        ]
    },
    "bali": {
        "manifest": {
            "package_id": "bali_id_v1",
            "destination_id": "bali",
            "name": "Bali",
            "country": "Indonesia",
            "version": 1,
            "schema_version": "1.0.0",
            "created_at": "2026-11-19T12:00:00Z",
            "size_bytes": 165000,
            "checksum_sha256": "bali_sha256_verified",
            "capabilities": {
                "offline_fts": True,
                "offline_slm_rag": True,
                "offline_maps": True,
                "audio_phrases": False
            }
        },
        "overview": {
            "tagline": "Island of the Gods: emerald rice terraces, sacred Hindu sea temples, and sunset beaches.",
            "summary": "Bali is an Indonesian province renowned for forested volcanic mountains, iconic rice paddies, beaches, coral reefs, and vibrant Hindu spiritual heritage.",
            "currency": {
                "name": "Indonesian Rupiah",
                "code": "IDR",
                "symbol": "Rp",
                "tipping_culture": "Tipping is not strictly customary, but 5% to 10% is greatly appreciated in tourist restaurants and for private drivers."
            },
            "language": "Indonesian / Balinese",
            "timezone": "WITA (UTC+8)",
            "emergency_numbers": {
                "police": "110",
                "ambulance": "118",
                "tourist_helpline": "+62-361-224600"
            },
            "cultural_dos_and_donts": {
                "dos": [
                    "Always wear a sarong and waist sash when entering any Hindu temple (pura).",
                    "Use your right hand to give or receive items, money, or food.",
                    "Be mindful of small woven palm-leaf Canang Sari offerings placed on sidewalks and doorsteps."
                ],
                "donts": [
                    "Do not step on or kick daily Canang Sari floral offerings on the ground.",
                    "Do not touch someone's head, which Balinese consider the sacred seat of the soul.",
                    "Do not swim at beaches marked with red danger flags due to strong undercurrents."
                ]
            }
        },
        "airports": [
            {
                "id": "dps_bali",
                "name": "Ngurah Rai International Airport (Denpasar)",
                "code": "DPS",
                "distance_to_center": "Located in Tuban/Kuta (12 km south of Seminyak, 38 km south of Ubud)",
                "express_train": "No rail link available. Official Grab/Gojek rideshare pick-up lounge located in the multi-story parking structure.",
                "taxi_estimate": "Fixed/Metered Bluebird Taxi to Kuta: Rp 80,000 (~$5); Seminyak: Rp 150,000–220,000 (~$10–$14); Ubud: Rp 350,000–450,000 (~$22–$30, 75-90 mins).",
                "arrival_tips": "Do not follow informal aggressive touts shouting 'Taxi Boss' in arrival exit; walk 2 minutes to the official Grab Lounge or Bluebird counter."
            }
        ],
        "hotels": [
            {
                "id": "alila_seminyak",
                "name": "Alila Seminyak",
                "neighborhood": "Seminyak Beachfront",
                "tier": "Eco-Luxury Beach Resort • 5-Star",
                "price_night": "$280 - $550",
                "rating": 4.9,
                "airport_distance": "12 km from DPS Airport (35m taxi)",
                "nearest_transit": "Petitenget Beach road (private car/scooter)",
                "description": "Stunning contemporary beachfront resort on Petitenget Beach with three tiered infinity pools, beach bar, and sunset views.",
                "tips": "Book direct ocean rooms on the higher floors for panoramic sunset ocean views."
            },
            {
                "id": "bisma_eight_ubud",
                "name": "Bisma Eight Ubud",
                "neighborhood": "Ubud Central / Monkey Forest",
                "tier": "Jungle Artisan Boutique • 5-Star",
                "price_night": "$180 - $320",
                "rating": 4.8,
                "airport_distance": "38 km from DPS Airport (75-90m private transfer)",
                "nearest_transit": "Jalan Bisma (10m walk to Ubud Market)",
                "description": "Sensory sanctuary nestled in the central Ubud jungle canopy featuring Japanese soaking cedar tubs, heated rooftop pool, and organic culinary farm.",
                "tips": "Free yoga sessions on the rooftop every morning with mist rising over the jungle trees."
            },
            {
                "id": "kosta_hostel_seminyak",
                "name": "Kosta Hostel Seminyak",
                "neighborhood": "Seminyak / Sunset Road",
                "tier": "Chic Design Budget • $",
                "price_night": "$25 - $65",
                "rating": 4.7,
                "airport_distance": "10 km from DPS Airport (25m taxi)",
                "nearest_transit": "Dewi Sri (scooter hub)",
                "description": "Boho-chic oasis with a pool, tropical greenery, onsite good food cafe, offering both private ensuite rooms and pristine dorm pods.",
                "tips": "Rent a scooter directly from the front desk for ~Rp 70,000 ($4.50) per day."
            }
        ],
        "landmarks": [
            {
                "id": "uluwatu_temple",
                "name": "Uluwatu Temple (Pura Luhur Uluwatu)",
                "local_name": "Pura Luhur Uluwatu",
                "category": "Cliffside Sea Temple",
                "neighborhood": "South Kuta (Bukit Peninsula)",
                "description": "An awe-inspiring Balinese Hindu temple built atop an almost perpendicular cliff 70 meters above the roaring Indian Ocean.",
                "coordinates": { "lat": -8.8291, "lng": 115.0849 },
                "tips": ["Watch the Kecak Fire Dance performance at 6:00 PM sunset. Guard loose glasses and phones from wild macaques."],
                "tags": ["temple", "sunset", "ocean", "views"]
            },
            {
                "id": "tegallalang_rice",
                "name": "Tegallalang Rice Terraces",
                "local_name": "Ceking Tegallalang",
                "category": "Cultural Landscape",
                "neighborhood": "Ubud",
                "description": "Steep terraced emerald valley utilizing the ancient Subak cooperative irrigation system dating back to the 8th century.",
                "coordinates": { "lat": -8.4312, "lng": 115.2776 },
                "tips": ["Arrive at sunrise (6:30 AM) to experience the morning mist with zero crowds."],
                "tags": ["nature", "rice", "scenic"]
            }
        ],
        "foods": [
            {
                "id": "nasi_goreng",
                "name": "Nasi Goreng & Mie Goreng",
                "local_name": "Nasi Goreng Spesial",
                "category": "Indonesian Classic",
                "price_estimate": "Rp 25,000 - Rp 60,000 ($2 - $4)",
                "description": "Fragrant wok-fried rice cooked with sweet kecap manis, garlic, shallots, egg, chicken satay skewers, and crispy kerupuk crackers.",
                "recommended_spots": ["Local Warungs across Ubud and Canggu"],
                "dietary": ["Can be ordered vegetarian (say 'tanpa daging')"]
            }
        ],
        "phrases": [
            { "english": "Thank you", "phrase": "Terima kasih", "pronunciation": "Te-ree-mah kah-see", "category": "Greetings" },
            { "english": "Good morning", "phrase": "Selamat pagi", "pronunciation": "Seh-lah-mat pah-gee", "category": "Greetings" }
        ],
        "quizzes": [
            {
                "id": "q_bali_1",
                "question": "What is mandatory to wear before entering any sacred Balinese temple?",
                "options": ["A swimming rashguard", "A traditional sarong and waist sash", "Hiking boots", "Formal suit"],
                "correct_option_index": 1,
                "explanation": "Wearing a sarong (kain) and waist sash (selendang) is strictly mandatory for both men and women at Balinese Hindu temples."
            }
        ]
    },
    "rome": {
        "manifest": {
            "package_id": "rome_it_v1",
            "destination_id": "rome",
            "name": "Rome",
            "country": "Italy",
            "version": 1,
            "schema_version": "1.0.0",
            "created_at": "2026-11-19T12:00:00Z",
            "size_bytes": 168000,
            "checksum_sha256": "rome_sha256_verified",
            "capabilities": {
                "offline_fts": True,
                "offline_slm_rag": True,
                "offline_maps": True,
                "audio_phrases": False
            }
        },
        "overview": {
            "tagline": "The Eternal City: gladiators, ancient ruins, renaissance palazzos, and authentic pasta.",
            "summary": "Rome, Italy’s capital, is a sprawling city with nearly 3,000 years of globally influential art, architecture and culture on display.",
            "currency": {
                "name": "Euro",
                "code": "EUR",
                "symbol": "€",
                "tipping_culture": "Coperto (cover charge for bread and service) is common. Leaving 1 to 2 Euros per person or rounding up is customary for good service."
            },
            "language": "Italian",
            "timezone": "CET (UTC+1)",
            "emergency_numbers": {
                "police": "112 / 113",
                "ambulance": "118",
                "tourist_helpline": "+39-06-0608"
            },
            "cultural_dos_and_donts": {
                "dos": [
                    "Drink from the free 'Nasone' public drinking fountains found across Rome.",
                    "Dress respectfully when visiting churches: shoulders and knees must be covered.",
                    "Enjoy an evening 'Passeggiata' stroll through the historic piazza squares."
                ],
                "donts": [
                    "Never order a cappuccino after 11:00 AM; Italians drink espresso only after midday.",
                    "Never cut spaghetti with a knife or ask for cream in authentic Roman carbonara.",
                    "Do not sit on the Spanish Steps; it is legally prohibited and carries fines."
                ]
            }
        },
        "airports": [
            {
                "id": "fco_rome",
                "name": "Leonardo da Vinci–Fiumicino Airport",
                "code": "FCO",
                "distance_to_center": "30 km southwest of Rome center",
                "express_train": "Leonardo Express non-stop direct train to Roma Termini station (32 mins, €14.00, departs every 15 minutes).",
                "taxi_estimate": "Official flat legal taxi fare to inside the Aurelian Walls: €50.00 (fixed by city law).",
                "arrival_tips": "Do not buy Leonardo Express tickets from third-party scalpers; buy directly from red Trenitalia touch-screens or validate paper tickets before boarding."
            },
            {
                "id": "cia_rome",
                "name": "Rome Ciampino Airport",
                "code": "CIA",
                "distance_to_center": "15 km southeast of Rome",
                "express_train": "Terravision / SIT airport coach direct to Roma Termini (40 mins, €6.00).",
                "taxi_estimate": "Official fixed legal taxi fare to central Rome: €31.00.",
                "arrival_tips": "Ciampino handles low-cost carriers like Ryanair and Wizz Air; queue at the official taxi rank outside the single terminal."
            }
        ],
        "hotels": [
            {
                "id": "singer_palace",
                "name": "Singer Palace Hotel Rome",
                "neighborhood": "Via del Corso / Pantheon",
                "tier": "Heritage Boutique Luxury • 5-Star",
                "price_night": "€350 - €650",
                "rating": 4.9,
                "airport_distance": "30 km from FCO (35m via Leonardo Express to Termini + short taxi) | 16 km from CIA",
                "nearest_transit": "Spagna Metro (Line A) or Barberini (Line A)",
                "description": "A 20th-century Art Deco palace built by the Singer sewing machine company, converted into a 30-room luxury hotel with rooftop restaurant overlooking Roman domes.",
                "tips": "5-minute walk to Trevi Fountain and the Pantheon."
            },
            {
                "id": "citizenm_tiberina",
                "name": "citizenM Rome Isola Tiberina",
                "neighborhood": "Jewish Ghetto / Tiber Island",
                "tier": "Design Smart Luxury • 4-Star",
                "price_night": "€160 - €280",
                "rating": 4.8,
                "airport_distance": "28 km from FCO (35m taxi) | 18 km from CIA",
                "nearest_transit": "Arenula/Cairoli Tram 8 stop (1m walk)",
                "description": "Contemporary tech hotel on the riverbank across from Tiber Island and Trastevere, filled with designer furniture and cocktail bar.",
                "tips": "Walk 3 minutes across the bridge into Trastevere for Rome's best evening pasta trattorias."
            },
            {
                "id": "the_romehello",
                "name": "The RomeHello",
                "neighborhood": "Repubblica / Termini",
                "tier": "Social Creative Budget • $",
                "price_night": "€45 - €130",
                "rating": 4.8,
                "airport_distance": "31 km from FCO (direct 32m Leonardo Express to Termini, then 5m walk)",
                "nearest_transit": "Repubblica Metro (Line A, 2m walk) or Roma Termini (5m walk)",
                "description": "Vibrant street-art filled hostel and hotel offering private double rooms and dorms, beer garden, and live acoustic nights.",
                "tips": "Extremely convenient for arrival and departure via train to Fiumicino Airport."
            }
        ],
        "landmarks": [
            {
                "id": "colosseum",
                "name": "The Colosseum (Colosseo)",
                "local_name": "Anfiteatro Flavio",
                "category": "Ancient Roman Monument",
                "neighborhood": "Piazza del Colosseo",
                "description": "Massive stone amphitheater commissioned around AD 70-72 by Emperor Vespasian for gladiator combats.",
                "coordinates": { "lat": 41.8902, "lng": 12.4922 },
                "tips": ["Book combined Colosseum + Roman Forum + Palatine Hill tickets well in advance."],
                "tags": ["ancient", "gladiator", "history", "monument"]
            }
        ],
        "foods": [
            {
                "id": "cacio_e_pepe",
                "name": "Cacio e Pepe & Carbonara",
                "local_name": "Primi Piatti Romani",
                "category": "Pasta",
                "price_estimate": "€10 - €16",
                "description": "Classic Roman pastas: Cacio e Pepe uses Pecorino Romano and cracked black pepper. Carbonara uses egg yolk, Pecorino, and guanciale (never cream).",
                "recommended_spots": ["Da Enzo al 29 (Trastevere)", "Felice a Testaccio"],
                "dietary": ["Dairy", "Pork in Carbonara"]
            }
        ],
        "phrases": [
            { "english": "Hello / Good day", "phrase": "Buongiorno", "pronunciation": "Bwohn-johr-noh", "category": "Greetings" },
            { "english": "Thank you very much", "phrase": "Grazie mille", "pronunciation": "Graht-see-eh meel-leh", "category": "Gratitude" }
        ],
        "quizzes": [
            {
                "id": "q_rome_1",
                "question": "What is considered a culinary faux pas in Italian coffee culture?",
                "options": ["Drinking espresso standing at the bar", "Ordering a cappuccino after 11:00 AM", "Adding brown sugar", "Drinking water before coffee"],
                "correct_option_index": 1,
                "explanation": "In Italy, milk-based coffees like cappuccino are strictly morning beverages. Italians drink black espresso after lunch or dinner."
            }
        ]
    },
    "dubai": {
        "manifest": {
            "package_id": "dubai_ae_v1",
            "destination_id": "dubai",
            "name": "Dubai",
            "country": "UAE",
            "version": 1,
            "schema_version": "1.0.0",
            "created_at": "2026-11-19T12:00:00Z",
            "size_bytes": 162000,
            "checksum_sha256": "dubai_sha256_verified",
            "capabilities": {
                "offline_fts": True,
                "offline_slm_rag": True,
                "offline_maps": True,
                "audio_phrases": False
            }
        },
        "overview": {
            "tagline": "Ultramodern architecture, desert adventures, luxury shopping, and golden coastlines.",
            "summary": "Dubai is a city and emirate in the UAE known for luxury shopping, ultramodern architecture and lively nightlife. Burj Khalifa dominates the skyscraper skyline.",
            "currency": {
                "name": "UAE Dirham",
                "code": "AED",
                "symbol": "د.إ",
                "tipping_culture": "10% to 15% is standard in restaurants. Rounding up taxi fares is customary."
            },
            "language": "Arabic / English widely spoken",
            "timezone": "GST (UTC+4)",
            "emergency_numbers": {
                "police": "999",
                "ambulance": "998",
                "tourist_helpline": "+971-800-4888"
            },
            "cultural_dos_and_donts": {
                "dos": [
                    "Dress modestly in malls, government buildings, and sacred areas (shoulders and knees covered).",
                    "Take the traditional wooden Abra boat across Dubai Creek for just 1 AED.",
                    "Enjoy the Dubai Fountain show outside the Dubai Mall in the evenings."
                ],
                "donts": [
                    "Do not drink alcohol in public outside licensed hotels, restaurants, and lounges.",
                    "Do not engage in public displays of affection in conservative public areas.",
                    "During the holy month of Ramadan, do not eat, drink, or chew gum in public between sunrise and sunset."
                ]
            }
        },
        "airports": [
            {
                "id": "dxb_dubai",
                "name": "Dubai International Airport",
                "code": "DXB",
                "distance_to_center": "5 km northeast of Downtown Dubai",
                "express_train": "Dubai Metro Red Line runs directly from Terminal 1 & 3 to Burj Khalifa / Dubai Mall (24 mins, 8.50 AED on Red Nol Ticket).",
                "taxi_estimate": "Official airport taxi flag drop: 25 AED. Ride to Downtown: ~55 - 75 AED ($15 - $20). Ride to Dubai Marina: ~95 - 120 AED ($26 - $33).",
                "arrival_tips": "Dubai Metro operates until midnight (1 AM on weekends). Dedicated Women & Children carriages marked with pink platform signs."
            }
        ],
        "hotels": [
            {
                "id": "armani_hotel_dubai",
                "name": "Armani Hotel Dubai",
                "neighborhood": "Downtown Dubai (Inside Burj Khalifa)",
                "tier": "Haute Couture Ultra-Luxury • 5-Star",
                "price_night": "AED 1,800 - AED 3,500 ($490 - $950)",
                "rating": 4.9,
                "airport_distance": "14 km from DXB (15m taxi or 24m direct via Red Line Metro)",
                "nearest_transit": "Burj Khalifa / Dubai Mall Metro Station",
                "description": "Occupying 11 floors of the Burj Khalifa skyscraper, personally designed by Giorgio Armani with private direct access into the Dubai Mall.",
                "tips": "Ask for a Fountain View suite for front-row private terrace views of the dancing fountain show every 30 minutes."
            },
            {
                "id": "rove_downtown",
                "name": "Rove Downtown Dubai",
                "neighborhood": "Downtown Dubai",
                "tier": "Smart Urban Lifestyle • 3-Star",
                "price_night": "AED 280 - AED 550 ($75 - $150)",
                "rating": 4.8,
                "airport_distance": "13 km from DXB (15m taxi)",
                "nearest_transit": "Financial Centre Metro Station (12m walk)",
                "description": "Super stylish modern hotel with outdoor pool framing Burj Khalifa views, 24h laundromat, indie boutique cinema, and free luggage lockers.",
                "tips": "Free shuttle buses run daily between the hotel, Dubai Mall, and Kite Beach."
            },
            {
                "id": "premier_inn_dxb_t3",
                "name": "Premier Inn Dubai International Airport",
                "neighborhood": "Opposite Terminal 3",
                "tier": "Direct Transit Hotel • 3-Star",
                "price_night": "AED 180 - AED 320 ($50 - $90)",
                "rating": 4.7,
                "airport_distance": "0.8 km from DXB Terminal 1 & 3 (Free 24h hotel shuttle every 30 mins)",
                "nearest_transit": "Emirates Metro Station (5m walk)",
                "description": "Rooftop swimming pool and whirlpool, soundproofed bedrooms, Costa Coffee in the lobby, and shuttle connections to airport and city attractions.",
                "tips": "Best budget stay for transit passengers and short overnight layovers."
            }
        ],
        "landmarks": [
            {
                "id": "burj_khalifa",
                "name": "Burj Khalifa",
                "local_name": "برج خليفة",
                "category": "Skyscraper & Observatory",
                "neighborhood": "Downtown Dubai",
                "description": "The world's tallest building standing at 828 meters (2,717 ft), featuring observation decks on levels 124, 125, and 148.",
                "coordinates": { "lat": 25.1972, "lng": 55.2744 },
                "tips": ["Book sunset tickets for At The Top observatory at least 2 weeks in advance."],
                "tags": ["record", "architecture", "viewpoint"]
            }
        ],
        "foods": [
            {
                "id": "shawarma",
                "name": "Authentic Arabic Shawarma",
                "local_name": "شاورما",
                "category": "Street Food",
                "price_estimate": "AED 8 - AED 18 ($2 - $5)",
                "description": "Slowly spit-roasted marinated chicken or lamb shaved into warm flatbread with toum garlic sauce, pickles, and crispy fries.",
                "recommended_spots": ["Al Mallah (2nd December Street)", "Operation: Falafel"],
                "dietary": ["Halal"]
            }
        ],
        "phrases": [
            { "english": "Hello", "phrase": "Marhaba (مرحبا)", "pronunciation": "Mar-hah-bah", "category": "Greetings" },
            { "english": "Thank you", "phrase": "Shukran (شكرا)", "pronunciation": "Shook-ran", "category": "Gratitude" }
        ],
        "quizzes": [
            {
                "id": "q_dubai_1",
                "question": "What is the official height of the world's tallest building, the Burj Khalifa in Dubai?",
                "options": ["650 meters", "828 meters", "1,000 meters", "500 meters"],
                "correct_option_index": 1,
                "explanation": "The Burj Khalifa stands at 828 meters (2,717 ft), officially holding the record for the world's tallest structure since 2010."
            }
        ]
    },
    "goa": {
        "manifest": {
            "package_id": "goa_in_v1",
            "destination_id": "goa",
            "name": "Goa",
            "country": "India",
            "version": 1,
            "schema_version": "1.0.0",
            "created_at": "2026-11-19T12:00:00Z",
            "size_bytes": 160000,
            "checksum_sha256": "goa_sha256_verified",
            "capabilities": {
                "offline_fts": True,
                "offline_slm_rag": True,
                "offline_maps": True,
                "audio_phrases": False
            }
        },
        "overview": {
            "tagline": "Golden palm-fringed coastlines, Portuguese colonial architecture, and aromatic seafood curries.",
            "summary": "Goa is a state in western India with coastlines stretching along the Arabian Sea. Evident in its preserved 17th-century churches and tropical spice plantations.",
            "currency": {
                "name": "Indian Rupee",
                "code": "INR",
                "symbol": "₹",
                "tipping_culture": "10% is customary in restaurants and beach shacks. Rounding up taxi fares is appreciated."
            },
            "language": "Konkani / English / Hindi",
            "timezone": "IST (UTC+5:30)",
            "emergency_numbers": {
                "police": "112 / 100",
                "ambulance": "108",
                "tourist_helpline": "+91-832-2438750"
            },
            "cultural_dos_and_donts": {
                "dos": [
                    "Embrace 'Susegad'—the relaxed, contented, laid-back Goan way of living.",
                    "Always wear a helmet and carry an active driving license when renting scooters.",
                    "Remove shoes when entering Hindu temples and dress respectfully in churches."
                ],
                "donts": [
                    "Never swim in the sea where red hazard flags are posted by lifeguards.",
                    "Do not drink alcohol on public beaches outside licensed beach shacks (punishable by fines).",
                    "Do not litter on pristine beach shores or marine sanctuaries."
                ]
            }
        },
        "airports": [
            {
                "id": "goi_dabolim",
                "name": "Dabolim Airport (South/Central Goa)",
                "code": "GOI",
                "distance_to_center": "28 km from Panaji, 40 km from Calangute, 25 km from South Goa beaches",
                "express_train": "Prepaid Taxi Counter inside arrival hall or book via GoaMiles official app.",
                "taxi_estimate": "Prepaid taxi to North Goa (Baga/Calangute): ₹1,400 - ₹1,800; South Goa (Benaulim/Colva): ₹900 - ₹1,300.",
                "arrival_tips": "Book from the government pre-paid taxi counter inside the terminal to avoid negotiating with independent drivers outside."
            },
            {
                "id": "gox_mopa",
                "name": "Manohar International Airport (Mopa / North Goa)",
                "code": "GOX",
                "distance_to_center": "35 km from North Goa beaches (Vagator/Anjuna), 35 km from Panaji",
                "express_train": "Kadamba Transport AC electric luxury express buses to Calangute/Panaji (₹150 - ₹200).",
                "taxi_estimate": "Taxi to North Goa beaches: ₹1,100 - ₹1,500 via GoaMiles.",
                "arrival_tips": "If your hotel is in North Goa (Assagao, Siolim, Anjuna), flying into GOX saves over 1 hour of transit time compared to GOI."
            }
        ],
        "hotels": [
            {
                "id": "taj_fort_aguada",
                "name": "Taj Fort Aguada Resort & Spa",
                "neighborhood": "Sinquerim / Candolim",
                "tier": "Colonial Heritage Luxury • 5-Star",
                "price_night": "₹18,000 - ₹35,000 ($220 - $420)",
                "rating": 4.9,
                "airport_distance": "38 km from Dabolim GOI (55m taxi) | 42 km from Mopa GOX",
                "nearest_transit": "Candolim Beach Road",
                "description": "Goa's first luxury hotel built into the ramparts of a 16th-century Portuguese fortress, with sea-facing cliff villas and lush coconut groves.",
                "tips": "Enjoy sunset high tea on the cliff ramparts with views of the Arabian sea."
            },
            {
                "id": "ahilya_by_the_sea",
                "name": "Ahilya by the Sea",
                "neighborhood": "Nerul / Dolphin Bay",
                "tier": "Secluded Coastal Sanctuary • Boutique",
                "price_night": "₹14,000 - ₹26,000 ($170 - $310)",
                "rating": 4.8,
                "airport_distance": "32 km from GOI (50m taxi) | 38 km from GOX",
                "nearest_transit": "Coco Beach road",
                "description": "Tucked away in quiet Dolphin Bay, with Balinese-style villas surrounded by exotic gardens and two ocean-facing infinity plunge pools.",
                "tips": "Watch fishermen cast their nets and wild dolphins surface directly from the breakfast terrace."
            },
            {
                "id": "botanique_goa",
                "name": "Botanique Goa",
                "neighborhood": "Assagao",
                "tier": "Trendy Heritage Artist Villa • $",
                "price_night": "₹4,500 - ₹8,500 ($55 - $100)",
                "rating": 4.8,
                "airport_distance": "40 km from GOI | 28 km from Mopa GOX (35m taxi)",
                "nearest_transit": "Badem road, Assagao",
                "description": "A stylishly restored Portuguese mansion with an art gallery, pool, and French bistro in Assagao—Goa's hippest village.",
                "tips": "Rent an electric bicycle to explore Assagao's designer cafes, bakeries, and heritage homes."
            }
        ],
        "landmarks": [
            {
                "id": "basilica_bom_jesus",
                "name": "Basilica of Bom Jesus",
                "local_name": "Old Goa Church",
                "category": "UNESCO World Heritage",
                "neighborhood": "Old Goa",
                "description": "16th-century Baroque church holding the mortal remains of St. Francis Xavier, a masterpiece of Jesuit architecture.",
                "coordinates": { "lat": 15.5009, "lng": 73.9116 },
                "tips": ["Visit early morning to avoid the tropical heat; visit Se Cathedral right across the lawn."],
                "tags": ["unesco", "heritage", "church", "history"]
            }
        ],
        "foods": [
            {
                "id": "fish_curry_rice",
                "name": "Goan Fish Curry Thali",
                "local_name": "Xitt Kodi",
                "category": "Coastal Delicacy",
                "price_estimate": "₹180 - ₹350 ($2 - $4)",
                "description": "Fresh catch of Kingfish or Pomfret simmered in coconut milk, dried Kashmiri chilies, coriander, and tangy kokum.",
                "recommended_spots": ["Vinayak Family Restaurant (Assagao)", "Ritz Classic (Panaji)"],
                "dietary": ["Seafood", "Gluten-Free"]
            }
        ],
        "phrases": [
            { "english": "Hello / How are you?", "phrase": "Koshi asa? (Konkani)", "pronunciation": "Koh-shee ah-sah?", "category": "Greetings" },
            { "english": "Thank you", "phrase": "Dev borem korum", "pronunciation": "Dev boh-rem koh-room", "category": "Gratitude" }
        ],
        "quizzes": [
            {
                "id": "q_goa_1",
                "question": "Which unique crimson souring agent gives authentic Goan fish curry its signature tart flavor?",
                "options": ["Lemon juice", "Kokum (dried fruit rind)", "Balsamic vinegar", "Yogurt"],
                "correct_option_index": 1,
                "explanation": "Kokum (the dried rind of Garcinia indica) gives Goan fish curry its distinct deep red hue and sharp tart flavor."
            }
        ]
    },
    "london": {
        "manifest": {
            "package_id": "london_uk_v1",
            "destination_id": "london",
            "name": "London",
            "country": "United Kingdom",
            "version": 1,
            "schema_version": "1.0.0",
            "created_at": "2026-11-19T12:00:00Z",
            "size_bytes": 175000,
            "checksum_sha256": "london_sha256_verified",
            "capabilities": {
                "offline_fts": True,
                "offline_slm_rag": True,
                "offline_maps": True,
                "audio_phrases": False
            }
        },
        "overview": {
            "tagline": "A historic global crossroads of royal heritage, West End theater, and iconic red double-decker buses.",
            "summary": "London, the capital of England and the UK, is a 21st-century city with history stretching back to Roman times. At its centre stand the Houses of Parliament, 'Big Ben' clock tower and Westminster Abbey.",
            "currency": {
                "name": "British Pound",
                "code": "GBP",
                "symbol": "£",
                "tipping_culture": "A 12.5% discretionary service charge is often added to restaurant bills. If not included, 10% to 12% is standard. Tipping at pub counters is uncommon."
            },
            "language": "English",
            "timezone": "GMT (UTC+0)",
            "emergency_numbers": {
                "police": "999 (Emergency) / 101",
                "ambulance": "999",
                "tourist_helpline": "+44-20-7332-1456"
            },
            "cultural_dos_and_donts": {
                "dos": [
                    "Always stand on the RIGHT on London Underground (Tube) escalators—the left is strictly for walking.",
                    "Queue politely in single file at bus stops, ticket counters, and cafes.",
                    "Mind the Gap between the train and the platform when boarding the Tube."
                ],
                "donts": [
                    "Never try to engage in loud conversation in the quiet carriages on commuter trains.",
                    "Do not stand on the left of Tube escalators unless you want commuters calling out 'excuse me!'",
                    "Do not call Big Ben a clock tower; Big Ben is technically the 13.7-ton bell inside the Elizabeth Tower."
                ]
            }
        },
        "airports": [
            {
                "id": "lhr_heathrow",
                "name": "London Heathrow Airport",
                "code": "LHR",
                "distance_to_center": "24 km west of Central London",
                "express_train": "Elizabeth Line direct to Paddington, Tottenham Court Rd, & Liverpool St (35-40 mins, £13.30). Heathrow Express non-stop to Paddington (15 mins, £25.00). Piccadilly Line tube (55 mins, £5.60 off-peak).",
                "taxi_estimate": "Official Black Cab to Central London: £60 - £95 (metered, 45-75 mins depending on traffic).",
                "arrival_tips": "The Elizabeth Line offers the best mix of speed, low cost, and direct central London stops without needing to change trains."
            },
            {
                "id": "lgw_gatwick",
                "name": "London Gatwick Airport",
                "code": "LGW",
                "distance_to_center": "45 km south of Central London",
                "express_train": "Gatwick Express direct to London Victoria (30 mins, £21.80) or Thameslink train to London Bridge, Blackfriars, & St Pancras (35-45 mins, £13.70).",
                "taxi_estimate": "Pre-booked minicab: £70 - £90. Taxis from rank are expensive (£110+).",
                "arrival_tips": "Simply tap your contactless credit card or Apple/Google Pay at the ticket gates for lowest automatic fare."
            }
        ],
        "hotels": [
            {
                "id": "the_hoxton_holborn",
                "name": "The Hoxton, Holborn",
                "neighborhood": "Holborn / Covent Garden",
                "tier": "British Boutique Chic • 4-Star",
                "price_night": "£210 - £360",
                "rating": 4.8,
                "airport_distance": "26 km from LHR (40m via Elizabeth Line to Tottenham Court Rd, then 6m walk)",
                "nearest_transit": "Holborn Tube Station (Central & Piccadilly lines, 2m walk)",
                "description": "Buzzy boutique hotel with vintage leather sofas, Brooklyn-inspired rooms, and walking distance to British Museum, Soho, and Covent Garden.",
                "tips": "Piccadilly Line runs directly from Heathrow terminals to Holborn station with zero train changes."
            },
            {
                "id": "citizenm_tower_london",
                "name": "citizenM Tower of London",
                "neighborhood": "Tower Hill / City of London",
                "tier": "Design Tech Luxury • 4-Star",
                "price_night": "£160 - £260",
                "rating": 4.8,
                "airport_distance": "30 km from LHR (45m via Elizabeth Line to Liverpool St, then Circle Line)",
                "nearest_transit": "Tower Hill Tube Station (Directly underneath the hotel entrance)",
                "description": "Perched right above Tower Hill tube station with front-row panoramic views of the Tower of London and Tower Bridge from the CloudM rooftop bar.",
                "tips": "Step outside the lobby directly into the Roman London wall ruins and Tower of London gates."
            },
            {
                "id": "point_a_paddington",
                "name": "Point A Hotel London Paddington",
                "neighborhood": "Paddington",
                "tier": "Smart Transit Budget • $",
                "price_night": "£85 - £150",
                "rating": 4.6,
                "airport_distance": "24 km from LHR (15m non-stop on Heathrow Express into Paddington)",
                "nearest_transit": "Paddington Station (Bakerloo, Circle, District, Elizabeth lines, 4m walk)",
                "description": "Clean, soundproofed compact micro-rooms with mood lighting and comfortable Hypnos beds in a superb airport transit location.",
                "tips": "Best budget base if flying in and out of Heathrow Airport."
            },
            {
                "id": "sofitel_heathrow_t5",
                "name": "Sofitel London Heathrow",
                "neighborhood": "Heathrow Terminal 5",
                "tier": "Airport Luxury Terminal Hotel • 5-Star",
                "price_night": "£190 - £310",
                "rating": 4.8,
                "airport_distance": "0 km (Direct covered walkway to Heathrow Terminal 5 departures)",
                "nearest_transit": "Heathrow Terminal 5 station (Elizabeth Line & Heathrow Express)",
                "description": "Directly connected to Terminal 5. Award-winning French luxury spa, soundproof rooms with thick blackout curtains, and upscale dining.",
                "tips": "Step off a transatlantic flight and be in a hot hydrotherapy pool in 15 minutes."
            }
        ],
        "landmarks": [
            {
                "id": "big_ben",
                "name": "Big Ben & Palace of Westminster",
                "local_name": "Elizabeth Tower",
                "category": "Historic Parliamentary Landmark",
                "neighborhood": "Westminster",
                "description": "The Elizabeth Tower houses the famous Great Clock and Big Ben bell, overlooking the River Thames alongside the UK Houses of Parliament.",
                "coordinates": { "lat": 51.5007, "lng": -0.1246 },
                "tips": ["Best photography angle is from across Westminster Bridge or the South Bank path."],
                "tags": ["parliament", "iconic", "clock", "thames"]
            }
        ],
        "foods": [
            {
                "id": "fish_and_chips",
                "name": "Traditional Fish and Chips",
                "local_name": "Chippy Fish & Chips",
                "category": "British Classic",
                "price_estimate": "£9 - £16",
                "description": "Crisp beer-battered cod or haddock served with thick-cut chips, tartar sauce, mushy peas, and malt vinegar.",
                "recommended_spots": ["Poppies Fish & Chips (Spitalfields)", "The Golden Hind (Marylebone)"],
                "dietary": ["Pescatarian"]
            }
        ],
        "phrases": [
            { "english": "Thank you / goodbye", "phrase": "Cheers", "pronunciation": "Used casually for thanks, parting, or toast", "category": "British Slang" }
        ],
        "quizzes": [
            {
                "id": "q_london_1",
                "question": "What is the cardinal rule when riding escalators on the London Underground (The Tube)?",
                "options": ["Stand on the left", "Stand on the right, walk on the left", "Sit down on steps", "Keep walking at all times"],
                "correct_option_index": 1,
                "explanation": "On the Tube, everyone must stand on the RIGHT so rushing commuters can pass on the left."
            }
        ]
    }
}

def main():
    print("==================================================")
    print("SkyMate Global Package Compiler (with Hotels & Airports)")
    print("==================================================")

    # 1. Compile generated packages
    for dest_id, data in PACKAGES_DATA.items():
        dest_dir = PACKAGES_DIR / dest_id
        dest_dir.mkdir(parents=True, exist_ok=True)

        json_file = dest_dir / f"{data['manifest']['package_id']}.json"
        sqlite_file = dest_dir / f"{data['manifest']['package_id']}.sqlite"

        # Preserve reviewed additions in an existing package when regenerating
        # its base data, while allowing the canonical generator to refresh any
        # records that it already owns.
        if json_file.exists():
            with open(json_file, "r", encoding="utf-8") as existing_file:
                existing_data = json.load(existing_file)
            old_version = existing_data.get("manifest", {}).get("version", 1)
            data["manifest"]["version"] = max(
                data["manifest"].get("version", 1), old_version
            )
            for collection in ("landmarks", "foods"):
                generated_items = data.setdefault(collection, [])
                generated_by_id = {
                    item.get("id"): item for item in generated_items
                }
                for existing_item in existing_data.get(collection, []):
                    generated_item = generated_by_id.get(existing_item.get("id"))
                    if generated_item is None:
                        generated_items.append(existing_item)
                    elif existing_item.get("image_asset"):
                        generated_item.setdefault(
                            "image_asset", existing_item["image_asset"]
                        )

        with open(json_file, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
        print(f"[OK] Generated {json_file.name}")

        compile_package_to_sqlite(json_file, sqlite_file)
        size_kb = sqlite_file.stat().st_size / 1024
        print(f"[OK] Compiled {sqlite_file.name} ({size_kb:.1f} KB SQLite with FTS5)")

    # 2. Re-compile Tokyo and Paris packages
    for dest_id in ["tokyo", "paris"]:
        dest_dir = PACKAGES_DIR / dest_id
        for json_file in dest_dir.glob("*_v*.json"):
            sqlite_file = dest_dir / f"{json_file.stem}.sqlite"
            compile_package_to_sqlite(json_file, sqlite_file)
            size_kb = sqlite_file.stat().st_size / 1024
            print(f"[OK] Re-compiled {sqlite_file.name} ({size_kb:.1f} KB SQLite with Hotels & Airports)")

    # Apply the canonical schema, enrich each pack, recalculate its SQLite
    # artifact checksum, and copy identical bundles into the mobile app assets.
    subprocess.run(
        [sys.executable, str(BASE_DIR / "backend" / "scripts" / "enrich_destination_guides.py")],
        check=True,
    )

    print("\nAll 8 global destination packages compiled with Hotels & Airport Logistics successfully!")

if __name__ == "__main__":
    main()
