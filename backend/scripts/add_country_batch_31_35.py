"""Create five country-wide offline guide packages using the shared schema."""
import hashlib
import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from backend.app.services.package_compiler import compile_package_to_sqlite

TODAY = date.today().isoformat()

# Each place record is id, name, region, description, visitor tip.
# Each food record is id, name, description, where to try, dietary note.
COUNTRIES = {
    "china": {
        "name": "China", "iso": "cn", "lang": "Mandarin Chinese",
        "currency": ("Renminbi (yuan)", "CNY", "¥"), "timezone": "China Standard Time (UTC+8).",
        "emergency": {"police": "110", "ambulance": "120", "fire": "119"},
        "tour": "https://www.travelchina.org.cn/en", "places": [
            ("great_wall", "The Great Wall", "Northern China", "A vast system of defensive walls built and rebuilt across different dynasties and landscapes.", "Choose a managed section, stay on marked routes, and check access before traveling."),
            ("forbidden_city", "The Forbidden City", "Beijing", "The former imperial palace at the center of Beijing, now home to the Palace Museum.", "Reserve admission in advance and allow several hours for the extensive grounds."),
            ("terracotta_army", "Mausoleum of the First Qin Emperor", "Xi’an, Shaanxi", "The mausoleum landscape includes the life-size terracotta army discovered in burial pits.", "The museum halls are busy; follow barriers and do not touch artifacts."),
            ("summer_palace", "The Summer Palace", "Beijing", "A large lakeside imperial garden with pavilions, bridges and a long covered corridor.", "The grounds are extensive; check which gates and boat services are open."),
            ("temple_heaven", "Temple of Heaven", "Beijing", "A ceremonial complex where Ming and Qing emperors performed rites for good harvests.", "Visit early to see local park life while keeping paths clear."),
            ("west_lake", "West Lake Cultural Landscape", "Hangzhou, Zhejiang", "A lakeside landscape celebrated in Chinese painting, poetry, temples and gardens.", "Allow time for walking or boat routes; services vary by season."),
            ("wulingyuan", "Wulingyuan Scenic Area", "Hunan", "A protected landscape of sandstone pillars, ravines and forested trails.", "Use official park entrances and check weather, queues and trail conditions."),
            ("chengdu_panda", "Chengdu Panda Base", "Chengdu, Sichuan", "A conservation and research center focused on giant pandas and other native wildlife.", "Visit in cooler morning hours and follow animal-welfare rules."),
            ("mogao_caves", "Mogao Caves", "Dunhuang, Gansu", "Buddhist cave temples with murals and sculpture along the historic Silk Road.", "Access is managed to protect fragile art; book through official channels."),
            ("potala_palace", "Potala Palace", "Lhasa, Tibet", "A landmark palace complex associated with Tibetan history and religious life.", "Permits and access rules may apply; check local guidance before traveling."),
        ], "foods": [
            ("peking_duck", "Peking duck", "Roast duck traditionally served with thin pancakes, scallions and sauce.", "Beijing restaurants; reserve at busy times.", "Contains poultry and wheat; sauces may contain soy."),
            ("jiaozi", "Jiaozi dumplings", "Dumplings with varied meat or vegetable fillings, boiled, steamed or pan-fried.", "Regional dumpling shops and local restaurants.", "Wheat dough is common; fillings vary."),
            ("hot_pot", "Hot pot", "Ingredients are cooked at the table in broth; styles vary widely by region.", "Hot-pot restaurants nationwide.", "Broths may contain meat, seafood, soy and chili; ask about shared pots."),
            ("mapo_tofu", "Mapo tofu", "Tofu in a savory, often numbing-spicy sauce associated with Sichuan cuisine.", "Sichuan restaurants.", "Often spicy; may contain meat, soy and broad-bean paste."),
            ("xiaolongbao", "Xiaolongbao", "Delicate steamed dumplings filled with meat and hot broth.", "Shanghai-style dumpling restaurants.", "Contains wheat and commonly pork; broth is hot inside."),
            ("congee", "Congee", "Soft rice porridge served plain or with varied savory toppings.", "Breakfast shops and local restaurants.", "Toppings vary; ask about broth and allergens."),
            ("jianbing", "Jianbing", "A griddled savory crepe folded around egg, sauces and crunchy fillings.", "Breakfast street stalls.", "May contain wheat, egg, soy and chili."),
            ("moon_cake", "Mooncake", "A rich pastry with regional fillings, traditionally shared at Mid-Autumn Festival.", "Bakeries, especially around the festival season.", "Fillings may include nuts, egg yolk or seeds."),
        ],
        "phrases": [
            ("Hello", "你好", "nǐ hǎo"), ("Good morning", "早上好", "zǎo shang hǎo"),
            ("Thank you", "谢谢", "xiè xie"), ("Please", "请", "qǐng"),
            ("Excuse me / sorry", "不好意思", "bù hǎo yì si"),
            ("How much is this?", "这个多少钱？", "zhè ge duō shǎo qián"),
            ("Where is the restroom?", "洗手间在哪里？", "xǐ shǒu jiān zài nǎ lǐ"),
            ("Water, please", "请给我水", "qǐng gěi wǒ shuǐ"),
            ("Not spicy, please", "请不要辣", "qǐng bú yào là"),
            ("I have a food allergy", "我对这种食物过敏", "wǒ duì zhè zhǒng shí wù guò mǐn"),
            ("Can you help me?", "可以帮我吗？", "kě yǐ bāng wǒ ma"),
            ("Please give me this", "请给我这个", "qǐng gěi wǒ zhè ge"),
        ],
        "bases": ["Beijing", "Shanghai", "Chengdu"], "airports": [("Beijing Capital International Airport", "PEK"), ("Shanghai Pudong International Airport", "PVG")],
        "customs": ["Use both hands when offering or receiving a business card or gift.", "Queue patiently and follow instructions at busy stations and attractions.", "Ask before photographing people, ceremonies or private property."],
    },
    "indonesia": {
        "name": "Indonesia", "iso": "id", "lang": "Indonesian",
        "currency": ("Indonesian rupiah", "IDR", "Rp"), "timezone": "Several time zones across the archipelago; check local time for each island.",
        "emergency": {"police": "110", "ambulance": "119", "emergency": "112 where available; coverage varies"},
        "tour": "https://www.indonesia.travel/", "places": [
            ("borobudur", "Borobudur Temple", "Central Java", "A 9th-century Buddhist monument near Magelang, built in terraces and decorated with relief panels and stupas.", "Arrive early, follow site rules and check current visitor arrangements."),
            ("prambanan", "Prambanan Temple Compounds", "Yogyakarta region", "A large Hindu temple complex with tall shrines dedicated to Shiva, Vishnu and Brahma.", "Allow time for the wider compound and check performance schedules."),
            ("komodo", "Komodo National Park", "East Nusa Tenggara", "A protected island and marine landscape known for Komodo dragons, reefs and dry hills.", "Visit with authorized operators, keep distance from wildlife and follow ranger guidance."),
            ("bromo", "Mount Bromo", "East Java", "An active volcano within the Tengger caldera, surrounded by a broad volcanic sand plain.", "Check volcanic advisories and use designated routes."),
            ("raja_ampat", "Raja Ampat", "Southwest Papua", "An island group celebrated for coral reefs, clear water and high marine biodiversity.", "Plan boats and permits in advance; protect reefs and respect community rules."),
            ("lake_toba", "Lake Toba", "North Sumatra", "A vast volcanic lake with Samosir Island at its center and Batak cultural sites nearby.", "Allow extra travel time between lakeside towns and confirm ferry timetables."),
            ("tana_toraja", "Tana Toraja", "South Sulawesi", "A highland region known for tongkonan houses, carved facades and distinctive traditions.", "Ask permission before photographing ceremonies or homes."),
            ("kota_tua", "Kota Tua Jakarta", "Jakarta", "A historic quarter around Fatahillah Square with museums and Dutch-era civic buildings.", "Visit during daylight and check museum opening days."),
            ("ubud", "Ubud", "Bali", "A Balinese town known for arts, temples, rice terraces and forested river valleys.", "Use marked paths and avoid entering private fields."),
            ("wakatobi", "Wakatobi National Park", "Southeast Sulawesi", "A remote marine park of islands and reefs in the Coral Triangle.", "Arrange transport with local operators and follow marine-park rules."),
        ], "foods": [
            ("nasi_goreng", "Nasi goreng", "Seasoned fried rice commonly made with kecap manis, aromatics and egg; toppings vary.", "Warungs and restaurants nationwide.", "Often contains egg and soy; may include shrimp paste."),
            ("rendang", "Rendang", "A Minangkabau dish of meat simmered with coconut milk and spices until deeply flavored.", "Padang restaurants; regional recipes vary.", "Usually meat-based; ask about coconut, allergens and heat."),
            ("sate", "Sate / satay", "Marinated skewers grilled over charcoal and served with regionally varied sauces.", "Street stalls and regional eateries.", "Sauces may contain peanuts; confirm before ordering."),
            ("gado_gado", "Gado-gado", "Blanched vegetables, tofu and egg served with a peanut dressing.", "Food stalls and Indonesian restaurants.", "Contains peanuts and often egg; ask about shrimp paste."),
            ("soto", "Soto", "A family of aromatic soups whose broth and toppings vary by island.", "Local markets and neighborhood food shops.", "Broths may contain meat, egg or fried toppings."),
            ("pempek", "Pempek", "South Sumatran fish cakes commonly served with a tangy dark cuko sauce.", "Palembang eateries and Indonesian restaurants.", "Contains fish; sauces and recipes vary."),
            ("martabak", "Martabak", "A popular savory or sweet griddled stuffed pancake with regional versions.", "Evening street-food stalls.", "May contain egg, dairy, nuts or meat; ask the vendor."),
            ("sate_lilit", "Sate lilit", "Balinese minced seafood or meat wrapped around lemongrass or bamboo skewers.", "Balinese warungs and markets.", "Ingredients vary; may contain fish, coconut and chili."),
        ],
        "phrases": [
            ("Good morning", "Selamat pagi", "suh-LAH-maht PAH-gee"), ("Hello", "Halo", "HAH-loh"),
            ("Thank you", "Terima kasih", "tuh-REE-mah KAH-see"), ("Please / help", "Tolong", "TOH-long"),
            ("Excuse me", "Permisi", "per-MEE-see"), ("I am sorry", "Maaf", "mah-AHF"),
            ("How much is this?", "Berapa harganya?", "buh-RAH-pah har-GAH-nyah"),
            ("Where is the toilet?", "Toilet di mana?", "TOY-let dee MAH-nah"),
            ("Water, please", "Air, tolong", "AH-eer TOH-long"), ("Not spicy, please", "Tidak pedas, ya", "TEE-dahk puh-DAHS yah"),
            ("I have a food allergy", "Saya punya alergi makanan", "SAH-yah POO-nyah ah-LER-gee mah-KAH-nan"),
            ("Can you help me?", "Bisa bantu saya?", "BEE-sah BAHN-too SAH-yah"),
        ],
        "bases": ["Jakarta", "Yogyakarta", "Bali"], "airports": [("Soekarno-Hatta International Airport", "CGK"), ("I Gusti Ngurah Rai International Airport", "DPS")],
        "customs": ["Use the right hand when giving or receiving food and money.", "Dress modestly at temples and follow local clothing rules.", "Never touch, feed or approach wild animals without an authorized guide."],
    },
    "japan": {
        "name": "Japan", "iso": "jp", "lang": "Japanese",
        "currency": ("Japanese yen", "JPY", "¥"), "timezone": "Japan Standard Time (UTC+9).",
        "emergency": {"police": "110", "ambulance/fire": "119"},
        "tour": "https://www.japan.travel/en/", "places": [
            ("fuji", "Mount Fuji", "Yamanashi and Shizuoka", "Japan’s iconic stratovolcano is revered in art and religion and surrounded by the Fuji Five Lakes.", "Climbing seasons and trail access are seasonal; check official notices."),
            ("kyoto", "Historic Monuments of Ancient Kyoto", "Kyoto", "Temples, shrines and gardens spanning centuries of Japanese architecture and landscape design.", "Plan by neighborhood and observe quiet rules at active temples."),
            ("hiroshima", "Hiroshima Peace Memorial Park", "Hiroshima", "A memorial landscape and museum documenting the atomic bombing and its human consequences.", "Set aside time for the museum and approach the memorial respectfully."),
            ("nara", "Historic Monuments of Ancient Nara", "Nara", "A former capital with major Buddhist temples, shrine precincts and cultural collections.", "Wild deer roam freely; do not feed them anything other than approved crackers."),
            ("himeji", "Himeji Castle", "Hyogo", "A remarkably preserved hilltop castle with white-plastered defenses and layered gates.", "Wear socks for interior routes and check entry arrangements."),
            ("miyajima", "Itsukushima Shrine", "Hiroshima Prefecture", "A Shinto shrine on Miyajima with a celebrated offshore torii gate and tidal setting.", "Check tide times and ferry schedules before planning photographs."),
            ("kanazawa", "Kenrokuen Garden", "Ishikawa", "A historic garden designed around water, bridges, seasonal plantings and teahouses.", "Seasonal scenery changes; use marked paths and respect quiet areas."),
            ("shirakawago", "Shirakawa-go and Gokayama", "Gifu and Toyama", "Mountain villages known for steep thatched gassho-style houses and winter scenery.", "Many houses are privately owned; ask before photographing residents."),
            ("shurijo", "Shurijo Castle", "Okinawa", "A reconstructed royal castle associated with the former Ryukyu Kingdom and Okinawan history.", "Check restoration-area access and current opening information."),
            ("tokyo_museum", "Tokyo National Museum", "Tokyo", "A major museum with Japanese and Asian art and archaeological collections.", "Check exhibition schedules; popular displays may use timed entry."),
        ], "foods": [
            ("sushi", "Sushi", "Seasoned rice paired with seafood, vegetables or egg; regional styles differ.", "Sushi counters, markets and restaurants.", "May contain raw fish, shellfish, soy and sesame; ask about allergens."),
            ("ramen", "Ramen", "Wheat noodles in broths ranging from shoyu and miso to tonkotsu.", "Ramen shops nationwide.", "Broth may contain pork, fish, egg or soy; ask about ingredients."),
            ("tempura", "Tempura", "Seafood or vegetables in a light batter, usually served with dipping sauce.", "Tempura shops and set-meal restaurants.", "Often contains wheat and may use shared frying oil."),
            ("okonomiyaki", "Okonomiyaki", "A griddled savory pancake with regional Osaka and Hiroshima styles.", "Okonomiyaki restaurants.", "Often contains wheat, egg, seafood and sauces."),
            ("soba", "Soba", "Buckwheat noodles served chilled with dip or in hot broth.", "Soba shops.", "May include wheat and shared cooking water; confirm ingredients."),
            ("yakitori", "Yakitori", "Chicken pieces grilled over charcoal and seasoned with tare or salt.", "Yakitori counters and izakaya.", "Usually meat-based; sauces may contain soy and wheat."),
            ("onigiri", "Onigiri", "Hand-shaped rice parcels with varied fillings and a nori wrapper.", "Convenience stores and specialty shops.", "Fillings vary and can include fish, egg or allergens."),
            ("wagashi", "Wagashi", "Seasonal Japanese confections often served with tea.", "Tea houses and confectionery shops.", "Ingredients vary; bean paste, rice, nuts or dairy may be present."),
        ],
        "phrases": [
            ("Hello", "こんにちは", "kon-nee-chee-wah"), ("Good morning", "おはようございます", "oh-hah-yoh goh-zah-ee-mahs"),
            ("Thank you", "ありがとうございます", "ah-ree-gah-toh goh-zah-ee-mahs"), ("Excuse me / sorry", "すみません", "soo-mee-mah-sen"),
            ("Please", "お願いします", "oh-neh-guy-shee-mahs"), ("Where is the station?", "駅はどこですか？", "eh-kee wah doh-koh dess kah"),
            ("How much is this?", "これはいくらですか？", "koh-reh wah ee-koo-rah dess kah"), ("This one, please", "これをください", "koh-reh oh koo-dah-sigh"),
            ("Water, please", "水をお願いします", "mee-zoo oh oh-neh-guy-shee-mahs"), ("Where is the restroom?", "トイレはどこですか？", "toy-reh wah doh-koh dess kah"),
            ("I have a food allergy", "食物アレルギーがあります", "shoh-koo-moot-soo ah-reh-roo-gee gah ah-ree-mahs"),
            ("Please help me", "助けてください", "tah-soo-keh-teh koo-dah-sigh"),
        ],
        "bases": ["Tokyo", "Kyoto", "Osaka"], "airports": [("Tokyo Haneda Airport", "HND"), ("Narita International Airport", "NRT")],
        "customs": ["Keep voices low on public transport and take phone calls off the train.", "Queue where marked and let passengers leave before boarding.", "Carry trash until you find a bin; public bins can be limited."],
    },
    "south_korea": {
        "name": "South Korea", "iso": "kr", "lang": "Korean",
        "currency": ("South Korean won", "KRW", "₩"), "timezone": "Korea Standard Time (UTC+9).",
        "emergency": {"police": "112", "fire/ambulance": "119", "tourism helpline": "1330"},
        "tour": "https://english.visitkorea.or.kr/", "places": [
            ("gyeongbokgung", "Gyeongbokgung Palace", "Seoul", "The largest of Seoul’s five grand palaces, originally built in the Joseon period.", "Check opening days and ceremony times; the palace grounds are extensive."),
            ("changdeokgung", "Changdeokgung Palace Complex", "Seoul", "A palace complex known for architecture designed to sit within its wooded landscape.", "Secret Garden visits use timed admission; reserve where possible."),
            ("busan", "Busan", "Busan", "A major port city with beaches, markets, temples and hillside neighborhoods.", "Allow travel time across the city and check seasonal beach conditions."),
            ("jeju", "Jeju Volcanic Island and Lava Tubes", "Jeju Island", "A volcanic island with lava tubes, Hallasan and distinctive coastal scenery.", "Weather can disrupt ferries and flights; check transport before leaving."),
            ("gyeongju", "Gyeongju Historic Areas", "North Gyeongsang", "An archaeological landscape of Silla-era tombs, temples and observatory remains.", "Sites are spread across the city; plan transit between clusters."),
            ("seoraksan", "Seoraksan National Park", "Gangwon", "A rugged mountain park with granite peaks, forest trails and seasonal foliage.", "Trail access depends on weather; check park notices and carry water."),
            ("suwon", "Hwaseong Fortress", "Suwon", "An 18th-century city wall with gates, watchtowers and a palace complex.", "Use the walking route map and check event schedules."),
            ("hahoe", "Hahoe Folk Village", "Andong", "A historic riverside village preserving traditional houses and mask-dance heritage.", "Respect residents’ privacy in lived-in areas."),
            ("jeonju", "Jeonju Hanok Village", "Jeonju", "A neighborhood of traditional houses, craft shops and regional food culture.", "It is a residential area; keep noise low and avoid private courtyards."),
            ("jongmyo", "Jongmyo Shrine", "Seoul", "A royal ancestral shrine associated with Joseon ritual music and ceremonies.", "Guided visits and ceremony access may be scheduled; verify ahead."),
        ], "foods": [
            ("kimchi", "Kimchi", "A family of salted and fermented vegetables, often seasoned with chili and garlic.", "Banchan side dishes and markets.", "Some recipes contain fish sauce or shellfish."),
            ("bibimbap", "Bibimbap", "Rice topped with seasoned vegetables, egg and optional meat, often mixed with gochujang.", "Restaurants and market food stalls.", "May contain egg, sesame, soy and chili paste."),
            ("bulgogi", "Bulgogi", "Thinly sliced marinated beef grilled or pan-cooked with a sweet-savory sauce.", "Korean barbecue restaurants.", "Common marinades contain soy and sesame."),
            ("tteokbokki", "Tteokbokki", "Chewy rice cakes simmered in a spicy-sweet sauce, sometimes with fish cakes.", "Market and street-food stalls.", "Often spicy and may contain fish, soy or wheat."),
            ("gimbap", "Gimbap", "Seasoned rice and fillings rolled in seaweed; fillings vary by shop.", "Snack shops and markets.", "May include egg, fish cake, meat or sesame."),
            ("japchae", "Japchae", "Stir-fried sweet-potato noodles with vegetables and often beef.", "Korean restaurants and celebrations.", "Often contains soy and sesame; check for meat."),
            ("samgyeopsal", "Samgyeopsal", "Pork belly cooked at the table and wrapped in lettuce with side dishes.", "Korean barbecue restaurants.", "Pork-based; shared grills may create cross-contact."),
            ("hotteok", "Hotteok", "A griddled pancake commonly filled with brown sugar, nuts and cinnamon.", "Street-food stalls and markets.", "May contain wheat and nuts; fillings vary."),
        ],
        "phrases": [
            ("Hello", "안녕하세요", "an-nyeong-ha-se-yo"), ("Thank you", "감사합니다", "kam-sa-ham-ni-da"),
            ("Please", "주세요", "ju-se-yo"), ("Excuse me", "실례합니다", "sil-lye-ham-ni-da"), ("I am sorry", "미안합니다", "mi-an-ham-ni-da"),
            ("How much is it?", "얼마예요?", "eol-ma-ye-yo"), ("Where is the restroom?", "화장실이 어디예요?", "hwa-jang-sil-i eo-di-ye-yo"),
            ("Water, please", "물 주세요", "mul ju-se-yo"), ("Not spicy, please", "맵지 않게 해 주세요", "maep-ji an-ke hae ju-se-yo"),
            ("This one, please", "이거 주세요", "i-geo ju-se-yo"), ("I have a food allergy", "음식 알레르기가 있어요", "eum-sik al-le-reu-gi-ga i-sseo-yo"),
            ("Please help me", "도와주세요", "do-wa-ju-se-yo"),
        ],
        "bases": ["Seoul", "Busan", "Jeju"], "airports": [("Incheon International Airport", "ICN"), ("Gimpo International Airport", "GMP")],
        "customs": ["Remove shoes where signs or hosts request it.", "Use both hands when giving or receiving something from an older person.", "Keep voices low on public transport and follow queue markings."],
    },
    "singapore": {
        "name": "Singapore", "iso": "sg", "lang": "English, Mandarin, Malay and Tamil (official languages)",
        "currency": ("Singapore dollar", "SGD", "S$"), "timezone": "Singapore Standard Time (UTC+8).",
        "emergency": {"police": "999", "ambulance/fire": "995"},
        "tour": "https://www.visitsingapore.com/", "places": [
            ("gardens_bay", "Gardens by the Bay", "Marina Bay", "A waterfront horticultural attraction with conservatories, Supertrees and outdoor gardens.", "Some conservatories require tickets; check show and opening schedules."),
            ("botanic_gardens", "Singapore Botanic Gardens", "Tanglin", "A tropical garden with lakes, plant collections and a National Orchid Garden.", "Use shade and water on hot days; check admission for paid attractions."),
            ("marina_bay", "Marina Bay", "Downtown Core", "A modern waterfront precinct with skyline walks, cultural venues and civic spaces.", "Evening events affect crowds; follow promenade access signs."),
            ("chinatown", "Chinatown", "Outram", "A historic district with temples, conserved shophouses, markets and food centers.", "Visit religious sites respectfully and keep clear of worship areas."),
            ("little_india", "Little India", "Rochor", "A lively district of temples, shops, street art and South Asian food traditions.", "Explore on foot and be considerate in crowded residential streets."),
            ("kampong_gelam", "Kampong Gelam", "Rochor", "A Malay-Muslim heritage quarter centered on Sultan Mosque and historic streets.", "Dress respectfully when visiting places of worship."),
            ("sentosa", "Sentosa Island", "Southern Islands", "An island destination with beaches, attractions, walking routes and coastal views.", "Check attraction hours and transport links before crossing."),
            ("macritchie", "MacRitchie Reservoir", "Central Catchment", "A forested reservoir park with walking trails and a treetop walkway.", "Heat and rain can be intense; follow trail closures and wildlife guidance."),
            ("national_gallery", "National Gallery Singapore", "Civic District", "A museum in former civic buildings presenting Singaporean and Southeast Asian art.", "Check exhibitions and entry schedules before visiting."),
            ("merlion", "Merlion Park", "Marina Bay", "A waterfront viewpoint featuring Singapore’s symbolic Merlion statue.", "The area can be crowded; keep public paths clear."),
        ], "foods": [
            ("chicken_rice", "Hainanese chicken rice", "Poached or roasted chicken with fragrant rice, sauces and soup.", "Hawker centers and restaurants.", "Contains poultry; sauces may include chili, soy or sesame."),
            ("chili_crab", "Chilli crab", "Crab served in a savory, sweet and spicy sauce, often with fried mantou.", "Seafood restaurants; check pricing by weight before ordering.", "Contains shellfish and often chili."),
            ("laksa", "Laksa", "A spiced noodle soup with regional variations, often featuring coconut broth and seafood.", "Hawker centers and neighborhood shops.", "May contain shellfish, fish, peanuts or coconut."),
            ("satay", "Satay", "Grilled meat skewers served with peanut sauce, cucumber and rice cakes.", "Hawker centers and satay streets.", "Peanut sauce is standard; ask about cross-contact."),
            ("kaya_toast", "Kaya toast", "Toast with coconut-egg jam and butter, often paired with soft-boiled eggs and coffee.", "Kopitiam coffee shops.", "Contains gluten, dairy and egg."),
            ("char_kway_teow", "Char kway teow", "Flat rice noodles stir-fried with egg, soy and variable seafood or meat.", "Hawker centers.", "Often contains shellfish, egg, soy and pork."),
            ("roti_prata", "Roti prata", "Flaky griddled flatbread served plain or with curry.", "Indian-Muslim eateries and hawker centers.", "Contains wheat; curry ingredients vary."),
            ("ice_kachang", "Ice kachang", "Shaved ice with sweet beans, jellies, syrup and varied toppings.", "Dessert stalls and hawker centers.", "Toppings vary and may contain dairy or nuts."),
        ],
        "phrases": [
            ("kopi", "Coffee with condensed milk", "Kopi", "KOH-pee"), ("kopi_o", "Black coffee with sugar", "Kopi O", "KOH-pee oh"),
            ("kopi_c", "Coffee with evaporated milk and sugar", "Kopi C", "KOH-pee see"),
            ("teh", "Tea with condensed milk", "Teh", "tay"), ("makan", "Eat / meal", "Makan", "MAH-kan"),
            ("shiok", "Delicious / satisfying", "Shiok", "shee-OHK"), ("dabao", "Take away / pack this", "Dabao", "dah-BAOW"),
            ("chope", "Reserve a seat", "Chope", "chohp"), ("hawker", "Where is the nearest hawker centre?", "Where is the nearest hawker centre?", "local English"),
            ("less_sugar", "Less sugar, please", "Less sugar, please", "local English"), ("no_chili", "No chili, please", "No chili, please", "local English"),
            ("thank_you", "Thank you", "Thank you", "local English"),
        ],
        "bases": ["Marina Bay", "Chinatown", "Orchard Road"], "airports": [("Singapore Changi Airport", "SIN"), ("Seletar Airport", "XSP")],
        "customs": ["Queue patiently and keep walkways clear in crowded public places.", "Follow signs and posted rules in public transport and parks.", "Ask before photographing people or religious ceremonies."],
    },
}

def make_phrases(rows):
    out=[]
    for i, row in enumerate(rows):
        if len(row)==4: english, translated, phonetic, category = row
        else:
            english, translated, phonetic = row
            category = "Travel basics"
        out.append({"id":f"phrase_{i+1:02d}","category":category,"english":english,"translated":translated,"phonetic":phonetic,"context_tip":"Use a polite tone; point to the text if pronunciation is difficult."})
    return out

def write_country(slug, c):
    folder=ROOT/'shared/packages'/slug; folder.mkdir(parents=True,exist_ok=True)
    code=c['iso']; name=c['name']; package_id=f"{slug}_{code}_v1"
    landmarks=[]
    for i,(ident,title,area,desc,tip) in enumerate(c['places']):
        landmarks.append({"id":ident,"name":title,"category":"Cultural and natural destination","neighborhood":area,"description":desc,"tips":[tip,"Opening times, permits and access can change; verify with the official local operator."],"tags":[name,area,"travel"],"source_id":"tourism" if i not in (0,1,2,3,4,5,6,8,9) else "unesco"})
    foods=[]
    for ident,title,desc,where,diet in c['foods']:
        foods.append({"id":ident,"name":title,"category":"Local food","description":desc,"where_to_try":where,"dietary_notes":diet,"source_id":"tourism"})
    questions=[]
    for i, place in enumerate(landmarks[:12]):
        distractors=[landmarks[(i+j+1)%len(landmarks)]['name'] for j in range(1,4)]
        correct=i%4
        options=distractors[:]
        options.insert(correct,place['name'])
        questions.append({"id":f"{code}_q{i+1:02d}","question":f"Which destination matches this guide note: {place['description']}","options":options,"correct_index":correct,"explanation":f"{place['name']}: {place['description']}"})
    currency=c['currency']
    pack={"manifest":{"package_id":package_id,"destination_id":slug,"name":name,"country":name,"region":None,"coverage_scope":"country","version":1,"schema_version":"1.0.0","created_at":TODAY+"T00:00:00Z","size_bytes":1,"checksum_sha256":"0"*64,"checksum_file":package_id+".sqlite","capabilities":{"offline_fts":True,"offline_maps":True,"audio_phrases":False}},
      "overview":{"tagline":f"Explore {name} beyond one city, with a country-wide offline guide.","summary":f"A practical country guide to major places, regional food, useful language and cultural context across {name}.","currency":{"name":currency[0],"code":currency[1],"symbol":currency[2],"tipping_culture":"Practices vary by service and region; check the bill and ask locally rather than assume a fixed percentage."},"language":c['lang'],"timezone":c['timezone'],"emergency_numbers":c['emergency'],"cultural_dos_and_donts":{"dos":c['customs'],"donts":["Do not assume one city represents the whole country.","Do not enter sacred or private areas without permission.","Do not rely on old opening or transport schedules; confirm locally."]}},
      "landmarks":landmarks,"foods":foods,"phrases":make_phrases(c['phrases']),
      "quizzes":[{"id":slug+"_country_quiz_v1","title":name+" Travel and Culture Quiz","difficulty":"easy","questions":questions}],
      "facts":[{"id":f"fact_{i+1:02d}","topic":"Places","fact":f"{x['name']} is in {x['neighborhood']}: {x['description']}"} for i,x in enumerate(landmarks[:8])],
      "hotels":[{"id":"stay_"+re.sub(r'[^a-z0-9]+','_',base.lower()).strip('_'),"name":"Suggested base area: "+base,"neighborhood":base,"tier":"Stay-area suggestion, not a hotel listing","price_night":"Rates and availability vary by property; check providers directly.","description":f"Use {base} as one possible base for exploring this region; compare location, transport and current reviews.","tips":"Confirm accessibility, cancellation terms and the exact location before booking."} for base in c['bases']],
      "airports":[{"id":"airport_"+code.lower()+str(i+1),"name":a,"code":ac,"distance_to_center":"Journey time and distance depend on the destination city and route.","express_train":"Check current official airport and transit information for available connections.","taxi_estimate":"Use official airport taxi or licensed ride-hailing information; fares change.","arrival_tips":"Confirm the correct terminal and current transport options using the airport’s official site."} for i,(a,ac) in enumerate(c['airports'])],
      "content_sources":[{"id":"tourism","title":name+" official tourism guide","publisher":"National or official tourism authority","url":c['tour'],"checked_on":TODAY},{"id":"unesco","title":name+" World Heritage sites","publisher":"UNESCO World Heritage Centre","url":f"https://whc.unesco.org/en/statesparties/{code}","checked_on":TODAY}]}
    source=folder/(package_id+'.json'); source.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    db=folder/(package_id+'.sqlite'); compile_package_to_sqlite(source,db)
    pack['manifest']['size_bytes']=db.stat().st_size; pack['manifest']['checksum_sha256']=hashlib.sha256(db.read_bytes()).hexdigest()
    source.write_text(json.dumps(pack,ensure_ascii=False,indent=2)+'\n',encoding='utf-8',newline='\n')
    print(name, 'places',len(landmarks),'foods',len(foods),'phrases',len(pack['phrases']),'quiz',len(questions))

if __name__=='__main__':
    for slug, config in COUNTRIES.items(): write_country(slug,config)
