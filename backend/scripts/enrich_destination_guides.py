"""Bring all bundled destination packs up to a consistent mobile-guide depth."""
import hashlib
import json
import re
import sqlite3
import shutil
import sys
from pathlib import Path

PACKAGES = Path(__file__).resolve().parents[2] / "shared" / "packages"

# english, translation, pronunciation, usage, category
PHRASES = {
    "bali": [
        ("Hello", "Halo", "HAH-loh", "Friendly everyday greeting in Indonesian.", "Greetings"),
        ("Please / go ahead", "Silakan", "see-LAH-kahn", "Invite someone to proceed or offer something.", "Polite basics"),
        ("Excuse me", "Permisi", "per-MEE-see", "Get past someone or politely get attention.", "Polite basics"),
        ("How much is this?", "Berapa harganya?", "buh-RAH-pah har-GAH-nyah", "Useful at markets; confirm the price first.", "Shopping"),
        ("Where is the toilet?", "Di mana toilet?", "dee MAH-nah toy-LET", "Straightforward question in Indonesian.", "Getting around"),
        ("No, thank you", "Tidak, terima kasih", "TEE-dahk tuh-REE-mah KAH-see", "Polite way to decline an offer.", "Polite basics"),
        ("That is delicious", "Enak sekali", "EH-nahk suh-KAH-lee", "A warm compliment for a meal.", "Dining"),
        ("I need help", "Saya perlu bantuan", "SAH-yah PER-loo ban-TOO-ahn", "Use when asking for assistance.", "Safety"),
        ("Do you speak English?", "Apakah Anda bisa berbahasa Inggris?", "ah-PAH-kah AHN-dah BEE-sah ING-gris", "Polite standard Indonesian.", "Getting around"),
        ("Please call a taxi", "Tolong panggilkan taksi", "TOH-long pang-GEEL-kahn TAK-see", "Ask hotel or restaurant staff to arrange a ride.", "Getting around"),
    ],
    "dubai": [
        ("Good morning", "Sabah al-khair", "sah-BAAH al-KHAYR", "Polite Arabic morning greeting.", "Greetings"),
        ("Thank you", "Shukran", "SHOOK-rahn", "Common Arabic expression of thanks.", "Essentials"),
        ("Please", "Min fadlak / min fadlik", "min FAD-lak / FAD-lik", "Polite please; ending varies with whom you address.", "Essentials"),
        ("Excuse me", "Afwan", "AF-wahn", "Can mean excuse me or you’re welcome, depending on context.", "Polite basics"),
        ("How much is this?", "Bikam hatha?", "bee-KAHM HAA-thah", "Useful in markets; confirm the currency is AED.", "Shopping"),
        ("Where is the metro?", "Ayna al-metro?", "AY-nah al-MEH-tro", "English is also widely understood at stations.", "Getting around"),
        ("The bill, please", "Al-hisab, min fadlak", "al-hee-SAAB min FAD-lak", "Polite way to ask for the check.", "Dining"),
        ("No, thank you", "La, shukran", "lah SHOOK-rahn", "Courteous way to decline.", "Polite basics"),
        ("Where is the restroom?", "Ayna al-hammam?", "AY-nah al-ham-MAAM", "Ask in a mall, restaurant, or station.", "Getting around"),
        ("I do not understand", "La afham", "lah AF-ham", "Ask someone to repeat or rephrase.", "Essentials"),
    ],
    "goa": [
        ("Hello", "Namaskar", "nah-mah-SKAAR", "Respectful greeting used in Konkani and other Indian languages.", "Greetings"),
        ("Thank you", "Dev borem korum", "dayv BOH-rem KOH-room", "Common Konkani expression of thanks.", "Essentials"),
        ("Please", "Upkar korun", "oop-KAAR koh-ROON", "Polite request; English is also widely used in Goa.", "Polite basics"),
        ("Excuse me", "Maaf kor", "maaf KOH-r", "Short apology or way to get attention.", "Polite basics"),
        ("How much is this?", "Kitlem?", "KEET-lem", "Ask a vendor to confirm the price in rupees.", "Shopping"),
        ("Where is the beach?", "Darya kade kitem?", "dar-YAA KAA-day KEE-tem", "Point to a map if you need to clarify.", "Getting around"),
        ("No, thank you", "Naka, dev borem korum", "NAA-kah dayv BOH-rem KOH-room", "Gentle way to decline.", "Polite basics"),
        ("The food is delicious", "Jevo khub borem asa", "JEH-vo khoob BOH-rem AH-sah", "Friendly compliment to your host or cook.", "Dining"),
        ("I need help", "Mhaka modot zai", "MHAA-kah MOH-dot ZAA-ee", "Use with a clear gesture if you need assistance.", "Safety"),
        ("Do you speak English?", "Tum English uloitai?", "toom ING-lish oo-loh-TAA-ee", "English is common in visitor areas; Konkani is the state language.", "Getting around"),
    ],
    "london": [
        ("Excuse me, please", "Excuse me, please", "ik-SKYOOZ mee pleez", "Polite way to get attention or pass in a queue.", "Polite basics"),
        ("Could I have the bill, please?", "Could I have the bill, please?", "kud eye hav thuh bil pleez", "You usually need to ask for the bill in a restaurant.", "Dining"),
        ("Where is the nearest Tube station?", "Where is the nearest Tube station?", "wair iz thuh NEER-ist t(y)oo-b stAY-shun", "Tube means the London Underground.", "Getting around"),
        ("Is service included?", "Is service included?", "iz SUR-vis in-KLOO-did", "Check your bill before adding a tip.", "Dining"),
        ("Could you help me find this address?", "Could you help me find this address?", "kud yoo help mee fynd this uh-DRESS", "Show the written address or map.", "Getting around"),
        ("Does this train stop at…?", "Does this train stop at…?", "duz this trayn stop at", "Name your station; services use different routes.", "Transit"),
        ("Tap in, tap out", "Tap in, tap out", "tap in tap out", "Check whether your journey requires both taps.", "Transit"),
        ("Mind the gap", "Mind the gap", "mynd thuh gap", "Tube announcement about the space by the platform.", "Transit"),
        ("Cheers", "Cheers", "cheerz", "Informal thanks or a casual toast.", "Everyday English"),
        ("Could I get this to take away?", "Could I get this to take away?", "kud eye get this tuh tayk uh-WAY", "Common wording when ordering food to go.", "Dining"),
    ],
    "nyc": [
        ("Excuse me, could you help me?", "Excuse me, could you help me?", "ik-SKYOOZ mee kud yoo help mee", "Polite opener for asking directions.", "Polite basics"),
        ("Where is the subway entrance?", "Where is the subway entrance?", "wair iz thuh SUB-way EN-truhns", "New Yorkers usually say subway, not metro.", "Getting around"),
        ("Does this train go to…?", "Does this train go to…?", "duz this trayn goh too", "Name the station or neighborhood.", "Transit"),
        ("Is this local or express?", "Is this local or express?", "iz this LOH-kul or ik-SPRESS", "Check the line and direction signs.", "Transit"),
        ("Could I get the check, please?", "Could I get the check, please?", "kud eye get thuh chek pleez", "In the US, check is more common than bill.", "Dining"),
        ("Can I tap to pay?", "Can I tap to pay?", "kan eye tap tuh pay", "Ask before boarding if you are unsure about payment.", "Shopping"),
        ("Could I get a slice to go?", "Could I get a slice to go?", "kud eye get uh slyce tuh goh", "Useful at a New York pizza counter.", "Dining"),
        ("Where is the nearest restroom?", "Where is the nearest restroom?", "wair iz thuh NEER-ist REST-room", "Restroom is common wording in public venues.", "Getting around"),
        ("No, thank you", "No, thank you", "noh thank yoo", "Direct, polite response to an offer.", "Polite basics"),
        ("Could you call a licensed taxi?", "Could you call a licensed taxi?", "kud yoo kawl uh LYE-senst TAK-see", "Use hotel staff or an official taxi stand.", "Safety"),
    ],
    "rome": [
        ("Good morning / good day", "Buongiorno", "bwohn-JOR-noh", "Use when greeting staff during the day.", "Greetings"),
        ("Good evening", "Buonasera", "bwoh-nah-SEH-rah", "Polite evening greeting.", "Greetings"),
        ("Please", "Per favore", "per fah-VOH-reh", "Add this to requests for a polite tone.", "Polite basics"),
        ("Excuse me", "Mi scusi", "mee SKOO-zee", "Formal way to get attention.", "Polite basics"),
        ("How much does it cost?", "Quanto costa?", "KWAN-toh KOH-stah", "Ask before ordering or buying.", "Shopping"),
        ("Where is the bathroom?", "Dov’è il bagno?", "doh-VEH eel BAH-nyoh", "Useful in cafes, stations, and museums.", "Getting around"),
        ("The bill, please", "Il conto, per favore", "eel KON-toh per fah-VOH-reh", "Ask when ready to leave a restaurant.", "Dining"),
        ("No, thank you", "No, grazie", "noh GRAHT-see-eh", "Courteous way to decline.", "Polite basics"),
        ("Could you help me?", "Mi può aiutare?", "mee pwoh eye-yoo-TAH-reh", "Formal request for assistance.", "Safety"),
        ("Do you speak English?", "Parla inglese?", "PAR-lah een-GLEH-zeh", "Ask before switching languages.", "Getting around"),
    ],
    "paris": [
        ("Where is the Metro?", "Où est le métro ?", "oo eh luh meh-TROH", "Useful at a station or when asking directions.", "Getting around"),
        ("Could you help me?", "Pouvez-vous m’aider ?", "poo-vay voo meh-DAY", "Polite request for help.", "Polite basics"),
        ("How much does it cost?", "Combien ça coûte ?", "kom-BYEN sah koot", "Ask before ordering or purchasing.", "Shopping"),
        ("The bill, please", "L’addition, s’il vous plaît", "lah-dee-SYON seel voo PLEH", "You usually need to ask for the bill.", "Dining"),
        ("Could I have some water?", "Je peux avoir de l’eau ?", "zhuh puh ah-VWAHR duh LOH", "Ask for water when ordering at a café.", "Dining"),
        ("Do you accept cards?", "Vous acceptez les cartes ?", "voo zak-sep-TAY lay KART", "Check before ordering at a small shop or café.", "Shopping"),
        ("A table for two, please", "Une table pour deux, s’il vous plaît", "oon TAH-bluh poor DUH seel voo PLEH", "Useful when arriving at a restaurant.", "Dining"),
    ],
    "tokyo": [
        ("Please", "お願いします", "Onegaishimasu", "Versatile polite phrase for requests and ordering.", "Essentials"),
        ("Excuse me / sorry", "すみません", "Sumimasen", "Get attention, apologize, or politely pass.", "Polite basics"),
        ("Where is the restroom?", "トイレはどこですか？", "Toire wa doko desu ka?", "Useful in stations and shopping areas.", "Getting around"),
        ("No, thank you", "いいえ、結構です", "Iie, kekkō desu", "Polite way to decline an offer.", "Polite basics"),
        ("Please help me", "助けてください", "Tasukete kudasai", "Show this text if pronunciation is difficult.", "Safety"),
        ("Thank you very much", "ありがとうございます", "Arigatō gozaimasu", "Polite thanks to shop and restaurant staff.", "Essentials"),
        ("Can I pay by card?", "カードは使えますか？", "Kādo wa tsukaemasu ka?", "Ask before ordering; some smaller places may prefer cash.", "Shopping"),
        ("What do you recommend?", "おすすめは何ですか？", "Osusume wa nan desu ka?", "Ask for a house specialty or local favorite.", "Dining"),
        ("I don’t understand", "わかりません", "Wakarimasen", "Ask someone to repeat or show you the information in writing.", "Essentials"),
        ("Please call a taxi", "タクシーを呼んでください", "Takushī o yonde kudasai", "A polite request to hotel or restaurant staff.", "Getting around"),
    ],
}

# Additional questions are appended to each pack's existing quiz until it reaches 8.
# question, choices, zero-based correct answer, explanation
QUIZ = {
"bali":[
("Which town is a major centre for Balinese arts and performances?",["Ubud","Kuta","Gilimanuk","Singaraja"],0,"Ubud is known for arts, crafts, performances, and surrounding villages."),
("What are small palm-leaf offerings commonly called?",["Canang Sari","Bebinca","Kecak","Kopitiam"],0,"Canang Sari offerings are part of daily Balinese Hindu practice; avoid stepping on them."),
("Which is a coastal temple on a rocky sea formation?",["Tanah Lot","Borobudur","Prambanan","Istiqlal Mosque"],0,"Tanah Lot is a well-known coastal temple; sea access depends on tides."),
("What should visitors wear at many Balinese temples?",["Sarong and sash","Swim fins","Helmet","Suit and tie"],0,"Temple dress rules vary; follow the particular site’s posted guidance."),
("What is Indonesia’s national language?",["Indonesian","Balinese only","Javanese only","English"],0,"Bahasa Indonesia is the national language; Balinese is also spoken on the island."),
("Which dish is wok-fried rice often seasoned with kecap manis?",["Nasi goreng","Bebinca","Luqaimat","Supplì"],0,"Nasi goreng is Indonesian fried rice, commonly served with accompaniments."),
("How should you treat a small offering placed on the ground?",["Walk around it","Move it with your foot","Step over it","Pick it up for a photo"],0,"Avoid touching or stepping on offerings; walk around respectfully."),
],
"dubai":[
("What currency is used in Dubai?",["UAE dirham","Rial","Rupee","Euro"],0,"Dubai uses the UAE dirham, abbreviated AED."),
("Which district is known for traditional wind-tower architecture?",["Al Fahidi","JBR","Downtown Dubai","Dubai Marina"],0,"Al Fahidi preserves historic lanes and wind-tower buildings by Dubai Creek."),
("What is an abra?",["A traditional wooden boat","A desert plant","A spice blend","A metro ticket"],0,"Abras cross Dubai Creek and remain a traditional local transport option."),
("How tall is the Burj Khalifa?",["828 metres","500 metres","1,200 metres","300 metres"],0,"The Burj Khalifa is 828 metres tall."),
("What should visitors do at a mosque?",["Follow its visitor and dress guidance","Wear beachwear","Photograph worshippers close up","Ignore signs"],0,"Visitor arrangements and dress guidance vary; follow site instructions."),
("Which is the UAE’s official language?",["Arabic","French","Hindi","Italian"],0,"Arabic is official; English is common in visitor settings."),
("Which dish is a spiced rice meal often served with meat?",["Machboos","Macaron","Fish and chips","Ramen"],0,"Machboos is a Gulf rice dish served with meat or seafood."),
],
"goa":[
("Which fort overlooks Vagator and the Chapora River?",["Chapora Fort","Fort Aguada","Aguada Jail","Reis Magos Fort"],0,"Chapora Fort sits on a hill above Vagator and the river mouth."),
("Which ingredient adds a tangy note to many Goan curries?",["Kokum","Maple syrup","Saffron milk","Yogurt only"],0,"Kokum is a souring ingredient used in coastal Goan cooking."),
("What is Goa’s state capital?",["Panaji","Margao","Vasco da Gama","Ponda"],0,"Panaji (Panjim) is the state capital."),
("Which language is native to Goa?",["Konkani","Tamil","Gujarati","Bengali"],0,"Konkani is Goa’s official language; English and other languages are also used."),
("What is Bebinca?",["A layered Goan dessert","A fort","A beach boat","Spice tea"],0,"Bebinca is a traditional layered dessert associated with Goa."),
("What is respectful at a place of worship?",["Follow dress and photography rules","Use flash during services","Ignore signs","Enter restricted areas"],0,"Places of worship may have dress and photography rules; follow local signs."),
("What does ‘susegad’ broadly evoke?",["A relaxed, contented outlook","A monsoon storm","A ferry ticket","A temple ritual"],0,"Susegad is often used to describe a relaxed Goan outlook."),
],
"london":[
("‘Big Ben’ technically refers to what?",["The Great Bell","The whole clock tower","Westminster Bridge","The Palace"],0,"Big Ben is the bell inside the Elizabeth Tower."),
("Which side do people stand on Tube escalators?",["Right; walk on the left","Left; walk on the right","Either side","In the centre"],0,"The familiar rule is stand right and keep the left clear for walkers."),
("What is London’s currency?",["Pound sterling","Euro","US dollar","Swiss franc"],0,"The UK uses pound sterling (GBP)."),
("What does ‘the Tube’ refer to?",["London Underground","A taxi","A river boat","A sightseeing bus"],0,"The Tube is London’s Underground rail network."),
("Which number reaches UK emergency services?",["999","311","911","101"],0,"999 is the UK emergency number; 112 also works."),
("What is afternoon tea traditionally served with?",["Tea, small sandwiches, and cakes","A late-night meal","A takeaway curry","A roast only"],0,"Afternoon tea is a light meal with tea and small savory and sweet bites."),
("Which neighborhood is home to the British Museum?",["Bloomsbury","Greenwich","Wimbledon","Heathrow"],0,"The British Museum is in Bloomsbury, central London."),
],
"nyc":[
("How many boroughs make up New York City?",["Five","Three","Four","Seven"],0,"The boroughs are Manhattan, Brooklyn, Queens, the Bronx, and Staten Island."),
("What is the US emergency number?",["911","999","1122","311"],0,"Call 911 for emergencies in the United States."),
("Which ferry offers free harbor and Statue of Liberty views?",["Staten Island Ferry","East River Ferry","Roosevelt Island Tram","NY Waterway"],0,"The Staten Island Ferry offers harbor and Statue of Liberty views."),
("What is the MTA’s contactless fare system called?",["OMNY","Oyster","Navigo","Suica"],0,"OMNY is the MTA’s contactless payment system; check current fare rules."),
("Which large public park is in Manhattan?",["Central Park","Prospect Park","Flushing Meadows","Pelham Bay Park"],0,"Central Park stretches through Manhattan and contains many paths and landmarks."),
("Which is a classic New York deli sandwich?",["Pastrami on rye","Croissant jambon","Fish taco","Banh mi"],0,"Pastrami on rye is a familiar deli classic; menus vary."),
("What is a common local term for one serving of pizza?",["A slice","A cob","A pasty","A roll"],0,"Many New York pizzerias sell pizza by the slice."),
],
"rome":[
("What does ‘coperto’ usually refer to on a restaurant bill?",["A cover charge","A taxi fare","A museum ticket","A tip percentage"],0,"A coperto is a cover charge some restaurants list separately; check the menu."),
("Which are four classic Roman pasta dishes?",["Carbonara, cacio e pepe, amatriciana, gricia","Ramen, soba, udon, yakisoba","Paella, fideuà, tapas, pinchos","Pho, bun cha, cao lau, com tam"],0,"These are the well-known Roman pasta quartet."),
("What is supplì?",["A fried rice croquette","A cream-filled pastry","A coffee","A flatbread"],0,"Supplì are Roman fried rice croquettes, often filled with mozzarella."),
("Which ancient building has a central oculus in its dome?",["The Pantheon","The Colosseum","Trevi Fountain","Castel Sant’Angelo"],0,"The Pantheon’s dome is famous for its open oculus."),
("Which currency is used in Rome?",["Euro","Pound","Dollar","Krona"],0,"Italy uses the euro (EUR)."),
("What is a maritozzo?",["A sweet bun often filled with cream","A meat stew","A fountain","A museum"],0,"A maritozzo is a soft sweet bun, commonly filled with whipped cream."),
("What is the general emergency number in Italy?",["112","999","311","101"],0,"112 is the general emergency number; local services may also list direct numbers."),
],
"paris":[
("Which river runs through Paris?",["Seine","Thames","Tiber","Rhine"],0,"The Seine passes through central Paris and separates the Left and Right Banks."),
("What does ‘service compris’ mean?",["Service is included","Cash only","No tax","No reservations"],0,"French menus commonly include service; extra tipping is optional."),
("What is a polite first word when entering a French shop?",["Bonjour","Ciao","Guten Tag","Hola"],0,"Bonjour is a useful everyday courtesy."),
("Which museum is home to the Mona Lisa?",["Louvre Museum","Musée d’Orsay","Centre Pompidou","Rodin Museum"],0,"The Louvre is one of the world’s major art museums."),
("What are Paris’s numbered city districts called?",["Arrondissements","Boroughs","Wards","Cantons"],0,"Paris is divided into 20 arrondissements."),
],
"tokyo":[
("Which district is known for anime, games, and electronics?",["Akihabara","Ginza","Ueno","Ebisu"],0,"Akihabara is known for electronics, anime, manga, and gaming."),
("What is the name of Tokyo’s famous market area?",["Tsukiji Outer Market","Nishiki Market","Kuromon Market","Ameya-Yokocho"],0,"The wholesale market moved to Toyosu; Tsukiji Outer Market remains a food destination."),
("What is the usual Tokyo escalator convention?",["Stand left, pass right","Stand right, pass left","Stand in the middle","Run on the left"],0,"Tokyo convention is to stand left; local customs differ elsewhere in Japan."),
("Which shrine is set in a large wooded precinct near Harajuku?",["Meiji Jingu","Senso-ji","Fushimi Inari","Ise Grand Shrine"],0,"Meiji Jingu is a Shinto shrine near Harajuku."),
("What is the usual tipping custom in Japan?",["Tipping is generally not expected","Tip 20%","Tip only in cash","Tip every taxi driver"],0,"Tipping is not customary in Japan and may cause confusion."),
],
}

TRIP_BASICS = {
"bali": ("The drier period is generally around April–October; wet-season showers can affect plans.", "Use a pre-booked driver or ride-hailing where available; traffic can make short trips slow.", "Agree the ride fare or check the app before starting; keep small rupiah notes."),
"dubai": ("The cooler months are generally more comfortable outdoors; summer heat can be intense.", "Metro, tram, buses, taxis, and walking serve different corridors; check RTA notices.", "Use AED; confirm card acceptance and any service charge before paying."),
"goa": ("The cooler dry season is generally November–February; monsoon rains affect summer travel.", "Use licensed taxis, buses, or ferries where available; allow extra time between towns.", "Carry some rupees for small vendors and confirm transport cost before departure."),
"london": ("Spring and early autumn are often comfortable for walking; weather changes quickly.", "Use the Tube, buses, rail, walking, and river services; check live service notices.", "Transit payment options vary by journey; check current TfL guidance."),
"nyc": ("Spring and autumn are often comfortable for walking; summer can be hot and winter cold.", "Use the subway, buses, commuter rail, walking, and ferries; check MTA service alerts.", "OMNY contactless payment is common on MTA transit; verify current fare rules."),
"rome": ("Spring and autumn are usually pleasant for walking; midsummer can be very hot.", "Metro and buses cover longer trips; the historic centre is often easiest on foot.", "Use official ticket channels and validate paper transit tickets as required."),
"paris": ("Spring and autumn are popular for walking; crowds and weather vary by season.", "Metro, RER, buses, and walking serve most visitor routes; check service notices.", "Check official transit ticket guidance and restaurant bills for included service."),
"tokyo": ("Spring and autumn are often comfortable; summer is hot and humid.", "Rail and metro networks are extensive; check your route and station exit.", "IC cards and contactless options vary by operator; check station guidance."),
}

BEST_TIME = {
"tokyo":{"sensoji_temple":"Early morning","shibuya_crossing":"After dark","meiji_shrine":"Morning","akihabara_electric_town":"Afternoon","tsukiji_outer_market":"Morning"},
"paris":{"eiffel_tower":"Late afternoon or evening","louvre_museum":"At opening time","montmartre_sacre_coeur":"Morning or sunset","notre_dame_cathedral":"Morning","arc_de_triomphe":"Late afternoon"},
"bali":{"uluwatu_temple":"Late afternoon","tegallalang_rice":"Early morning","tanah_lot":"Late afternoon near sunset","ubud_monkey_forest":"Morning","ulun_danu_beratan":"Morning"},
"dubai":{"burj_khalifa":"Late afternoon","dubai_museum_al_fahidi":"Morning","dubai_fountain":"Evening","jumeirah_mosque":"Check visitor tour schedule"},
"goa":{"basilica_bom_jesus":"Morning","fort_aguada":"Late afternoon","chapora_fort":"Late afternoon","fontainhas":"Morning"},
"london":{"big_ben":"Daylight for detail; evening for lights","tower_of_london":"Early in the day","british_museum":"At opening time","st_pauls_cathedral":"Morning"},
"nyc":{"statue_of_liberty":"Early ferry","central_park":"Morning or late afternoon","brooklyn_bridge":"Early morning","empire_state_building":"Around sunset","9_11_memorial":"A quieter morning"},
"rome":{"colosseum":"Early in the day","trevi_fountain":"Early morning","pantheon_rome":"Morning","roman_forum":"Early in the day"},
}

FOOD_DETAILS = {
"nasi_goreng":("Rice, kecap manis, aromatics, and often egg or meat","Savory-sweet; recipes vary","Ask about egg, soy, seafood, and meat."),
"sate_lilit":("Minced fish or meat with coconut and spices, wrapped on a skewer","Herby, aromatic, grilled","Ask which protein is used and whether sauces contain seafood or peanuts."),
"babi_guling":("Slow-roasted pork with Balinese spice paste","Savory and spiced with crisp skin","Contains pork; often served with spicy sides."),
"lawar":("Chopped vegetables, coconut, herbs, and sometimes meat","Herbal, savory, sometimes spicy","Recipes may contain meat or blood; ask before ordering."),
"shawarma":("Seasoned spit-roasted meat, flatbread, pickles, and sauce","Savory, garlicky, warmly spiced","Ask about dairy in sauces and the meat type."),
"machboos":("Spiced rice with chicken, lamb, or seafood","Fragrant and warmly spiced","Confirm the protein and any nuts or dairy."),
"luqaimat":("Fried dough dumplings, often finished with date syrup","Sweet, crisp outside and soft inside","Ask about gluten, dairy, and shared fryers."),
"karak_chai":("Strong tea, milk, and spice; recipes vary","Sweet, creamy, cardamom-forward","Usually contains milk; ask about sweetness."),
"fish_curry_rice":("Fish, coconut, spices, and often kokum","Tangy, rich, and spicy","Contains fish; ask about chili and shellfish cross-contact."),
"bebinca":("Layered baked dessert with coconut milk, egg, and sugar","Rich, sweet, and buttery","Usually contains egg, dairy, and gluten."),
"pork_vindaloo":("Pork with vinegar, garlic, and spice paste","Tangy, hot, and aromatic","Contains pork; chili heat varies by kitchen."),
"xacuti":("Chicken with toasted spices, coconut, and poppy seed","Deeply spiced and savory","Ask about seeds/nuts and chili level."),
"fish_and_chips":("Battered fish and fried potatoes","Crisp and savory","Contains fish and often gluten; ask about fryer sharing."),
"sunday_roast":("Roasted meat or vegetarian centre, potatoes, vegetables, and gravy","Comforting and savory","Ask whether gravy contains meat and if Yorkshire pudding is included."),
"pie_mash":("Savory pie, mashed potato, and parsley liquor","Mild, hearty, savory","Ask about meat, gluten, and dairy."),
"afternoon_tea":("Tea, small sandwiches, scones, and pastries","A mix of savory and sweet","Check dietary options and whether booking is needed."),
"ny_pizza":("Thin, foldable crust with tomato and mozzarella","Savory and cheesy","Contains gluten and dairy; toppings vary."),
"ny_bagel":("Boiled-then-baked bread with cream cheese and optional smoked fish","Chewy and savory","Ask about fish, dairy, sesame, and shared preparation."),
"ny_hot_dog":("Sausage in a soft bun with optional toppings","Savory and salty","Ask what meat is used and whether toppings contain allergens."),
"ny_cheesecake":("Cream cheese, eggs, sugar, and a crumb base","Dense, creamy, sweet","Usually contains dairy, egg, and gluten."),
"cacio_e_pepe":("Pasta, Pecorino Romano, and black pepper","Salty, peppery, creamy-textured","Contains dairy and gluten."),
"suppli":("Rice croquette with tomato and often mozzarella","Crisp outside, soft centre","Often contains dairy; fillings vary."),
"maritozzo":("Soft sweet bun, often filled with whipped cream","Light, sweet, creamy","Usually contains dairy, egg, and gluten."),
"pizza_tonda_roma":("Thin round Roman-style pizza with varied toppings","Crisp, light base","Ask about dairy, gluten, and toppings."),
"food_croissant":("Butter-rich laminated pastry","Flaky and buttery","Contains gluten and dairy."),
"food_boeuf_bourguignon":("Beef braised with wine, mushrooms, and vegetables","Rich and savory","Contains beef; confirm ingredients with the restaurant."),
"food_macarons":("Almond meringue shells with a filling","Sweet and delicate","Contains almond; fillings may include dairy or other nuts."),
"food_tempura":("Lightly battered seafood or vegetables","Crisp and delicate","Often contains gluten; ask about seafood and shared oil."),
"food_french_onion_soup":("Caramelized onions, broth, bread, and melted cheese","Savory with sweet onion notes","Often contains beef stock, gluten, and dairy; ask about broth."),
"food_tonkotsu_ramen":("Wheat noodles, broth, and toppings such as pork, egg, and nori","Rich and savory","Traditional broth may contain pork, chicken, fish, soy, egg, and wheat."),
"food_edomae_sushi":("Seasoned rice with seafood or other toppings","Fresh, savory, lightly tangy","Contains fish and sometimes shellfish; ask about raw ingredients."),
"food_yakitori":("Grilled chicken skewers with salt or tare sauce","Smoky and savory","Ask if tare contains soy, wheat, or alcohol."),
}

FACT_BANKS = {
"bali":[("Ubud","Ubud is an inland town known for arts, performances, and surrounding villages."),("Tanah Lot","Tanah Lot is a coastal temple on a rocky sea formation; sea access depends on tides."),("Uluwatu","Uluwatu Temple stands on a cliff above the Indian Ocean."),("Canang Sari","Palm-leaf offerings are part of daily Balinese Hindu practice."),("Language","Bahasa Indonesia is the national language; Balinese is also spoken on the island.")],
"dubai":[("Burj Khalifa","The Burj Khalifa is 828 metres tall."),("Al Fahidi","Al Fahidi’s historic lanes include traditional wind-tower architecture."),("Dubai Creek","Traditional abra boats cross Dubai Creek."),("Dubai Frame","Dubai Frame offers views toward older and newer parts of the city."),("Language","Arabic is the UAE’s official language; English is common in visitor settings.")],
"goa":[("Chapora Fort","Chapora Fort overlooks Vagator and the Chapora River."),("Konkani","Konkani is Goa’s official language."),("Bebinca","Bebinca is a layered dessert associated with Goan cuisine."),("Old Goa","Old Goa is known for historic churches and convents."),("Kokum","Kokum is a souring ingredient used in coastal dishes.")],
"london":[("Big Ben","Big Ben is the Great Bell inside the Elizabeth Tower."),("Tube","The London Underground is commonly called the Tube."),("Tower of London","The Tower of London has served as a fortress, palace, and prison."),("Currency","London uses pound sterling (GBP)."),("Emergency","999 is the UK emergency number; 112 also works.")],
"nyc":[("Five boroughs","New York City is made up of Manhattan, Brooklyn, Queens, the Bronx, and Staten Island."),("Statue of Liberty","The Statue of Liberty was a gift from France and was dedicated in 1886."),("Transit","OMNY is the MTA’s contactless payment system; check current fare rules."),("Emergency","911 is the emergency number in the United States."),("Central Park","Central Park is a large public park in Manhattan.")],
"rome":[("Roman Forum","The Roman Forum was a civic centre in ancient Rome."),("Pantheon","The Pantheon is known for its domed roof and central oculus."),("Supplì","Supplì are fried rice croquettes commonly filled with mozzarella."),("Cuisine","Roman pasta specialities include carbonara, cacio e pepe, amatriciana, and gricia."),("Emergency","112 is the general emergency number in Italy.")],
"paris":[("Seine","The Seine flows through central Paris."),("Arrondissements","Paris is divided into 20 arrondissements."),("Louvre","The Louvre is one of the world’s largest art museums."),("Etiquette","A greeting such as Bonjour is a useful courtesy when entering a shop."),("Transit","Paris has Metro, RER, bus, and tram services; check current notices.")],
"tokyo":[("Escalators","In Tokyo, people commonly stand on the left side of escalators."),("Tipping","Tipping is generally not customary in Japan."),("Akihabara","Akihabara is known for electronics, anime, manga, and gaming culture."),("Tsukiji","The wholesale market moved to Toyosu; Tsukiji Outer Market remains a food destination."),("Language","Japanese is the main language; simple phrases can help visitors.")],
}

# Keep each small offline pack useful without inventing live prices or ratings.
# These are neighborhood guides, not hotel endorsements; users should check
# current property availability and routes with providers.
STAY_AREAS = {
"bali": [
    ("Ubud", "Central Ubud and nearby villages", "Inland base for arts, temples, rice terraces, and day trips. Distances can be longer than they look on a map.", "Check road times and whether your stay includes transport; traffic varies."),
    ("Sanur", "Sanur beachfront and town centre", "A quieter coastal base with a walkable seafront and access to boat departures.", "Confirm boat pier and transfer details with the operator before travel."),
    ("Seminyak", "Seminyak", "A lively coastal area with restaurants, shops, and beach clubs.", "Compare the exact address and late-night noise before booking."),
    ("Canggu", "Canggu", "A popular coastal area with cafés, surf schools, and a spread-out layout.", "Allow extra road time and check how far the property is from the places you plan to visit."),
    ("Nusa Dua", "Nusa Dua", "A resort-oriented peninsula with beaches and larger hotel properties.", "Check whether meals, beach access, and transfers are included in the listed rate."),
],
"dubai": [
    ("Downtown Dubai", "Downtown Dubai", "Convenient for the Burj Khalifa, Dubai Mall, and central attractions.", "Check walking distances and event-day traffic around the main venues."),
    ("Deira", "Deira", "An older commercial district near Dubai Creek, souks, and the airport side of the city.", "Compare the nearest Metro station and airport route for your arrival time."),
    ("Dubai Marina", "Dubai Marina", "A waterfront district with restaurants, tram, and Metro connections.", "Check the distance to a station; the district is larger than it may appear."),
    ("Jumeirah", "Jumeirah", "A coastal residential area with beach access and attractions spread along the shore.", "Plan for taxi or bus connections if you are not staying near a Metro stop."),
    ("Bur Dubai", "Bur Dubai", "A central area near Dubai Creek, museums, and older neighborhoods.", "Confirm the exact transit station and current construction or service notices."),
    ("Jumeirah Lakes Towers", "Jumeirah Lakes Towers", "A high-rise area across from Dubai Marina with Metro and tram access nearby.", "Check the nearest station and whether your route needs a transfer."),
],
"goa": [
    ("Panaji", "Panaji", "A practical base for the capital’s riverfront, markets, and nearby heritage neighborhoods.", "Check drive times to beaches; North and South Goa are not close together."),
    ("Calangute", "Calangute", "A busy North Goa beach base with many restaurants and visitor services.", "Read recent reviews for noise and check the beach access route."),
    ("Candolim", "Candolim", "A North Goa coastal area with restaurants and access to nearby beaches.", "Check transport options for late evenings and day trips."),
    ("Palolem", "Palolem", "A South Goa beach area suited to a slower coastal stay.", "Confirm seasonal operating dates and transfers from the airport or rail station."),
    ("Margao", "Margao", "A South Goa town useful for rail connections, markets, and inland travel.", "Choose this base for transport convenience rather than immediate beach access."),
],
"london": [
    ("Westminster", "Westminster", "Central for Parliament, Westminster Abbey, and major visitor sights.", "Compare rates carefully and check walking distance to the nearest Tube station."),
    ("South Bank", "South Bank", "A riverside base near cultural venues, bridges, and central walking routes.", "Check event calendars and evening transport for your exact address."),
    ("King’s Cross", "King’s Cross", "A major rail and Tube hub with direct links across London and beyond.", "Look at recent street-level reviews and distance from the station entrance."),
    ("Paddington", "Paddington", "Convenient for rail connections and western central London.", "Check whether the hotel is close to the station and confirm your airport route."),
    ("Bloomsbury", "Bloomsbury", "A central neighborhood near museums, university buildings, and several Tube lines.", "Compare the exact station and walking route, especially with luggage."),
],
"nyc": [
    ("Midtown Manhattan", "Midtown Manhattan", "Central for major sights, theater, and multiple subway lines.", "Rates and street noise vary widely by block; check recent reviews."),
    ("Lower Manhattan", "Lower Manhattan", "Useful for the Financial District, ferries, and southern Manhattan sights.", "Check weekend services and the walk to your nearest subway entrance."),
    ("Long Island City", "Queens — Long Island City", "A Queens base with subway connections to Manhattan.", "Verify the exact subway line and late-night route before booking."),
    ("Downtown Brooklyn", "Brooklyn", "A transit-connected base for Brooklyn and Manhattan visits.", "Check which subway lines are closest to the property and your planned stops."),
    ("Upper West Side", "Manhattan — Upper West Side", "A residential-feeling base near Central Park and several subway routes.", "Compare commute times to your evening plans and check current rates."),
],
"rome": [
    ("Centro Storico", "Historic centre", "Walkable for many central sights, piazzas, and historic streets.", "Check restricted traffic zones, luggage access, and the exact address."),
    ("Trastevere", "Trastevere", "A lively neighborhood known for dining and evening atmosphere.", "Read recent reviews for nighttime noise and confirm transit after dinner."),
    ("Monti", "Monti", "A central neighborhood convenient for the Colosseum area and Termini connections.", "Check hills, stairs, and walking distance if carrying luggage."),
    ("Prati", "Prati", "A residential base near the Vatican area with shops and restaurants.", "Confirm your preferred Metro or bus route and venue opening arrangements."),
    ("Termini", "Around Roma Termini", "Practical for rail arrivals and connections across the city.", "Compare the precise street, recent reviews, and late-night arrival route."),
],
"paris": [
    ("Le Marais", "3rd and 4th arrondissements", "Central for historic streets, museums, shops, and dining.", "Check room size, stairs, and noise in the exact building listing."),
    ("Latin Quarter", "5th arrondissement", "A central base near the Seine, universities, and Left Bank sights.", "Compare the nearest Metro/RER entrance and evening street noise."),
    ("Saint-Germain-des-Prés", "6th arrondissement", "A well-connected Left Bank area with cafés and galleries.", "Check current rates and whether the property is near your planned transit line."),
    ("Montmartre", "18th arrondissement", "A hilltop neighborhood known for village-like streets and Sacré-Cœur.", "Account for hills and stairs; verify the walk from transit with luggage."),
    ("Gare de Lyon area", "12th arrondissement", "Convenient for rail arrivals and eastern/southern connections.", "Check the precise station entrance and route to your booked property."),
],
"tokyo": [
    ("Shinjuku", "Shinjuku", "A major transport hub with shopping, dining, and many rail connections.", "The station is large; check which exit is closest to your property."),
    ("Asakusa", "Asakusa", "A traditional-feeling area near Sensō-ji and the Sumida River.", "Check evening train routes if you plan to stay out late elsewhere."),
    ("Ueno", "Ueno", "A practical base near major rail connections, parks, and museums.", "Compare the exact station and line for your airport and day-trip plans."),
    ("Ginza", "Ginza", "A central shopping and dining district with several nearby rail stations.", "Rates can vary considerably; check the specific station and property access."),
    ("Shibuya", "Shibuya", "A lively base for shopping, nightlife, and western Tokyo connections.", "Check recent reviews for noise and use the property’s recommended station exit."),
],
}

ETIQUETTE_ADDITIONS = {
"bali": {
    "dos": ["Use your right hand when giving or receiving items where practical.", "Ask before photographing people or ceremonies, and follow temple staff guidance."],
    "donts": ["Do not enter a temple space or sacred area that is closed to visitors.", "Do not touch or move offerings; walk around them respectfully."],
},
"dubai": {
    "dos": ["Dress respectfully in places of worship and follow posted visitor guidance.", "Ask permission before photographing people, especially in private settings."],
    "donts": ["Do not photograph security sites or people without permission.", "Do not assume public behavior rules are identical across venues; follow local signs."],
},
"goa": {
    "dos": ["Dress appropriately when visiting churches, temples, and other places of worship.", "Use licensed transport and agree on the fare or meter before starting a trip."],
    "donts": ["Do not leave litter on beaches or in protected natural areas.", "Do not fly drones or enter restricted areas without checking local rules."],
},
"london": {
    "dos": ["Queue patiently and let passengers leave trains before boarding.", "Stand on the right side of Underground escalators and keep the left side clear."],
    "donts": ["Do not block station gates or walkways while checking your phone.", "Do not assume a tip is required everywhere; check the bill and venue policy."],
},
"nyc": {
    "dos": ["Let people exit subway cars before boarding and keep clear of closing doors.", "Use marked crosswalks and follow pedestrian signals at busy intersections."],
    "donts": ["Do not stop suddenly in crowded sidewalks or station entrances.", "Do not leave bags unattended in public places or transit stations."],
},
"rome": {
    "dos": ["Cover shoulders and knees when required by a church or other religious site.", "Validate paper transit tickets where required and keep them until your trip ends."],
    "donts": ["Do not sit on or climb historic monuments and fountains where prohibited.", "Do not enter restricted church or archaeological areas."],
},
"paris": {
    "dos": ["Greet shop and restaurant staff with Bonjour before asking for help.", "Keep to the right on busy escalators and let people pass on the left."],
    "donts": ["Do not assume a service charge is absent; check the bill before tipping extra.", "Do not block Metro doors or station passageways while taking photos."],
},
"tokyo": {
    "dos": ["Keep conversations quiet on public transport and follow priority-seat signs.", "Carry a small bag for rubbish when public bins are not available."],
    "donts": ["Do not take photos where signs prohibit it, including some shops and shrines.", "Do not leave luggage unattended in stations or public spaces."],
},
}

FACT_ADDITIONS = {
"bali": [("Ngurah Rai Airport", "Ngurah Rai International Airport serves Bali near the island’s southern resort areas."), ("Kecak", "Kecak is a Balinese performance tradition featuring a rhythmic vocal chorus."), ("Subak", "Subak is the traditional cooperative irrigation system associated with Bali’s rice terraces.")],
"dubai": [("Metro", "Dubai Metro connects parts of the city; check the current operating hours and route map."), ("Creek", "Dubai Creek historically linked trading communities on both sides of the water."), ("Palm Jumeirah", "Palm Jumeirah is an artificial archipelago built in the shape of a palm tree.")],
"goa": [("Panaji", "Panaji, also called Panjim, is the capital of Goa."), ("Mandovi", "The Mandovi River flows past Panaji and reaches the Arabian Sea."), ("Heritage", "Goa’s built heritage reflects a mix of local, Indian, and Portuguese influences.")],
"london": [("River Thames", "The River Thames runs through central London and past many well-known landmarks."), ("Westminster", "The Palace of Westminster is the meeting place of the UK Parliament."), ("Museum", "The British Museum’s collection spans cultures and periods from around the world.")],
"nyc": [("Broadway", "Broadway is a major theatre district in Manhattan, though the street itself runs much farther."), ("Ellis Island", "Ellis Island served as a major US immigration inspection station from 1892 to 1954."), ("Harbor", "The Staten Island Ferry is a public ferry service across New York Harbor.")],
"rome": [("Tiber", "The Tiber River runs through Rome and passes near several historic districts."), ("Vatican City", "Vatican City is an independent city-state enclosed within Rome."), ("Pantheon", "The Pantheon’s concrete dome has a central opening called an oculus.")],
"paris": [("Eiffel Tower", "The Eiffel Tower was built for the 1889 Exposition Universelle."), ("Louvre Pyramid", "The glass pyramid at the Louvre opened in 1989 as part of the museum’s entrance complex."), ("Île de la Cité", "Île de la Cité is one of the natural islands in the Seine at the historic centre of Paris.")],
"tokyo": [("Tokyo wards", "Tokyo’s central area includes 23 special wards, each with its own local administration."), ("Toyosu", "Toyosu is the current site of Tokyo’s wholesale fish market."), ("Yamanote Line", "JR East’s Yamanote Line links many major districts in central Tokyo.")],
}

# Four extra questions per pack take the quizzes beyond the minimum eight.
# question, options, correct option index, explanation
QUIZ_EXTRAS = {
"bali": [
    ("What is a warung?", ["A small local shop or eatery", "A temple tower", "A ferry ticket", "A rice terrace"], 0, "Warung is a common term for a small local shop or food place."),
    ("Which currency is used in Bali?", ["Indonesian rupiah", "Thai baht", "Malaysian ringgit", "US dollar"], 0, "Bali is part of Indonesia, which uses the Indonesian rupiah."),
    ("Which sea borders Bali to the south?", ["Indian Ocean", "Baltic Sea", "Mediterranean Sea", "Black Sea"], 0, "Bali’s southern coast faces the Indian Ocean."),
    ("Which airport serves Bali?", ["Ngurah Rai International Airport", "Juanda International Airport", "Soekarno-Hatta only", "Lombok International Airport"], 0, "Ngurah Rai International Airport is Bali’s main airport."),
],
"dubai": [
    ("Dubai is part of which country?", ["United Arab Emirates", "Oman", "Qatar", "Bahrain"], 0, "Dubai is one of the seven emirates of the United Arab Emirates."),
    ("What is the capital of the United Arab Emirates?", ["Abu Dhabi", "Dubai", "Sharjah", "Ajman"], 0, "Abu Dhabi is the UAE’s capital; Dubai is another emirate."),
    ("What does AED refer to?", ["UAE dirham", "Egyptian pound", "Saudi riyal", "Jordanian dinar"], 0, "AED is the currency code for the UAE dirham."),
    ("What is a souk?", ["A traditional market", "A metro line", "A desert tent", "A ferry"], 0, "Souk is a term for a traditional market."),
],
"goa": [
    ("Which sea lies along Goa’s coast?", ["Arabian Sea", "Aegean Sea", "Red Sea", "Coral Sea"], 0, "Goa lies on India’s western coast along the Arabian Sea."),
    ("Which country is Goa a state of?", ["India", "Sri Lanka", "Nepal", "Bangladesh"], 0, "Goa is a state on India’s western coast."),
    ("Which currency is used in Goa?", ["Indian rupee", "Indonesian rupiah", "Euro", "UAE dirham"], 0, "Goa uses India’s currency, the Indian rupee."),
    ("Which river flows by Panaji?", ["Mandovi", "Ganges", "Yamuna", "Brahmaputra"], 0, "Panaji sits by the Mandovi River estuary."),
],
"london": [
    ("Which river runs through London?", ["Thames", "Seine", "Tiber", "Danube"], 0, "The Thames runs through central London."),
    ("Where does the UK Parliament meet?", ["Palace of Westminster", "Tower of London", "Buckingham Palace", "St Paul’s Cathedral"], 0, "The Houses of Parliament meet at the Palace of Westminster."),
    ("What does ‘cheers’ commonly mean in casual British English?", ["Thanks", "Good morning only", "Excuse me only", "Where is the station?"], 0, "In informal conversation, cheers is often used as a casual thank-you."),
    ("What is a classic London black cab?", ["A licensed city taxi", "A river boat", "A Tube train", "A bicycle hire station"], 0, "Black cab is a familiar term for London’s licensed taxi service."),
],
"nyc": [
    ("New York City is in which US state?", ["New York", "New Jersey", "Connecticut", "Massachusetts"], 0, "New York City is in New York State."),
    ("Times Square is in which borough?", ["Manhattan", "Queens", "Brooklyn", "Staten Island"], 0, "Times Square is in Midtown Manhattan."),
    ("What was Ellis Island historically used for?", ["Immigration inspection station", "City hall", "Railway terminal", "Public beach"], 0, "Ellis Island was a major immigration inspection station from 1892 to 1954."),
    ("What is Broadway especially associated with?", ["Theatre", "Surfing", "Skiing", "Wine production"], 0, "Broadway is widely associated with professional theatre in Manhattan."),
],
"rome": [
    ("Which river runs through Rome?", ["Tiber", "Thames", "Seine", "Po only"], 0, "The Tiber passes through Rome."),
    ("Which independent city-state is enclosed within Rome?", ["Vatican City", "San Marino", "Monaco", "Andorra"], 0, "Vatican City is an independent state located within Rome."),
    ("What does ‘piazza’ mean in Italian?", ["Public square", "Train station", "Market receipt", "Museum ticket"], 0, "A piazza is a public square or open town space."),
    ("What type of structure is the Colosseum?", ["Ancient amphitheatre", "Aqueduct", "Palace garden", "Rail station"], 0, "The Colosseum is an ancient Roman amphitheatre."),
],
"paris": [
    ("Which currency is used in Paris?", ["Euro", "Pound sterling", "Swiss franc", "US dollar"], 0, "France uses the euro."),
    ("Which language is the primary official language of France?", ["French", "Italian", "German", "Dutch"], 0, "French is the official language of France."),
    ("The Eiffel Tower was built for which event?", ["1889 Exposition Universelle", "1900 Olympic Games", "World Cup final", "Paris Peace Conference"], 0, "The Eiffel Tower was built for the 1889 Exposition Universelle."),
    ("What is the Arc de Triomphe?", ["A monument at Place Charles de Gaulle", "A Metro station only", "A palace in Versailles", "A bridge over the Seine"], 0, "The Arc de Triomphe stands at Place Charles de Gaulle at the western end of the Champs-Élysées."),
],
"tokyo": [
    ("Which currency is used in Tokyo?", ["Japanese yen", "Korean won", "Chinese yuan", "Thai baht"], 0, "Japan’s currency is the yen."),
    ("What does ‘konbini’ usually mean in Japan?", ["Convenience store", "Temple gate", "Bullet train", "Fish market"], 0, "Konbini is a common Japanese term for a convenience store."),
    ("How many special wards are in central Tokyo’s 23-ward area?", ["23", "12", "40", "5"], 0, "Tokyo’s central area includes 23 special wards."),
    ("Which Tokyo airport is located within the city?", ["Haneda", "Narita", "Kansai", "Chubu"], 0, "Haneda Airport is in Tokyo; Narita is in neighboring Chiba Prefecture."),
],
}


def write_package(path, data):
    # Hash the compiled SQLite payload; keep artifact metadata out of SQLite
    # itself so the digest can live in this JSON manifest without a cycle.
    data["manifest"]["checksum_sha256"] = ""
    data["manifest"]["checksum_file"] = path.with_suffix(".sqlite").name
    data["manifest"]["size_bytes"] = 0
    rendered = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    path.write_text(rendered, encoding="utf-8", newline="\n")


def stamp_artifact_checksum(path, data, sqlite_path):
    data["manifest"]["checksum_sha256"] = hashlib.sha256(sqlite_path.read_bytes()).hexdigest()
    data["manifest"]["checksum_file"] = sqlite_path.name
    data["manifest"]["size_bytes"] = sqlite_path.stat().st_size
    rendered = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    path.write_text(rendered, encoding="utf-8", newline="\n")


def canonicalize_rows(city, data):
    for index, phrase in enumerate(data.setdefault("phrases", []), start=1):
        phrase["translated"] = phrase.get("translated") or phrase.pop("phrase", "")
        phrase["phonetic"] = phrase.get("phonetic") or phrase.pop("pronunciation", "") or phrase.pop("romaji", "")
        phrase["context_tip"] = phrase.get("context_tip") or phrase.pop("tip", "") or phrase.pop("usage", "")
        slug = re.sub(r"[^a-z0-9]+", "_", str(phrase.get("english") or phrase["translated"]).casefold()).strip("_")[:32]
        phrase["id"] = phrase.get("id") or f"phrase_{city}_{slug or index}"
        phrase.pop("phrase", None); phrase.pop("pronunciation", None); phrase.pop("romaji", None); phrase.pop("tip", None); phrase.pop("usage", None)

    for food in data.setdefault("foods", []):
        food["where_to_try"] = food.get("where_to_try") or food.get("recommended_spots") or "Ask locally for a nearby specialist venue."
        if isinstance(food["where_to_try"], list):
            food["where_to_try"] = ", ".join(food["where_to_try"])
        food["price_range"] = food.get("price_range") or food.get("price_estimate") or food.get("price") or "Check current local menus."
        attrs = food.get("food_attributes") or {}
        dietary = food.get("dietary_notes") or food.get("dietary") or attrs.get("dietary_note")
        if isinstance(dietary, list):
            dietary = "; ".join(str(note) for note in dietary if note)
        food["dietary_notes"] = dietary or "Ingredients and allergens vary by venue; ask staff before ordering."
        food["id"] = food.get("id") or f"food_{city}_{re.sub(r'[^a-z0-9]+','_',str(food.get('name','dish')).casefold()).strip('_')}"
        if isinstance(food.get("dietary"), list):
            food["dietary_notes"] = "; ".join(dict.fromkeys([food["dietary_notes"], *food["dietary"]]))
        for alias in ("recommended_spots", "price_estimate", "price", "dietary"):
            food.pop(alias, None)
        food.setdefault("food_attributes", {})["dietary_note"] = food["dietary_notes"]

for city, basics in TRIP_BASICS.items():
    path = next((PACKAGES / city).glob("*_v1.json"))
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("manifest", {})["version"] = max(int(data.get("manifest", {}).get("version", 1)), 6)
    overview = data.setdefault("overview", {})
    overview["best_time_to_visit"], overview["getting_around"], overview["local_payment_tip"] = basics
    if not overview.get("climate_by_season"):
        overview["climate_by_season"] = {
            "spring":"Milder days are common; pack a light layer and check the forecast.",
            "summer":"Plan for warmer weather; take water and check local heat or rain advisories.",
            "autumn":"Often comfortable for walking; bring a light layer.",
            "winter":"Expect cooler conditions; check the forecast before outdoor plans.",
        }
    for lm in data.get("landmarks", []):
        attrs = lm.setdefault("visitor_attributes", {})
        attrs.setdefault("best_time_to_visit", BEST_TIME.get(city, {}).get(lm.get("id"), "Morning for a calmer visit"))
        duration = lm.get("estimated_duration_hours", lm.get("visit_duration_hours", 1.5))
        attrs.setdefault("time_needed", f"About {duration:g} hours; allow extra time for queues and walking.")
        attrs.setdefault("planning_note", "Check the official venue’s latest opening, access, and ticket information.")
        attrs.setdefault("photography_tip", (lm.get("tips") or [""])[0])
        lm.setdefault("tags", [str(lm.get("category", "sightseeing")).lower()])
    for food in data.get("foods", []):
        attrs = food.setdefault("food_attributes", {})
        detail = FOOD_DETAILS.get(food.get("id"))
        if detail:
            attrs.setdefault("key_ingredients", detail[0]); attrs.setdefault("flavor_profile", detail[1]); attrs.setdefault("dietary_note", detail[2])
        else:
            attrs.setdefault("key_ingredients", food.get("description", "Ingredients vary by venue."))
            attrs.setdefault("flavor_profile", "Local specialty; preparation varies by venue.")
            attrs.setdefault("dietary_note", "Ask the venue about allergens and ingredients; recipes can vary.")
    canonicalize_rows(city, data)

    # Add neighborhood stay guidance to bring each offline pack to eight stay
    # options without inventing live hotel ratings, rates, or endorsements.
    stays = data.setdefault("hotels", [])
    known_stay_areas = {str(item.get("neighborhood", "")).casefold() for item in stays}
    for area, neighborhood, description, tip in STAY_AREAS[city]:
        if len(stays) >= 8:
            break
        if neighborhood.casefold() in known_stay_areas:
            continue
        area_slug = re.sub(r"[^a-z0-9]+", "_", neighborhood.casefold()).strip("_")
        stays.append({
            "id": f"stay_area_{city}_{area_slug}",
            "name": f"Stay in {area}",
            "neighborhood": neighborhood,
            "tier": "Neighborhood guide",
            "guide_type": "area",
            "price_night": "Compare current provider rates",
            "rating": None,
            "airport_distance": "Varies by property; check the current route from your airport.",
            "nearest_transit": "Choose a property near the transit line that fits your itinerary.",
            "description": description,
            "tips": tip,
        })
        known_stay_areas.add(neighborhood.casefold())

    # Keep existing phrase content, append practical phrases, then normalize
    # every record to the schema's single canonical key set.
    rows = data.setdefault("phrases", [])
    existing = {str(row.get("english", "")).casefold() for row in rows}
    for english, translated, phonetic, tip, category in PHRASES[city]:
        if english.casefold() not in existing:
            rows.append({"id":f"phrase_{city}_{len(rows)+1:02}","category":category,"english":english,"translated":translated,"phonetic":phonetic,"context_tip":tip})
            existing.add(english.casefold())
    # Normalize quizzes and provide twelve questions per destination.
    questions = []
    for quiz in data.get("quizzes", []):
        if quiz.get("questions"):
            questions.extend(quiz["questions"])
        elif quiz.get("question"):
            questions.append({"id":quiz.get("id"),"question":quiz["question"],"options":quiz.get("options",[]),"correct_index":quiz.get("correct_index",quiz.get("correct_option_index",quiz.get("correct",0))),"explanation":quiz.get("explanation",quiz.get("exp",""))})
    question_texts = {str(question.get("question", "")).strip().casefold() for question in questions}
    for q, options, correct, explanation in [*QUIZ[city], *QUIZ_EXTRAS[city]]:
        if len(questions) >= 12: break
        if q.strip().casefold() in question_texts: continue
        questions.append({"id":f"q_{city}_{len(questions)+1:02}","question":q,"options":options,"correct_index":correct,"explanation":explanation})
        question_texts.add(q.strip().casefold())
    for index, question in enumerate(questions, start=1):
        question["id"] = question.get("id") or f"q_{city}_{index:02}"
        question["correct_index"] = question.get("correct_index", question.get("correct_option_index", question.get("correct", 0)))
        question["explanation"] = question.get("explanation") or question.get("exp", "")
        question.pop("correct_option_index", None); question.pop("correct", None); question.pop("exp", None)
    data["quizzes"] = [{"id":f"quiz_{city}_guide","title":f"{data['manifest']['name']} Travel & Culture Quiz","difficulty":"medium","questions":questions}]

    # Preserve existing facts and top them up to eight unique, stable entries.
    facts = data.setdefault("facts", [])
    fact_keys = {(str(f.get("topic", "")).casefold(), str(f.get("fact", "")).casefold()) for f in facts}
    for topic, fact in [*FACT_BANKS[city], *FACT_ADDITIONS[city]]:
        if len(facts) >= 8: break
        key = (topic.casefold(), fact.casefold())
        if key in fact_keys: continue
        facts.append({"id":f"fact_{city}_{len(facts)+1:02}","topic":topic,"fact":fact})
        fact_keys.add(key)

    # Keep at least five practical dos and don'ts in every destination pack.
    etiquette = overview.setdefault("cultural_dos_and_donts", {})
    for kind in ("dos", "donts"):
        rows_for_kind = etiquette.setdefault(kind, [])
        additions = ETIQUETTE_ADDITIONS[city][kind]
        for item in additions:
            if len(rows_for_kind) >= 5: break
            if item not in rows_for_kind: rows_for_kind.append(item)

    write_package(path, data)
    sqlite_path = path.with_suffix(".sqlite")
    sys_path = str(PACKAGES.parents[1])
    if sys_path not in sys.path:
        sys.path.insert(0, sys_path)
    from backend.app.services.package_compiler import compile_package_to_sqlite
    compile_package_to_sqlite(path, sqlite_path)
    stamp_artifact_checksum(path, data, sqlite_path)
    verified = json.loads(path.read_text(encoding="utf-8"))
    actual_hash = hashlib.sha256(sqlite_path.read_bytes()).hexdigest()
    if verified["manifest"]["checksum_sha256"] != actual_hash:
        raise ValueError(f"SQLite SHA-256 mismatch for {city}")
    if verified["manifest"]["size_bytes"] != sqlite_path.stat().st_size:
        raise ValueError(f"SQLite size mismatch for {city}")
    if any(not phrase.get("id") for phrase in verified.get("phrases", [])):
        raise ValueError(f"Phrase without ID in {city}")
    if any(not food.get("dietary_notes") for food in verified.get("foods", [])):
        raise ValueError(f"Food without dietary notes in {city}")
    with sqlite3.connect(sqlite_path) as connection:
        missing_dietary = connection.execute(
            "SELECT COUNT(*) FROM foods WHERE dietary_notes IS NULL OR trim(dietary_notes) = ''"
        ).fetchone()[0]
    if missing_dietary:
        raise ValueError(f"SQLite food dietary notes missing in {city}: {missing_dietary}")
    if len(verified.get("facts", [])) < 8 or len(verified.get("hotels", [])) < 8:
        raise ValueError(f"Content depth target not met for {city}")
    rules = verified.get("overview", {}).get("cultural_dos_and_donts", {})
    if len(rules.get("dos", [])) < 5 or len(rules.get("donts", [])) < 5:
        raise ValueError(f"Etiquette depth target not met for {city}")
    mobile_dir = PACKAGES.parents[1] / "apps" / "mobile" / "assets" / "packages"
    mobile_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(path, mobile_dir / path.name)
    shutil.copy2(sqlite_path, mobile_dir / sqlite_path.name)
    print(f"{city}: {len(data['landmarks'])} landmarks, {len(data['foods'])} foods, {len(data['phrases'])} phrases, {len(questions)} quiz questions, {len(stays)} stays, {len(facts)} facts; SHA-256 {data['manifest']['checksum_sha256'][:12]}…")
