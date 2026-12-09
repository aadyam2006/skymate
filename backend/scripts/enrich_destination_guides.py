"""Bring all bundled destination packs up to a consistent mobile-guide depth."""
import json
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

for city, basics in TRIP_BASICS.items():
    path = next((PACKAGES / city).glob("*_v1.json"))
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("manifest", {})["version"] = 4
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
    # Keep existing phrase content and append the destination's missing practical phrases.
    rows = data.setdefault("phrases", [])
    existing = {str(row.get("english", "")).casefold() for row in rows}
    for english, translated, phonetic, tip, category in PHRASES[city]:
        if english.casefold() not in existing:
            rows.append({"id":f"phrase_{city}_{len(rows)+1:02}","category":category,"english":english,"translated":translated,"phonetic":phonetic,"context_tip":tip})
            existing.add(english.casefold())
    # Normalize legacy single-question quizzes; all destinations finish with eight questions.
    questions = []
    for quiz in data.get("quizzes", []):
        if quiz.get("questions"):
            questions.extend(quiz["questions"])
        elif quiz.get("question"):
            questions.append({"id":quiz.get("id"),"question":quiz["question"],"options":quiz.get("options",[]),"correct_index":quiz.get("correct_index",quiz.get("correct_option_index",quiz.get("correct",0))),"explanation":quiz.get("explanation",quiz.get("exp",""))})
    for q, options, correct, explanation in QUIZ[city]:
        if len(questions) >= 8: break
        questions.append({"id":f"q_{city}_{len(questions)+1:02}","question":q,"options":options,"correct_index":correct,"explanation":explanation})
    data["quizzes"] = [{"id":f"quiz_{city}_guide","title":f"{data['manifest']['name']} Travel & Culture Quiz","difficulty":"mixed","questions":questions}]
    if not data.get("facts"):
        data["facts"] = [{"id":f"fact_{city}_{i+1}","topic":topic,"fact":fact} for i,(topic,fact) in enumerate(FACT_BANKS[city])]
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(f"{city}: {len(rows)} phrases, {len(questions)} quiz questions, {len(data.get('facts',[]))} facts")
