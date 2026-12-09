/**
 * SkyMate Offline Web Client Engine — Modern Travely / Dribbble Redesign
 * Runs completely client-side in the browser when offline.
 */

let tokyoData = null;
let parisData = null;
let currentDestination = "tokyo";
let destinations = {};
let destinationCatalog = null;
let publishedGuidePackages = [];

function readStoredJSON(key, fallback) {
  try {
    const raw = localStorage.getItem(key);
    return raw ? JSON.parse(raw) : fallback;
  } catch (error) {
    return fallback;
  }
}

function writeStoredJSON(key, value) {
  try {
    localStorage.setItem(key, JSON.stringify(value));
    return true;
  } catch (error) {
    return false;
  }
}

function writeStoredText(key, value) {
  try {
    localStorage.setItem(key, value);
    return true;
  } catch (error) {
    return false;
  }
}

function readStoredText(key, fallback = "") {
  try {
    return localStorage.getItem(key) || fallback;
  } catch (error) {
    return fallback;
  }
}

function createEmptyPlannerData(destination) {
  return {
    1: { title: "Day 1", sub: `Add your first stop for ${destination}.`, stops: [] },
    2: { title: "Day 2", sub: `Add your stops for ${destination}.`, stops: [] },
    3: { title: "Day 3", sub: `Add your stops for ${destination}.`, stops: [] }
  };
}

function isValidPlannerData(value) {
  return value && [1, 2, 3].every((day) => value[day] && Array.isArray(value[day].stops));
}

function escapeHTML(value) {
  return String(value ?? "").replace(/[&<>"']/g, (character) => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    '"': "&quot;",
    "'": "&#39;"
  })[character]);
}

function escapeHTMLAttribute(value) {
  return escapeHTML(value);
}

function imageSourceLabel(src) {
  const value = String(src || "");
  if (/^https?:/i.test(value)) return "Reference image";
  if (/\.svg(?:$|[?#])/i.test(value)) return "Illustration";
  return "Local photo";
}

function imageFallbackDataUri(label) {
  const safeLabel = escapeHTML(String(label || "Photo unavailable").slice(0, 40));
  const svg = '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 520"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#0f2942"/><stop offset="1" stop-color="#312e81"/></linearGradient></defs><rect width="900" height="520" fill="url(#g)"/><circle cx="450" cy="205" r="56" fill="#38bdf8" fill-opacity=".18"/><path d="M420 213l25-28 22 23 16-16 28 34h-91z" fill="#7dd3fc" fill-opacity=".75"/><text x="450" y="330" text-anchor="middle" fill="#e2e8f0" font-family="Arial,sans-serif" font-size="30">' + safeLabel + '</text><text x="450" y="372" text-anchor="middle" fill="#94a3b8" font-family="Arial,sans-serif" font-size="19">Image unavailable • guide still works</text></svg>';
  return 'data:image/svg+xml;charset=UTF-8,' + encodeURIComponent(svg).replace(/'/g, '%27');
}

let isOfflineMode = true;
let syncQueue = readStoredJSON("skymate_sync_queue", []);
if (!Array.isArray(syncQueue)) syncQueue = [];
let quizPoints = 0;

function getActiveData() {
  return destinations[currentDestination] || tokyoData;
}

// Module 5: Planner & Itinerary State
let currentPlannerDay = 1;
let plannerData = readStoredJSON("skymate_planner_days", null) || {
  1: {
    title: "Traditional Tokyo & Asakusa",
    sub: "Day 1 • Cultural Landmarks & Heritage",
    stops: [
      { id: "s1", time: "09:00 AM", title: "Sensō-ji Temple & Kaminarimon", category: "Temple", notes: "Arrive early before crowds; draw ¥100 Omikuji fortune.", done: false, img: "images/sensoji-pagoda.jpg" },
      { id: "s2", time: "11:30 AM", title: "Nakamise Dori Street Food Crawl", category: "Snacks", notes: "Try melonpan and sweet red bean cakes near the thunder gate.", done: false, img: "https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=300&q=80" },
      { id: "s3", time: "02:00 PM", title: "Sumida River Promenade Stroll", category: "Sightseeing", notes: "Scenic walk towards Asakusa pier with Skytree skyline view.", done: false, img: "images/tokyo-skytree.jpg" }
    ]
  },
  2: {
    title: "Harajuku & Shibuya Scramble",
    sub: "Day 2 • Modern Urban & Youth Culture",
    stops: [
      { id: "s4", time: "10:00 AM", title: "Meiji Jingu Shrine & Forest", category: "Nature", notes: "Tranquil stroll through the shrine forest.", done: false, img: "images/meiji-jingu-illustration.svg" },
      { id: "s5", time: "01:30 PM", title: "Takeshita Street Shopping & Crepes", category: "Fashion", notes: "Explore vibrant youth culture and Marion crepes.", done: false, img: "https://images.unsplash.com/photo-1534447677768-be436bb09401?w=300&q=80" },
      { id: "s6", time: "06:00 PM", title: "Shibuya Crossing & Shibuya Sky", category: "Iconic", notes: "Watch the crossing from a safe viewpoint; check observation deck hours and tickets.", done: false, img: "images/shibuya-crossing-illustration.svg" }
    ]
  },
  3: {
    title: "Tsukiji Market & Akihabara Tech",
    sub: "Day 3 • Gastronomy & Subculture",
    stops: [
      { id: "s7", time: "08:30 AM", title: "Tsukiji Outer Market Seafood Feast", category: "Food", notes: "Fresh kaisendon sashimi bowls and tamagoyaki rolled omelets.", done: false, img: "images/tsukiji-market.jpg" },
      { id: "s8", time: "01:00 PM", title: "Akihabara Electric Town & Arcades", category: "Gaming", notes: "Explore Radio Kaikan and multi-floor retro video game arcades.", done: false, img: "images/akihabara-night.jpg" },
      { id: "s9", time: "07:30 PM", title: "Solo Ramen Booth at Ichiran", category: "Dinner", notes: "Customizable broth and a solo dining setup; check local hours.", done: false, img: "" }
    ]
  }
};

if (!isValidPlannerData(plannerData)) {
  plannerData = createEmptyPlannerData("Tokyo");
}

let checklistItems = readStoredJSON("skymate_checklist", null) || [
  { id: "c1", text: "Check passport validity and destination entry rules", done: false },
  { id: "c2", text: "Save bookings and key addresses for offline access", done: false },
  { id: "c3", text: "Check travel insurance and local emergency contacts", done: false },
  { id: "c4", text: "Pack required medication and prescriptions", done: false },
  { id: "c5", text: "Pack a compatible charger and power adapter", done: false },
  { id: "c6", text: "Bring a backup payment method", done: false }
];
if (!Array.isArray(checklistItems)) checklistItems = [];
checklistItems = checklistItems.filter((item) => item && typeof item.id === "string" && typeof item.text === "string" && typeof item.done === "boolean");

window.addEventListener("DOMContentLoaded", async () => {
  await loadPackageData();
  restoreCustomTripDrafts();
  const savedDestination = readStoredText("skymate_active_destination");
  if (destinations[savedDestination] && savedDestination !== currentDestination) {
    changeActiveDestination(savedDestination);
  } else if (savedDestination === currentDestination) {
    const savedPlan = readStoredJSON(`skymate_planner_days_${savedDestination}`, null);
    if (isValidPlannerData(savedPlan)) plannerData = savedPlan;
    loadPlannerNotes();
  }
  renderLandmarks();
  renderFoods();
  renderPhrases();
  renderQuiz();
  renderEtiquette();
  renderHotels();
  renderAirports();
  populateTransitCalculator();
  renderCurrencyTab();
  initPlannerMap();
  initPWAInstall();
  renderPlannerDay(1);
  renderChecklist();
  loadPlannerNotes();
  updateSyncBadge();
  initOfflineSupport();

  // SkyMate sync mode toggle; it does not change device network settings.
  const toggleBtn = document.getElementById("airplaneToggle");
  const label = document.getElementById("airplaneLabel");
  toggleBtn.addEventListener("click", () => {
    isOfflineMode = !isOfflineMode;
    if (isOfflineMode) {
      toggleBtn.classList.remove("text-slate-300");
      toggleBtn.classList.add("text-emerald-300", "border-emerald-400/40");
      label.textContent = "Sync paused";
    } else {
      toggleBtn.classList.add("text-slate-300");
      toggleBtn.classList.remove("text-emerald-300", "border-emerald-400/40");
      label.textContent = "Sync enabled";
      flushSyncQueue();
    }
  });
});

async function loadPackageData() {
  tokyoData = {
    overview: {
      tagline: "The neon-lit metropolis where ancient tradition embraces the futuristic horizon.",
      currency: "Japanese Yen (¥) - Zero Tipping",
      emergency: "Police: 110 | Ambulance: 119",
      etiquette: [
        "Stand on the left side of escalators in Tokyo (walk on the right).",
        "Keep your phone on silent mode ('manner mode') on trains.",
        "Do not stick chopsticks vertically into rice (resembles funeral incense rituals).",
        "Do not walk and eat at the same time in busy public streets."
      ]
    },
    landmarks: [
      {
        id: "sensoji_temple",
        name: "Sensō-ji Temple",
        local_name: "浅草寺",
        neighborhood: "Asakusa",
        category: "Historical & Religious",
        rating: "4.9",
        reviews: "14.2k",
        image: "images/sensoji-pagoda.jpg",
        description: "Tokyo's oldest Buddhist temple founded in 645 AD. The iconic Kaminarimon thunder gate leads into Nakamise shopping street.",
        tips: "Visit early before 8 AM or after sunset. Draw an Omikuji fortune for ¥100."
      },
      {
        id: "shibuya_crossing",
        name: "Shibuya Scramble Crossing",
        local_name: "渋谷スクランブル交差点",
        neighborhood: "Shibuya",
        category: "Modern & Urban",
        rating: "4.8",
        reviews: "22.5k",
        image: "images/shibuya-crossing-illustration.svg",
        description: "The busiest pedestrian intersection in the world, with up to 3,000 people crossing simultaneously under towering digital video screens.",
        tips: "Best overhead view from Shibuya Sky observation deck or Tsutaya building."
      },
      {
        id: "meiji_shrine",
        name: "Meiji Jingu Shrine",
        local_name: "明治神宮",
        neighborhood: "Harajuku / Shibuya",
        category: "Spiritual & Nature",
        rating: "4.9",
        reviews: "11.8k",
        image: "images/meiji-jingu-illustration.svg",
        description: "A tranquil Shinto shrine nestled inside a 170-acre forest of over 100,000 evergreen trees donated from across Japan.",
        tips: "Rinse hands at the Temizuya water pavilion before entering."
      },
      {
        id: "akihabara_electric",
        name: "Akihabara Electric Town",
        local_name: "秋葉原",
        neighborhood: "Akihabara",
        category: "Anime & Pop Culture",
        rating: "4.7",
        reviews: "18.1k",
        image: "images/akihabara-night.jpg",
        description: "The world epicenter of anime, manga, gaming, electronic hobbyists, and multistory retro arcades.",
        tips: "Radio Kaikan and Mandarake Complex are treasure troves for retro collectors."
      },
      {
        id: "tsukiji_outer_market",
        name: "Tsukiji Outer Market",
        local_name: "築地場外市場",
        neighborhood: "Chuo",
        category: "Food & Market",
        rating: "4.8",
        reviews: "9.4k",
        image: "images/tsukiji-market.jpg",
        description: "A bustling labyrinth of narrow alleys packed with street vendors, sushi counters, and wholesale seafood merchants.",
        tips: "Arrive around 8:00 AM for fresh sashimi rice bowls and rolled tamagoyaki omelets."
      },
        {
          id: "tokyo_skytree",
          name: "Tokyo Skytree",
          local_name: "東京スカイツリー",
          neighborhood: "Oshiage",
          category: "Observation Tower",
          image: "images/tokyo-skytree.jpg",
          description: "A 634-meter broadcasting and observation tower with views across Tokyo and, on clear days, Mount Fuji.",
          tips: "Check visibility and book deck entry ahead for sunset or weekends."
        }
    ],
    foods: [
      {
        id: "ramen",
        name: "Ramen",
        local_name: "ラーメン",
        category: "Noodles",
        price: "¥800 - ¥1,500",
        rating: "4.9",
        image: "https://images.unsplash.com/photo-1569718212165-3a8278d5f624?w=600&q=80",
        description: "Springy wheat noodles in rich tonkotsu pork bone or shoyu broth topped with chashu pork and seasoned egg.",
        where: "Ichiran (solo dining booths), Afuri, or Rokurinsha in Tokyo Station."
      },
      {
        id: "sushi",
        name: "Edomae Sushi",
        local_name: "江戸前寿司",
        category: "Seafood",
        price: "¥1,500 - ¥10,000+",
        rating: "5.0",
        image: "https://images.unsplash.com/photo-1579871494447-9811cf80d66c?w=600&q=80",
        description: "Tokyo-style nigiri: fresh cured fish lightly marinated over warm seasoned vinegared rice.",
        where: "Tsukiji Outer Market sushi stalls or conveyor belt sushi (Kura Sushi / Sushiro)."
      },
      {
        id: "yakitori",
        name: "Yakitori",
        local_name: "焼き鳥",
        category: "Skewers / Izakaya",
        price: "¥150 - ¥350 per skewer",
        rating: "4.8",
        image: "https://images.unsplash.com/photo-1532550907401-a500c9a57435?w=600&q=80",
        description: "Bite-sized chicken cuts skewered and grilled over charcoal, seasoned with sweet tare or sea salt.",
        where: "Omoide Yokocho (Memory Lane) in Shinjuku or Yurakucho train tracks."
      },
        {
          id: "tempura",
          name: "Tempura",
          local_name: "天ぷら",
          category: "Seafood & Vegetables",
          price: "Varies by venue",
          image: "https://images.unsplash.com/photo-1779443942390-1257e05015f5?auto=format&fit=crop&fm=jpg&q=75&w=900",
          description: "Seafood and seasonal vegetables lightly battered and fried, often served with dipping sauce or rice.",
          where: "Try a set meal near Asakusa or a counter restaurant in Ginza."
        }
    ],
    phrases: [
      { en: "Thank you very much", jp: "ありがとうございます", romaji: "Arigatou gozaimasu", tip: "Polite form used when paying, receiving food, or asking for help." },
      { en: "Excuse me / Sorry", jp: "すみません", romaji: "Sumimasen", tip: "Universal phrase: get waiter attention or apologize." },
      { en: "How much is this?", jp: "これはいくらですか？", romaji: "Kore wa ikura desu ka?", tip: "Point at an item in a store or market." },
      { en: "Where is the station?", jp: "駅はどこですか？", romaji: "Eki wa doko desu ka?", tip: "Replace 'Eki' with 'Toire' for restroom." },
      { en: "What do you recommend?", jp: "おすすめは何ですか？", romaji: "Osusume wa nan desu ka?", tip: "Great for ordering at izakayas without English menus." }
    ],
    quizzes: [
      {
        id: "q1",
        question: "What is the customary rule regarding tipping at restaurants in Tokyo?",
        options: ["Tip 15-20% on credit cards", "Tip cash only into the server's hand", "No tipping; service is built-in", "Tip ¥500 minimum"],
        correct: 2,
        exp: "Tipping is not practiced in Japan and can cause confusion."
      },
      {
        id: "q2",
        question: "Which Tokyo neighborhood is known worldwide as the hub for anime, manga, and retro gaming?",
        options: ["Ginza", "Akihabara", "Roppongi", "Asakusa"],
        correct: 1,
        exp: "Akihabara (Electric Town) is the global epicenter for anime and gaming subculture."
      },
      {
        id: "q3",
        question: "When riding an escalator in Tokyo, on which side do pedestrians stand to let people walk past?",
        options: ["Left side", "Right side", "Middle only", "Either side"],
        correct: 0,
        exp: "In Tokyo, stand on the left. In Osaka, people stand on the right!"
      }
    ],
    airports: [
      {
        id: "hnd_haneda",
        name: "Tokyo International Airport (Haneda)",
        code: "HND",
        distance_to_center: "18 km (Closest to Central Tokyo)",
        express_train: "Tokyo Monorail to Hamamatsucho (13 mins, ¥500) or Keikyu Airport Line to Shinagawa (11 mins, ¥300).",
        taxi_estimate: "¥6,000 - ¥9,000 (~$40-$60, 25-35 mins)",
        arrival_tips: "Add digital Suica to Apple/Google Wallet before landing. Baggage delivery desks (Yamato) in T3 send heavy luggage to your hotel for ¥2,000."
      },
      {
        id: "nrt_narita",
        name: "Narita International Airport",
        code: "NRT",
        distance_to_center: "65 km east of Tokyo",
        express_train: "JR Narita Express (N'EX) to Tokyo/Shinjuku (55 mins, ¥3,070) or Keisei Skyliner to Nippori/Ueno (36 mins, ¥2,570).",
        taxi_estimate: "¥25,000 - ¥32,000 (~$170-$220, avoid due to high expressway tolls)",
        arrival_tips: "Airport Limousine Bus is great if carrying multiple bags—drops directly at major hotel lobbies in Shinjuku/Roppongi for ¥3,200."
      }
    ],
    hotels: [
      {
        id: "park_hyatt_tokyo",
        name: "Park Hyatt Tokyo",
        neighborhood: "Shinjuku",
        tier: "Luxury Icon • 5-Star",
        price_night: "¥85,000 - ¥140,000 ($550 - $900)",
        rating: 4.9,
        image: "images/shinjuku-hotel-illustration.svg",
        airport_distance: "18 km from Haneda (25m taxi) | 75 km from Narita (90m Limousine Bus)",
        nearest_transit: "JR Shinjuku Station (South Exit) or Tochomae Station",
        description: "Famed luxury sanctuary occupying top floors of Shinjuku Park Tower with Mount Fuji views and the 52nd-floor New York Grill.",
        tips: "Airport Limousine Bus from Haneda or Narita drops you off right at the front lobby."
      },
      {
        id: "hotel_gracery_shinjuku",
        name: "Hotel Gracery Shinjuku (Godzilla Hotel)",
        neighborhood: "Kabukicho, Shinjuku",
        tier: "Pop Culture Hub • 4-Star",
        price_night: "¥22,000 - ¥45,000 ($140 - $290)",
        rating: 4.7,
        image: "images/shinjuku-hotel-illustration.svg",
        airport_distance: "19 km from Haneda (30m) | 72 km from Narita (60m via N'EX)",
        nearest_transit: "Seibu-Shinjuku Station (3m walk) or JR Shinjuku (5m walk)",
        description: "Iconic modern skyscraper with a life-size roaring Godzilla head on the 8th-floor terrace overlooking Kabukicho's neon entertainment district.",
        tips: "Request high-floor rooms facing east for stunning Tokyo skyline views and quiet sound insulation."
      },
      {
        id: "nine_hours_capsule",
        name: "Nine Hours Capsule Hotel (9h)",
        neighborhood: "Ningyocho & Shinjuku",
        tier: "Futuristic Pod Budget • $",
        price_night: "¥5,500 - ¥9,800 ($35 - $65)",
        rating: 4.6,
        image: "images/nine-hours-pod.svg",
        airport_distance: "16 km from Haneda (25m via Asakusa Line) | 60 km from Narita (50m Keisei Skyliner)",
        nearest_transit: "Ningyocho Station (Exit A6, 1 min walk)",
        description: "Ultra-sleek cyberpunk sleeping pods designed around 1h shower + 7h sleep + 1h rest. Clean, silent, with sleep sensor reporting.",
        tips: "Great for solo travelers; secure luggage lockers provided."
      },
      {
        id: "royal_park_haneda",
        name: "The Royal Park Hotel Tokyo Haneda",
        neighborhood: "Haneda Airport Terminal 3",
        tier: "Direct Transit Hotel • 4-Star",
        price_night: "¥26,000 - ¥48,000 ($170 - $310)",
        rating: 4.8,
        image: "images/haneda-hotel.svg",
        airport_distance: "0 km (Directly connected to Haneda T3 International Departures)",
        nearest_transit: "Haneda Airport Terminal 3 Station (Monorail & Keikyu Line)",
        description: "Integrated directly into Terminal 3. Step off your flight and check straight into a quiet luxury bed without taking any trains or taxis.",
        tips: "Perfect for late night arrivals or early morning domestic transfers to Kyoto or Hokkaido."
      }
    ]
  };

  parisData = {
    destination: "Paris",
    country: "France",
    flight: "Flight AF-225 • Delhi → Paris (CDG)",
    packageId: "paris_fr_v1",
    tipping: "Round up €1-2 (Service Compris)",
    timezone: "CET (UTC+1)",
    emergency: "112 / 17 (Police)",
    hero: {
      title: "Paris, France",
      tagline: "The City of Light where timeless art, romantic boulevards, and culinary masteries converge.",
      bg: "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=1600&q=80"
    },
    overview: {
      tagline: "The City of Light where timeless art, romantic boulevards, and culinary masteries converge.",
      currency: "Euro (€) - Service Compris",
      emergency: "Universal: 112 | Police: 17 | SAMU: 15",
      etiquette: [
        "Always greet shopkeepers with 'Bonjour Madame/Monsieur' immediately upon entering.",
        "Keep voice levels moderate on metro trains and in cozy bistro dining rooms.",
        "Do not ask for ice cubes in fine wine or request food substitutions.",
        "Take your time at meals—waiters will not bring the bill ('l'addition') until asked."
      ]
    },
    landmarks: [
      {
        id: "eiffel_tower",
        name: "Eiffel Tower (Tour Eiffel)",
        local_name: "La Tour Eiffel",
        neighborhood: "7th Arrondissement",
        category: "Iconic Monument",
        rating: "4.9",
        reviews: "32.1k",
        image: "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=600&q=80",
        description: "Gustave Eiffel's 330-meter wrought-iron lattice tower built for the 1889 World's Fair.",
        tips: "Sparkles for 5 minutes at the top of every hour after sunset until 1:00 AM."
      },
      {
        id: "louvre_museum",
        name: "Louvre Museum (Musée du Louvre)",
        local_name: "Musée du Louvre",
        neighborhood: "1st Arrondissement",
        category: "Art & History",
        rating: "4.9",
        reviews: "45.8k",
        image: "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=600&q=80",
        description: "The world's largest art museum housing over 35,000 works, including Leonardo's Mona Lisa.",
        tips: "Use the Carrousel du Louvre underground mall entrance to bypass long pyramid lines."
      },
      {
        id: "montmartre_sacre_coeur",
        name: "Sacré-Cœur & Montmartre",
        local_name: "Basilique du Sacré-Cœur",
        neighborhood: "18th Arrondissement",
        category: "Scenic & Bohemian",
        rating: "4.8",
        reviews: "19.3k",
        image: "https://images.unsplash.com/photo-1549144511-f099e773c147?w=600&q=80",
        description: "Roman-Byzantine white basilica perched atop Montmartre hill with panoramic views across Paris.",
        tips: "Visit Place du Tertre behind the basilica to see street portrait painters."
      },
      {
        id: "notre_dame_cathedral",
        name: "Notre-Dame Cathedral",
        local_name: "Cathédrale Notre-Dame",
        neighborhood: "Île de la Cité",
        category: "Gothic Architecture",
        rating: "4.8",
        reviews: "26.4k",
        image: "https://images.unsplash.com/photo-1478358161113-b0e11994a36b?w=600&q=80",
        description: "Masterpiece of French Gothic architecture dating back to 1163, on an island in the Seine.",
        tips: "Walk to Square Jean XXIII behind the cathedral for scenic river photo angles."
      },
      {
        id: "arc_de_triomphe",
        name: "Arc de Triomphe",
        local_name: "Arc de Triomphe de l'Étoile",
        neighborhood: "Champs-Élysées",
        category: "Monument",
        rating: "4.7",
        reviews: "21.0k",
        image: "https://images.unsplash.com/photo-1509356843151-3e7d96241e11?w=600&q=80",
        description: "Monumental arch commissioned by Napoleon in 1806 with the Tomb of the Unknown Soldier beneath.",
        tips: "Use the underground pedestrian tunnel from Champs-Élysées—never try crossing the traffic circle!"
      },
        {
          id: "musee_orsay",
          name: "Musée d’Orsay",
          local_name: "Musée d’Orsay",
          neighborhood: "7th Arrondissement",
          category: "Art Museum",
          image: "https://images.unsplash.com/photo-1754428853372-80a1eaae6172?auto=format&fit=crop&w=900&q=80",
          description: "A former Beaux-Arts railway station on the Seine, now known for its Impressionist collection.",
          tips: "Check timed-entry and opening information; allow time for the upper-floor galleries."
        }
    ],
    foods: [
      {
        id: "croissant",
        name: "Croissant & Pain au Chocolat",
        local_name: "Viennoiseries",
        category: "Pastry / Breakfast",
        price: "€1.20 - €2.50",
        rating: "4.9",
        image: "https://images.unsplash.com/photo-1555507036-ab1f4038808a?w=600&q=80",
        description: "Layered, buttery, flaky crescent pastry baked fresh every morning in artisanal boulangeries.",
        where: "Du Pain et des Idées (10th) or Mamiche (9th). Look for 'Artisan Boulanger' signs."
      },
      {
        id: "boeuf_bourguignon",
        name: "Boeuf Bourguignon",
        local_name: "Bœuf Bourguignon",
        category: "Bistro Classic",
        price: "€12 - €22",
        rating: "4.8",
        image: "https://images.unsplash.com/photo-1534939561126-855b8675edd7?w=600&q=80",
        description: "Tender beef braised slowly in red Burgundy wine with carrots, mushrooms, and pearl onions.",
        where: "Traditional Parisian bouillons like Bouillon Pigalle or Bouillon Chartier."
      },
      {
        id: "macarons",
        name: "Parisian Macarons",
        local_name: "Macarons Parisiens",
        category: "Confectionery",
        price: "€2.80 - €3.50 per piece",
        rating: "4.9",
        image: "https://images.unsplash.com/photo-1569864358642-9d1684040f43?w=600&q=80",
        description: "Delicate meringue-based almond cookies filled with ganache, buttercream, or fruit puree.",
        where: "Pierre Hermé (innovative flavors like Ispahan rose-lychee) or Maison Ladurée."
      },
        {
          id: "french_onion_soup",
          name: "French Onion Soup",
          local_name: "Soupe à l’oignon gratinée",
          category: "Bistro Classic",
          price: "Varies by venue",
          image: "https://media-cdn.tripadvisor.com/media/attractions-splice-spp-720x480/r/33/c3/d9/4e/caption.jpg",
          description: "Slow-cooked onions in savory broth, usually served with toasted bread and melted cheese.",
          where: "Look for it on traditional bistro menus; recipes and portions vary."
        }
    ],
    phrases: [
      { en: "Hello / Good day", jp: "Bonjour", romaji: "Bohn-zhoor", tip: "Golden rule: Say this immediately upon entering any shop before speaking." },
      { en: "Please", jp: "S'il vous plaît", romaji: "Seel voo play", tip: "Universal polite form." },
      { en: "Thank you very much", jp: "Merci beaucoup", romaji: "Mair-see boh-koo", tip: "Polite gratitude when receiving food or service." },
      { en: "The bill, please", jp: "L'addition, s'il vous plaît", romaji: "Lah-dee-syohn, seel voo play", tip: "French servers will never bring your bill until requested." },
      { en: "Do you speak English?", jp: "Parlez-vous anglais ?", romaji: "Par-lay voo ahn-glay?", tip: "Always ask politely in French first; locals appreciate the effort!" }
    ],
    quizzes: [
      {
        id: "qp1",
        question: "What is the customary etiquette rule when entering any shop or bakery in Paris?",
        options: ["Wave silently to the staff", "Say 'Bonjour' immediately before speaking or browsing", "Pick up produce directly", "Ask immediately if they speak English"],
        correct: 1,
        exp: "In French culture, saying 'Bonjour' upon entering is the foundation of basic politeness."
      },
      {
        id: "qp2",
        question: "How do tipping customs work in Parisian cafes and restaurants?",
        options: ["Tip 20% on all card payments", "Service is legally included; rounding up €1-2 is customary", "Tipping is strictly illegal", "Tip in foreign currency only"],
        correct: 1,
        exp: "Service is included by law in France ('service compris'). A few spare coins is a nice gesture."
      },
      {
        id: "qp3",
        question: "Which river flows through the historical heart of Paris, dividing the Left and Right Banks?",
        options: ["The Rhine", "The Danube", "The Seine", "The Thames"],
        correct: 2,
        exp: "The Seine River divides Paris into the Rive Droite (Right Bank) and Rive Gauche (Left Bank)."
      }
    ],
    airports: [
      {
        id: "cdg_paris",
        name: "Paris Charles de Gaulle Airport",
        code: "CDG",
        distance_to_center: "25 km northeast of Paris",
        express_train: "RER B commuter train to Gare du Nord & Châtelet-Les Halles (35 mins, €11.80).",
        taxi_estimate: "Official legal flat rates: €56 to Right Bank / €65 to Left Bank.",
        arrival_tips: "NEVER accept rides from solicitors saying 'Taxi, Paris?' inside terminal hallways; only join the official outside taxi queue with luminous rooftop lights."
      },
      {
        id: "ory_paris",
        name: "Paris Orly Airport",
        code: "ORY",
        distance_to_center: "14 km south of Paris",
        express_train: "Metro Line 14 extension direct to Châtelet / Gare de Lyon (25 mins, €10.30).",
        taxi_estimate: "Official legal flat rates: €36 to Left Bank / €44 to Right Bank.",
        arrival_tips: "Metro Line 14 is fully automated, driverless, and by far the fastest way into central Paris without traffic delays."
      }
    ],
    hotels: [
      {
        id: "the_hoxton_paris",
        name: "The Hoxton, Paris",
        neighborhood: "2nd Arrondissement (Sentier / Bourse)",
        tier: "Boutique Design • 4-Star",
        price_night: "€240 - €420 ($260 - $450)",
        rating: 4.8,
        image: "https://images.unsplash.com/photo-1549294413-26f195200c16?w=600&q=80",
        airport_distance: "26 km from CDG (40m via RER B to Châtelet or €56 flat taxi)",
        nearest_transit: "Grands Boulevards (Line 8 & 9) or Bonne Nouvelle",
        description: "An 18th-century grand hôtel particulier featuring courtyards, spiral staircases, and vibrant cocktail bar in Paris's thriving foodie quarter.",
        tips: "Request a room on the courtyard side for complete pin-drop quiet in the heart of the city."
      },
      {
        id: "citizenm_champs_elysees",
        name: "citizenM Paris Champs-Élysées",
        neighborhood: "8th Arrondissement (Champs-Élysées)",
        tier: "Modern Tech Luxury • 4-Star",
        price_night: "€170 - €290 ($180 - $310)",
        rating: 4.7,
        image: "https://images.unsplash.com/photo-1590490360182-c33d57733427?w=600&q=80",
        airport_distance: "28 km from CDG (45m via RER B + RER A) | 20 km from ORY",
        nearest_transit: "Franklin D. Roosevelt (Line 1 & 9, 2 min walk)",
        description: "Smart luxury with tablet MoodPad lighting, power rain showers, super king beds, and rooftop terrace steps from the Arc de Triomphe.",
        tips: "Take Metro Line 1 directly from your doorstep to the Louvre and Tuileries Garden in 8 minutes."
      },
      {
        id: "hotel_grands_hommes",
        name: "Hôtel des Grands Hommes",
        neighborhood: "5th Arrondissement (Latin Quarter)",
        tier: "Romantic Neoclassical • 3-Star",
        price_night: "€140 - €230 ($150 - $250)",
        rating: 4.7,
        image: "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=600&q=80",
        airport_distance: "16 km from ORY (25m taxi) | 30 km from CDG (40m via RER B to Luxembourg)",
        nearest_transit: "RER B Luxembourg Station or Cardinal Lemoine (Line 10)",
        description: "Historic boutique property situated directly in front of the monumental Panthéon in the literary heart of Paris.",
        tips: "Book a 5th or 6th-floor balcony room for morning coffee with views of the Panthéon dome."
      },
      {
        id: "citizenm_cdg_airport",
        name: "citizenM Paris Charles de Gaulle Airport",
        neighborhood: "CDG Terminal 3 Roissypole",
        tier: "Airport Transit • 4-Star",
        price_night: "€110 - €190 ($120 - $200)",
        rating: 4.8,
        image: "https://images.unsplash.com/photo-1571896349842-33c89424de2d?w=600&q=80",
        airport_distance: "0.3 km from CDG Terminal 3 (3-minute covered walk from CDGVAL airport train)",
        nearest_transit: "Aéroport Charles de Gaulle 1 (RER B & CDGVAL shuttle)",
        description: "Ultra-convenient transit base connected to all CDG terminals via free 24/7 automated CDGVAL shuttle. Soundproof windows with plush bedding.",
        tips: "Ideal for overnight flight stopovers or crack-of-dawn morning flights from CDG."
      }
    ]
  };

  destinations = {
    tokyo: tokyoData,
    paris: parisData,
    nyc: {
      destination: "New York City",
      country: "USA",
      flight: "Flight UA-83 • London → New York (JFK)",
      packageId: "nyc_us_v1",
      tipping: "18% - 22% Expected",
      timezone: "EST (UTC-5)",
      emergency: "911 (Police / Fire / EMS)",
      hero: {
        title: "New York City, USA",
        tagline: "The city that never sleeps, defined by towering skylines, Broadway, and five distinct boroughs.",
        bg: "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=1600&q=80"
      },
      overview: {
        tagline: "The cultural, financial, and media capital of the world.",
        currency: "US Dollar ($) - High Tipping Culture",
        emergency: "911 (All emergencies)",
        etiquette: [
          "Always tip 18% to 22% in restaurants, bars, and yellow cabs.",
          "Keep walking on the right on sidewalks; do not stop abruptly in the middle of pedestrian lanes.",
          "Stand on the right side of subway escalators so rush-hour commuters can pass on the left.",
          "Swipe OMNY with your contactless card or Apple/Google Pay at all subway turnstiles."
        ]
      },
      landmarks: [
        {
          id: "statue_of_liberty",
          name: "Statue of Liberty & Ellis Island",
          local_name: "Lady Liberty",
          neighborhood: "New York Harbor",
          category: "Historical Monument",
          rating: "4.8",
          reviews: "54.2k",
          image: "https://images.unsplash.com/photo-1575574657922-6de2aa2e6937?auto=format&fit=crop&w=900&q=80",
          description: "Iconic neoclassical sculpture gifted by France in 1886, welcoming millions of immigrants.",
          tips: "Take the free Staten Island Ferry for stunning skyline views without paying tour boat fees."
        },
        {
          id: "central_park",
          name: "Central Park",
          local_name: "Central Park",
          neighborhood: "Manhattan",
          category: "Urban Park",
          rating: "4.9",
          reviews: "68.9k",
          image: "https://images.unsplash.com/photo-1663838015110-1bfe6021d778?auto=format&fit=crop&w=900&q=80",
          description: "843-acre green oasis featuring Bethesda Terrace, Bow Bridge, and the Great Lawn.",
          tips: "Rent a Citi Bike to circle the 6-mile park loop, or visit Strawberry Fields memorial."
        },
        {
          id: "brooklyn_bridge",
          name: "Brooklyn Bridge",
          local_name: "Brooklyn Bridge",
          neighborhood: "Lower Manhattan to DUMBO",
          category: "Historic Bridge",
          rating: "4.8",
          reviews: "41.5k",
          image: "https://images.unsplash.com/photo-1518391846015-55a9cc003b25?w=600&q=80",
          description: "Neo-Gothic suspension bridge completed in 1883 connecting Manhattan to Brooklyn.",
          tips: "Walk from Brooklyn towards Manhattan at golden hour for the best sunset skyline photos."
        },
        {
          id: "high_line",
          name: "The High Line",
          local_name: "High Line",
          neighborhood: "Chelsea / Meatpacking District",
          category: "Elevated Park",
          image: "https://images.ctfassets.net/1aemqu6a6t65/7AwUBtbiTxRUq1xWx4YUJf/b2b6a7abe1cf087e7eb5c860126fad76/thehighline_brittanypetronella0065?h=800&q=75&w=1200",
          description: "A public park built on a former elevated rail line, with planted paths, public art, and city views.",
          tips: "Use numbered access points and check current park hours before visiting."
        }
      ],
      foods: [
        {
          id: "nyc_pizza",
          name: "Classic New York Style Pizza",
          local_name: "NY Slice",
          category: "Street Eats",
          price: "$3 - $5 per slice",
          rating: "4.9",
          image: "https://images.unsplash.com/photo-1513104890138-7c749659a591?w=600&q=80",
          description: "Wide, thin-crust, foldable slices topped with marinara sauce and whole-milk mozzarella cheese.",
          where: "Joe's Pizza (Greenwich Village) or Scarr's Pizza (Lower East Side)."
        },
        {
          id: "nyc_bagel",
          name: "New York Bagel with Lox",
          local_name: "Bagel & Schmear",
          category: "Breakfast",
          price: "$4 - $14",
          rating: "4.8",
          image: "https://images.unsplash.com/photo-1588137378633-dea1336ce1e2?w=600&q=80",
          description: "Boiled and baked malted bagels with cream cheese, smoked salmon (lox), capers, and red onion.",
          where: "Ess-a-Bagel or Russ & Daughters in Lower East Side."
        },
        {
          id: "pastrami_on_rye",
          name: "Pastrami on Rye",
          local_name: "New York deli sandwich",
          category: "Deli Classic",
          price: "Varies by deli",
          image: "https://www.foodinspiration.com/img/userfiles/files/NYC-5.jpg",
          description: "A classic deli sandwich with spiced sliced pastrami on rye, often served with mustard and pickles.",
          where: "Lower East Side delis are known for this New York staple."
        }
      ],
      phrases: [
        { en: "Regular Coffee", jp: "Coffee with milk and sugar", romaji: "In NYC diners, 'regular' means milk + 2 sugars", tip: "NYC diner slang." },
        { en: "To-go or For Here?", jp: "Takeout or dine-in?", romaji: "Asked at every deli counter", tip: "Order at the bodega counter." },
        { en: "Subway directions", jp: "Is this Uptown or Downtown?", romaji: "Manhattan subway navigation tip", tip: "North is Uptown, South is Downtown." }
      ],
      quizzes: [
        {
          id: "q_nyc_1",
          question: "What is the customary tipping rate at seated restaurants in New York City?",
          options: ["No tipping", "5-10%", "18-22%", "Only round up change"],
          correct: 2,
          exp: "In New York, 18% to 22% is the standard expectation for restaurant service."
        }
      ],
      airports: [
        {
          id: "jfk_nyc",
          name: "John F. Kennedy International Airport",
          code: "JFK",
          distance_to_center: "26 km southeast of Midtown Manhattan",
          express_train: "AirTrain ($8.50) + Long Island Rail Road (LIRR) to Grand Central or Penn Station (35 mins total, $5-$11 off-peak) or E subway line.",
          taxi_estimate: "Official Yellow Cab flat rate to Manhattan: $70.00 + $2.50 peak surcharge + tolls and tip (~$95-$105 total).",
          arrival_tips: "Tap your phone or credit card at OMNY gates when exiting the AirTrain; ignore unlicensed drivers calling out 'Taxi?' in the terminal."
        },
        {
          id: "lga_nyc",
          name: "LaGuardia Airport",
          code: "LGA",
          distance_to_center: "15 km east of Midtown Manhattan",
          express_train: "Free Q70-SBS LaGuardia Link bus direct to Jackson Heights subway hub (10 mins, free transfer to E/F/7 subway trains).",
          taxi_estimate: "Metered taxi to Midtown: $45 - $65 (plus tolls and 20% tip).",
          arrival_tips: "LaGuardia was recently rebuilt and Terminal B is rated among the best in North America. The free Q70 bus is the fastest and cheapest route into Manhattan."
        }
      ],
      hotels: [
        {
          id: "citizenm_bowery",
          name: "citizenM New York Bowery",
          neighborhood: "Lower East Side / Bowery",
          tier: "Modern Tech Boutique • 4-Star",
          price_night: "$220 - $380",
          rating: 4.8,
          image: "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?w=600&q=80",
          airport_distance: "22 km from JFK (45m via AirTrain + J train to Bowery Station) | 16 km from LGA",
          nearest_transit: "Bowery Station (J/Z trains, 1m walk) or Grand St (B/D trains)",
          description: "Tallest modular hotel in the world featuring CloudM 360-degree rooftop bar overlooking the Manhattan skyline, MoodPad room controls, and XL king beds.",
          tips: "Head up to the CloudM rooftop bar at sunset for panoramic views without paying $40 observation deck fees."
        },
        {
          id: "arlo_midtown",
          name: "Arlo Midtown Manhattan",
          neighborhood: "Hell's Kitchen / Midtown West",
          tier: "Design Lifestyle • 4-Star",
          price_night: "$240 - $420",
          rating: 4.7,
          image: "https://images.unsplash.com/photo-1566073771259-6a8506099945?w=600&q=80",
          airport_distance: "25 km from JFK (40m via LIRR into Penn Station, then 6m walk) | 15 km from LGA",
          nearest_transit: "34th St - Penn Station (A/C/E, 1/2/3 lines, 5m walk)",
          description: "Chic Midtown hub with sunlit outdoor terraces, artisan coffee shop, and walking access to Broadway theaters and High Line park.",
          tips: "Request a room above the 18th floor for quiet nights away from Midtown street sirens."
        },
        {
          id: "pod_51",
          name: "Pod 51 Hotel",
          neighborhood: "Midtown East",
          tier: "Smart Micro-Budget • 3-Star",
          price_night: "$120 - $190",
          rating: 4.5,
          image: "https://images.unsplash.com/photo-1590490360182-c33d57733427?w=600&q=80",
          airport_distance: "24 km from JFK (45m direct via E train to Lexington Ave/53rd St) | 14 km from LGA",
          nearest_transit: "Lexington Ave / 51st-53rd St (E/M/6 lines, 2m walk)",
          description: "Efficient, colorful micro-rooms in an ultra-prime location near Rockefeller Center with a leafy rooftop terrace and Clinton Hall beer garden.",
          tips: "Incredible value for solo travelers or budget duos who want Manhattan location at half normal prices."
        },
        {
          id: "twa_hotel_jfk",
          name: "TWA Hotel at JFK Airport",
          neighborhood: "JFK Airport Terminal 5",
          tier: "Iconic Jet-Age Transit • 4-Star",
          price_night: "$280 - $450",
          rating: 4.8,
          image: "https://images.unsplash.com/photo-1590490360182-c33d57733427?w=600&q=80",
          airport_distance: "0 km (Directly connected to JFK Terminal 5 via vintage flight tubes)",
          nearest_transit: "JFK AirTrain (Terminal 5 station)",
          description: "Eero Saarinen's 1962 flight center transformed into a retro masterpiece with a rooftop infinity pool overlooking active jet runways.",
          tips: "If noise is a concern, ask the hotel about room orientation and sound insulation before booking."
        }
      ]
    },
    bali: {
      destination: "Bali",
      country: "Indonesia",
      flight: "Flight GA-882 • Singapore → Bali (DPS)",
      packageId: "bali_id_v1",
      tipping: "5% - 10% Appreciated",
      timezone: "WITA (UTC+8)",
      emergency: "110 (Police) / 118 (Ambulance)",
      hero: {
        title: "Bali, Indonesia",
        tagline: "Island of the Gods: emerald rice terraces, sacred Hindu sea temples, and sunset beaches.",
        bg: "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1600&q=80"
      },
      overview: {
        tagline: "Tropical paradise steeped in Balinese Hindu spirituality.",
        currency: "Indonesian Rupiah (IDR / Rp) - Cash King",
        emergency: "110 (Police) / 118 (Medical)",
        etiquette: [
          "Always wear a sarong and sash when entering any temple (pura).",
          "Never step on daily Canang Sari woven flower offerings placed on sidewalks.",
          "Never touch people's heads or use your left hand to hand over money or food.",
          "Keep cash ready; small warungs and beach stalls rarely accept cards."
        ]
      },
      landmarks: [
        {
          id: "uluwatu_temple",
          name: "Uluwatu Temple (Pura Luhur Uluwatu)",
          local_name: "Pura Luhur Uluwatu",
          neighborhood: "South Kuta (Bukit Peninsula)",
          category: "Cliffside Temple",
          rating: "4.9",
          reviews: "28.5k",
          image: "https://images.unsplash.com/photo-1555400038-63f5ba517a47?w=600&q=80",
          description: "Spectacular sea temple perched on a 70-meter cliff above crashing Indian Ocean waves.",
          tips: "Catch the daily Kecak Fire Dance performance at sunset (6:00 PM). Guard your sunglasses from wild macaques!"
        },
        {
          id: "tegallalang_rice",
          name: "Tegallalang Rice Terraces",
          local_name: "Ceking Tegallalang",
          neighborhood: "Ubud",
          category: "Nature & Culture",
          rating: "4.8",
          reviews: "34.1k",
          image: "https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?w=600&q=80",
          description: "Steep terraced emerald valley utilizing the ancient Subak cooperative irrigation system.",
          tips: "Arrive at sunrise (6:30 AM) to experience the morning mist with zero tourist crowds."
        },
        {
          id: "tanah_lot",
          name: "Tanah Lot Temple",
          local_name: "Pura Tanah Lot",
          neighborhood: "Tabanan",
          category: "Sea Temple",
          image: "https://images.unsplash.com/photo-1734546862643-4a9c4c32d42c?auto=format&fit=crop&w=900&q=80",
          description: "A sea temple on a rocky coastal outcrop, known for its ocean setting and sunset views.",
          tips: "Tide affects access around the rock; dress respectfully and follow local guidance."
        }
      ],
      foods: [
        {
          id: "nasi_goreng",
          name: "Nasi Goreng & Mie Goreng",
          local_name: "Nasi Goreng Spesial",
          category: "Indonesian Classic",
          price: "Rp 25,000 - Rp 60,000 (~$2-$4)",
          rating: "4.9",
          image: "https://images.unsplash.com/photo-1603133872878-684f208fb84b?w=600&q=80",
          description: "Wok-fried rice with sweet kecap manis, shallots, garlic, egg, chicken satay, and crispy prawn crackers.",
          where: "Local warungs (Warung Nia, Warung Babi Guling Ibu Oka in Ubud)."
        },
        {
          id: "sate_lilit",
          name: "Sate Lilit",
          local_name: "Balinese minced satay",
          category: "Balinese Specialty",
          price: "Varies by venue",
          image: "https://www.indonesia.travel/link/a9a718772fbb4d9ab8b83fab0689cafd.aspx",
          description: "Seasoned minced fish or meat wrapped around lemongrass or bamboo skewers and grilled.",
          where: "Look for it in mixed-rice plates and local warungs; ask about allergens."
        }
      ],
      phrases: [
        { en: "Thank you", jp: "Terima kasih", romaji: "Te-ree-mah kah-see", tip: "Universal Indonesian gratitude." },
        { en: "Good morning", jp: "Selamat pagi", romaji: "Seh-lah-mat pah-gee", tip: "Polite morning greeting." },
        { en: "How much is this?", jp: "Berapa harganya?", romaji: "Beh-rah-pah har-nyah?", tip: "Essential for market shopping." }
      ],
      quizzes: [
        {
          id: "q_bali_1",
          question: "What must visitors wear before entering any sacred temple in Bali?",
          options: ["Swimwear", "A traditional sarong and waist sash", "Hiking boots", "White robes only"],
          correct: 1,
          exp: "Covering your legs with a sarong (kain) and wearing a waist sash (selendang) is mandatory at all Balinese temples."
        }
      ]
    },
    rome: {
      destination: "Rome",
      country: "Italy",
      flight: "Flight AZ-608 • London → Rome (FCO)",
      packageId: "rome_it_v1",
      tipping: "1-2 Euros / Coperto included",
      timezone: "CET (UTC+1)",
      emergency: "112 (Universal) / 113 (Police)",
      hero: {
        title: "Rome, Italy",
        tagline: "The Eternal City: gladiators, ancient ruins, renaissance palazzos, and authentic pasta.",
        bg: "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1600&q=80"
      },
      overview: {
        tagline: "An open-air museum filled with three millennia of human history.",
        currency: "Euro (€) - Coperto cover charge common",
        emergency: "112 (Universal Emergency)",
        etiquette: [
          "Never order a cappuccino after 11:00 AM; Italians drink espresso only after lunch or dinner.",
          "Never cut your spaghetti with a knife or ask for cream in carbonara.",
          "Dress respectfully for churches: shoulders and knees must be covered.",
          "Drink from the free 'Nasone' public drinking fountains across Rome."
        ]
      },
      landmarks: [
        {
          id: "colosseum",
          name: "The Colosseum (Colosseo)",
          local_name: "Anfiteatro Flavio",
          neighborhood: "Historic Center",
          category: "Ancient Roman Monument",
          rating: "4.9",
          reviews: "72.4k",
          image: "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=600&q=80",
          description: "Massive stone amphitheater commissioned around AD 70-72 by Emperor Vespasian for gladiator contests.",
          tips: "Buy the combined Colosseum + Roman Forum + Palatine Hill ticket in advance."
        },
        {
          id: "trevi_fountain",
          name: "Trevi Fountain (Fontana di Trevi)",
          local_name: "Fontana di Trevi",
          neighborhood: "Trevi",
          category: "Baroque Monument",
          rating: "4.8",
          reviews: "61.2k",
          image: "https://images.unsplash.com/photo-1525874684015-58379d421a52?w=600&q=80",
          description: "Largest Baroque fountain in the city featuring Oceanus in his shell-drawn chariot.",
          tips: "Toss a coin with your right hand over your left shoulder to guarantee your return to Rome!"
        },
        {
          id: "pantheon",
          name: "The Pantheon",
          local_name: "Pantheon",
          neighborhood: "Historic Center",
          category: "Ancient Roman Architecture",
          image: "https://images.unsplash.com/photo-1614354961148-007d060d710e?auto=format&fit=crop&w=900&q=80",
          description: "An exceptionally preserved ancient Roman temple, famous for its monumental dome and central oculus.",
          tips: "Check current entry rules and dress requirements before visiting."
        }
      ],
      foods: [
        {
          id: "cacio_e_pepe",
          name: "Cacio e Pepe & Carbonara",
          local_name: "Primi Piatti Romani",
          category: "Pasta",
          price: "€10 - €16",
          rating: "4.9",
          image: "https://images.unsplash.com/photo-1693342754896-0520a7f2bc59?auto=format&fit=crop&w=900&q=80",
          description: "Authentic Roman pasta: creamy pecorino romano cheese and freshly cracked black pepper. Carbonara uses egg yolk and guanciale (never cream).",
          where: "Trattoria Da Enzo al 29 in Trastevere or Felice a Testaccio."
        },
        {
          id: "suppli",
          name: "Supplì",
          local_name: "Supplì al telefono",
          category: "Roman Street Food",
          price: "Varies by venue",
          image: "https://www.gamberorossointernational.com/wp-content/uploads/2023/10/i-suppli-roma.jpeg",
          description: "A fried rice croquette traditionally filled with tomato-seasoned rice and mozzarella.",
          where: "Find them at pizza-by-the-slice shops and neighborhood friggitorie."
        }
      ],
      phrases: [
        { en: "Hello / Good day", jp: "Buongiorno", romaji: "Bwohn-johr-noh", tip: "Polite greeting." },
        { en: "Thank you", jp: "Grazie mille", romaji: "Graht-see-eh meel-leh", tip: "Thank you very much." },
        { en: "Where is the bathroom?", jp: "Dov'è il bagno?", romaji: "Doh-veh eel bahn-yoh?", tip: "Essential cafe phrase." }
      ],
      quizzes: [
        {
          id: "q_rome_1",
          question: "What is considered a culinary faux pas in Italian coffee culture?",
          options: ["Drinking espresso at the bar", "Ordering a cappuccino after 11:00 AM", "Adding sugar to coffee", "Drinking tap water"],
          correct: 1,
          exp: "In Italy, milk-based coffees like cappuccino are strictly breakfast drinks; ordering one after a heavy meal is seen as bad for digestion."
        }
      ]
    },
    dubai: {
      destination: "Dubai",
      country: "UAE",
      flight: "Flight EK-512 • Mumbai → Dubai (DXB)",
      packageId: "dubai_ae_v1",
      tipping: "10% - 15% Standard",
      timezone: "GST (UTC+4)",
      emergency: "999 (Police) / 998 (Ambulance)",
      hero: {
        title: "Dubai, UAE",
        tagline: "Ultramodern architecture, desert adventures, luxury shopping, and golden coastlines.",
        bg: "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=1600&q=80"
      },
      overview: {
        tagline: "Futuristic oasis built on ambition and Arabian heritage.",
        currency: "UAE Dirham (AED / د.إ)",
        emergency: "999 (Police) / 998 (Medical)",
        etiquette: [
          "Dress respectfully in public malls and government buildings (cover shoulders and knees).",
          "Avoid public displays of affection in conservative public areas.",
          "During Ramadan, do not eat, drink, or chew gum publicly between sunrise and sunset.",
          "Metro has dedicated Gold Class and Women & Children carriages."
        ]
      },
      landmarks: [
        {
          id: "burj_khalifa",
          name: "Burj Khalifa",
          local_name: "برج خليفة",
          neighborhood: "Downtown Dubai",
          category: "World's Tallest Building",
          rating: "4.9",
          reviews: "88.5k",
          image: "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=600&q=80",
          description: "Standing at 828 meters (2,717 ft), the world's tallest structure with observation decks on levels 124, 125, and 148.",
          tips: "Combine sunset observatory tickets with the Dubai Fountain show at 6:00 PM."
        },
        {
          id: "dubai_frame",
          name: "Dubai Frame",
          local_name: "برواز دبي",
          neighborhood: "Zabeel Park",
          category: "City Landmark",
          image: "https://images.unsplash.com/photo-1722931785822-1f557b17cae0?auto=format&fit=crop&w=900&q=80",
          description: "A frame-shaped tower and viewpoint with views linking older and newer Dubai.",
          tips: "Check official ticketing and hours before visiting; afternoon slots can be busy."
        }
      ],
      foods: [
        {
          id: "shawarma",
          name: "Authentic Arabic Shawarma",
          local_name: "شاورما",
          category: "Street Food",
          price: "AED 8 - AED 18 ($2 - $5)",
          rating: "4.9",
          image: "https://images.unsplash.com/photo-1529006557810-274b9b2fc783?w=600&q=80",
          description: "Spit-roasted marinated chicken or lamb wrapped in thin flatbread with garlic toum sauce, pickles, and fries.",
          where: "Al Mallah on 2nd December Street or Operation: Falafel."
        },
        {
          id: "luqaimat",
          name: "Luqaimat",
          local_name: "لقيمات",
          category: "Emirati Sweet",
          price: "Varies by venue",
          image: "https://www.uaezoom.com/uploads/2023/07/f604ea80a6d18e4c.jpg",
          description: "Small fried dough dumplings traditionally finished with date syrup and sesame.",
          where: "Try them at Emirati restaurants or seasonal food stalls; toppings vary."
        }
      ],
      phrases: [
        { en: "Hello", jp: "Marhaba (مرحبا)", romaji: "Mar-hah-bah", tip: "Universal Arabic greeting." },
        { en: "Thank you", jp: "Shukran (شكرا)", romaji: "Shook-ran", tip: "Polite gratitude." }
      ],
      quizzes: [
        {
          id: "q_dubai_1",
          question: "What is the official height of the Burj Khalifa?",
          options: ["500 meters", "828 meters", "1,000 meters", "650 meters"],
          correct: 1,
          exp: "The Burj Khalifa stands at 828 meters (2,717 ft), officially holding the title of world's tallest skyscraper since 2010."
        }
      ]
    },
    goa: {
      destination: "Goa",
      country: "India",
      flight: "Flight 6E-621 • Delhi → Goa (GOI)",
      packageId: "goa_in_v1",
      tipping: "10% Standard",
      timezone: "IST (UTC+5:30)",
      emergency: "112 (Universal) / 100 (Police)",
      hero: {
        title: "Goa, India",
        tagline: "Golden palm-fringed coastlines, Portuguese colonial architecture, and aromatic seafood curries.",
        bg: "https://images.unsplash.com/photo-1512343879784-a960bf40e7f2?w=1600&q=80"
      },
      overview: {
        tagline: "India's beach paradise where susegad laid-back life rules.",
        currency: "Indian Rupee (INR / ₹) - Cash & UPI",
        emergency: "112 (Emergency Helpline)",
        etiquette: [
          "Bargain politely at night flea markets (Anjuna and Arpora).",
          "Renting a scooter requires wearing a helmet and carrying your driving license at all times.",
          "Dress respectfully when visiting Old Goa churches and Hindu temples (remove shoes).",
          "Respect beach safety flags; never swim where red flags are posted."
        ]
      },
      landmarks: [
        {
          id: "basilica_bom_jesus",
          name: "Basilica of Bom Jesus",
          local_name: "Old Goa Church",
          neighborhood: "Old Goa",
          category: "UNESCO World Heritage",
          rating: "4.8",
          reviews: "22.0k",
          image: "https://images.unsplash.com/photo-1702799464761-29b1200c9549?auto=format&fit=crop&w=900&q=80",
          description: "16th-century Baroque church holding the mortal remains of St. Francis Xavier.",
          tips: "Visit early morning to avoid the heat; combine with Se Cathedral across the lawn."
        },
        {
          id: "fort_aguada",
          name: "Fort Aguada",
          local_name: "Fortaleza da Aguada",
          neighborhood: "Sinquerim, North Goa",
          category: "Coastal Fort",
          image: "https://images.unsplash.com/photo-1643648057645-9974be381c38?auto=format&fit=crop&w=900&q=80",
          description: "A 17th-century Portuguese fort overlooking the Arabian Sea, with a lighthouse and coastal views.",
          tips: "Bring water and sun protection; check local access conditions."
        }
      ],
      foods: [
        {
          id: "fish_curry_rice",
          name: "Goan Fish Curry Thali",
          local_name: "Xitt Kodi",
          category: "Coastal Delicacy",
          price: "₹180 - ₹350 (~$2-$4)",
          rating: "4.9",
          image: "https://images.unsplash.com/photo-1589302168068-964664d93dc0?w=600&q=80",
          description: "Fresh catch of Kingfish or Pomfret simmered in coconut milk, dried red chilies, and tangy kokum.",
          where: "Vinayak Family Restaurant (Assagao) or Ritz Classic (Panaji)."
        },
        {
          id: "bebinca",
          name: "Bebinca",
          local_name: "Bibik",
          category: "Goan Dessert",
          price: "Varies by venue",
          image: "https://www.tasteatlas.com/images/dishes/3ec25abc12f7497d813a82f27496d069.jpg",
          description: "A rich layered Goan pudding traditionally made with coconut milk, eggs, sugar, and ghee.",
          where: "Look for it in Goan bakeries and restaurants, especially around festive seasons."
        }
      ],
      phrases: [
        { en: "Hello / How are you?", jp: "Koshi asa? (Konkani)", romaji: "Koh-shee ah-sah?", tip: "Local Konkani greeting." },
        { en: "Thank you", jp: "Dev borem korum", romaji: "Dev boh-rem koh-room", tip: "May God bless you / thank you in Konkani." }
      ],
      quizzes: [
        {
          id: "q_goa_1",
          question: "Which unique souring agent is traditionally used in authentic Goan fish curry?",
          options: ["Lemon juice only", "Kokum or tamarind", "Apple cider vinegar", "Yogurt"],
          correct: 1,
          exp: "Kokum (dried rind of Garcinia indica) gives Goan fish curry its distinct crimson color and signature tart flavor."
        }
      ]
    },
    london: {
      destination: "London",
      country: "United Kingdom",
      flight: "Flight BA-178 • New York → London (LHR)",
      packageId: "london_uk_v1",
      tipping: "10% - 12.5% Discretionary",
      timezone: "GMT (UTC+0)",
      emergency: "999 (Emergency) / 101",
      hero: {
        title: "London, United Kingdom",
        tagline: "A historic global crossroads of royal heritage, West End theater, and iconic red double-decker buses.",
        bg: "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=1600&q=80"
      },
      overview: {
        tagline: "Royal palaces, world-class museums, and riverside walks along the Thames.",
        currency: "British Pound (£ / GBP)",
        emergency: "999 (Emergency Services)",
        etiquette: [
          "Always stand on the RIGHT on London Underground (Tube) escalators; walk on the left.",
          "Queue politely in single file; jumping the queue is a major British taboo.",
          "Mind the Gap between the platform and the train when boarding.",
          "Say 'Cheers' casually to thank bus drivers, servers, or strangers offering help."
        ]
      },
      landmarks: [
        {
          id: "big_ben",
          name: "Big Ben & Westminster",
          local_name: "Elizabeth Tower",
          neighborhood: "Westminster",
          category: "Parliamentary Landmark",
          rating: "4.9",
          reviews: "64.2k",
          image: "https://images.unsplash.com/photo-1529655683826-aba9b3e77383?w=600&q=80",
          description: "The Great Clock and famous Big Ben bell overlooking the River Thames alongside the Houses of Parliament.",
          tips: "Best view is from Westminster Bridge or the South Bank river walk at twilight."
        },
        {
          id: "tower_of_london",
          name: "Tower of London & Tower Bridge",
          local_name: "HM Tower of London",
          neighborhood: "Tower Hamlets",
          category: "Medieval Fortress",
          rating: "4.8",
          reviews: "52.8k",
          image: "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=600&q=80",
          description: "Historic castle founded in 1066, home to the Crown Jewels and guarded by Yeoman Warders (Beefeaters).",
          tips: "Take the Yeoman Warder tour included with your ticket for incredible historical tales."
        },
        {
          id: "british_museum",
          name: "The British Museum",
          local_name: "The British Museum",
          neighborhood: "Bloomsbury",
          category: "Museum",
          image: "https://images.unsplash.com/photo-1697976985774-bf65c90a97a5?auto=format&fit=crop&w=900&q=80",
          description: "A major museum of human history and culture, with collections from civilizations around the world.",
          tips: "Check entry and exhibition information; popular special exhibitions may need advance booking."
        }
      ],
      foods: [
        {
          id: "fish_and_chips",
          name: "Traditional Fish and Chips",
          local_name: "Chippy Cod & Chips",
          category: "British Classic",
          price: "£10 - £16",
          rating: "4.9",
          image: "https://images.unsplash.com/photo-1579208575657-c595a05383b7?w=600&q=80",
          description: "Fresh beer-battered cod or haddock with crispy chips, mushy peas, and malt vinegar.",
          where: "Poppies Fish & Chips (Spitalfields) or The Golden Hind (Marylebone)."
        },
        {
          id: "sunday_roast",
          name: "Sunday Roast",
          local_name: "Roast dinner",
          category: "Pub Classic",
          price: "Varies by venue",
          image: "https://www.hot-dinners.com/images/stories/features/2024/sundaylunch/pigandbutcher.jpg",
          description: "A roast meal with meat or vegetarian options, potatoes, vegetables, gravy, and often Yorkshire pudding.",
          where: "Many pubs serve it on Sundays; check menus and reserve ahead at busy spots."
        }
      ],
      phrases: [
        { en: "Thank you / Goodbye", jp: "Cheers", romaji: "Cheers", tip: "Universal British friendly thanks." },
        { en: "Subway", jp: "The Tube / Underground", romaji: "The Tube", tip: "Never call it the metro." },
        { en: "Pardon me?", jp: "Sorry?", romaji: "Sorry?", tip: "Used if you didn't hear what someone said." }
      ],
      quizzes: [
        {
          id: "q_london_1",
          question: "Which side must you stand on when using London Underground (Tube) escalators?",
          options: ["Stand on the left", "Stand on the right, walk on the left", "Either side is fine", "Sit on the steps"],
          correct: 1,
          exp: "On the Tube, passengers must strictly stand on the RIGHT so rushing commuters can pass on the left."
        }
      ]
    }
  };
  await loadSharedDestinationPackages();
}

async function loadSharedDestinationPackages() {
  const fallbackPackages = [
    ["tokyo", "tokyo_jp_v1.json"], ["paris", "paris_fr_v1.json"],
    ["nyc", "nyc_us_v1.json"], ["bali", "bali_id_v1.json"],
    ["rome", "rome_it_v1.json"], ["dubai", "dubai_ae_v1.json"],
    ["goa", "goa_in_v1.json"], ["london", "london_uk_v1.json"]
  ].map(([destination_id, manifest_file]) => ({ destination_id, manifest_file }));
  try {
    const indexResponse = await fetch("./packages/index.json");
    if (indexResponse.ok) {
      const index = await indexResponse.json();
      publishedGuidePackages = Array.isArray(index.packages) ? index.packages : [];
    }
  } catch (error) {
    publishedGuidePackages = [];
  }
  const packageRecords = publishedGuidePackages.length
    ? publishedGuidePackages
    : fallbackPackages;

  for (const record of packageRecords) {
    const id = record.destination_id;
    const filename = record.manifest_file;
    try {
      const response = await fetch(`./packages/${filename}`);
      if (!response.ok) continue;
      const pack = await response.json();
      const manifest = pack.manifest || {};
      const source = destinations[id] || {};
      const overview = pack.overview || {};
      const currency = overview.currency || {};
      const emergency = overview.emergency_numbers || {};
      const customs = overview.cultural_dos_and_donts || {};
      const localImage = (asset, fallback = "") => {
        if (!asset) return fallback;
        const filenameOnly = String(asset).split(/[\\/]/).pop();
        const legacyBundledImage = String(asset).replaceAll("\\", "/").startsWith("assets/images/");
        const scopedFilename = legacyBundledImage ? filenameOnly : `${id}_${filenameOnly}`;
        return `./guide-images/${encodeURIComponent(scopedFilename)}`;
      };
      const adapted = {
        ...source,
        destination: manifest.name || source.destination || id,
        country: manifest.country || source.country || "",
        packageId: manifest.package_id || source.packageId || id,
        packageSize: manifest.size_bytes ? `${Math.max(1, Math.round(manifest.size_bytes / 1024))} KB Offline` : source.packageSize,
        tipping: currency.tipping_culture || source.tipping,
        timezone: overview.timezone || source.timezone,
        emergency: Object.entries(emergency).map(([label, value]) => `${label}: ${value}`).join(" · ") || source.emergency,
        overview: {
          ...source.overview,
          ...overview,
          currency: [currency.name, currency.code, currency.symbol].filter(Boolean).join(" · "),
          emergency: Object.entries(emergency).map(([label, value]) => `${label}: ${value}`).join(" · "),
          etiquette: [...(customs.dos || []), ...(customs.donts || [])]
        },
        landmarks: (pack.landmarks || []).map((landmark) => ({
          ...landmark,
          image: localImage(landmark.image_asset, source.landmarks?.find((item) => item.id === landmark.id)?.image || ""),
          tips: Array.isArray(landmark.tips) ? landmark.tips.join(" ") : (landmark.tips || "Check current visitor guidance."),
        })),
        foods: (pack.foods || []).map((food) => ({
          ...food,
          local_name: food.local_name || food.name,
          price: food.price_range || "Check current local menus",
          where: Array.isArray(food.where_to_try) ? food.where_to_try.join(", ") : (food.where_to_try || "Ask locally for a nearby specialist venue."),
          image: localImage(food.image_asset, source.foods?.find((item) => item.id === food.id)?.image || ""),
        })),
        phrases: (pack.phrases || []).map((phrase) => ({
          ...phrase,
          en: phrase.english,
          jp: phrase.translated,
          romaji: phrase.phonetic,
          tip: phrase.context_tip || "Use this phrase politely; show the written text if needed.",
        })),
        quizzes: (pack.quizzes || []).flatMap((quiz) => (quiz.questions || []).map((question) => ({
          ...question,
          id: question.id || `${quiz.id}_${question.question}`.replace(/[^a-z0-9]+/gi, "_").toLowerCase(),
          correct: question.correct_index,
          exp: question.explanation,
        }))),
        hotels: pack.hotels || [],
        airports: pack.airports || [],
        facts: pack.facts || []
      };

      destinations[id] = adapted;
      if (id === "tokyo") tokyoData = adapted;
      if (id === "paris") parisData = adapted;
    } catch (error) {
      // Keep the embedded fallback guide when the shared package is unavailable.
    }
  }

  const destinationSelect = document.getElementById("destinationSelect");
  if (destinationSelect) {
    for (const record of packageRecords) {
      const id = record.destination_id;
      if (!id || !destinations[id] || [...destinationSelect.options].some(option => option.value === id)) continue;
      const option = document.createElement("option");
      option.value = id;
      option.textContent = `${destinations[id].destination}, ${destinations[id].country}`;
      destinationSelect.appendChild(option);
    }
  }

  try {
    const response = await fetch("./destination-catalog.json");
    if (response.ok) destinationCatalog = await response.json();
  } catch (error) {
    destinationCatalog = null;
  }
}

// Custom trip drafts for destinations without a curated offline package.
function sanitizeTripLabel(value) {
  return String(value || "")
    .normalize("NFC")
    .replace(/[^\p{L}\p{N}\s,.-]/gu, "")
    .replace(/\s+/g, " ")
    .trim()
    .slice(0, 80);
}

function createCustomTripDraft(destination, country) {
  const cleanDestination = sanitizeTripLabel(destination);
  const cleanCountry = sanitizeTripLabel(country);
  if (!cleanDestination) return null;

  const id = cleanDestination.toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_+|_+$/g, "") || "custom_" + Date.now();
  const label = cleanCountry ? cleanDestination + ", " + cleanCountry : cleanDestination;
  return {
    id,
    label,
    data: {
      isCustomDraft: true,
      destination: cleanDestination,
      country: cleanCountry,
      flight: "Personal trip draft • " + label,
      packageId: id + "_draft",
      packageSize: "Personal draft",
      tipping: "Not verified",
      timezone: "Not set",
      emergency: "Confirm local emergency contacts",
      hero: {
        title: label,
        tagline: "A personal trip workspace. SkyMate does not have verified offline destination data for this place yet.",
        bg: "https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=1600&q=80"
      },
      overview: {
        tagline: "Add your own trip details and notes.",
        currency: "Not set",
        emergency: "Confirm emergency numbers with an official local source before travel.",
        etiquette: []
      },
      landmarks: [],
      foods: [],
      phrases: [],
      quizzes: [],
      airports: [],
      hotels: []
    }
  };
}

function registerCustomTripDraft(draft) {
  if (Object.prototype.hasOwnProperty.call(destinations, draft.id) && !destinations[draft.id].isCustomDraft) return false;
  destinations[draft.id] = draft.data;

  const select = document.getElementById("destinationSelect");
  if (select && !Array.from(select.options).some((option) => option.value === draft.id)) {
    const option = document.createElement("option");
    option.value = draft.id;
    option.textContent = "📍 " + draft.label + " (Personal draft)";
    select.appendChild(option);
  }
  return true;
}

function restoreCustomTripDrafts() {
  const savedDrafts = readStoredJSON("skymate_custom_trip_drafts", []);
  if (!Array.isArray(savedDrafts)) return;
  savedDrafts.forEach((savedDraft) => {
    const draft = createCustomTripDraft(savedDraft?.destination, savedDraft?.country);
    if (draft) registerCustomTripDraft(draft);
  });
}

function generateCustomDestination(destName, countryName) {
  const draft = createCustomTripDraft(destName, countryName);
  if (!draft) {
    alert("Enter a destination name using letters or numbers.");
    return;
  }

  if (Object.prototype.hasOwnProperty.call(destinations, draft.id) && !destinations[draft.id].isCustomDraft) {
    alert("A curated offline guide already exists for this destination. Select it from the destination list.");
    changeActiveDestination(draft.id);
    switchTab("explore");
    return;
  }

  const savedDrafts = readStoredJSON("skymate_custom_trip_drafts", []);
  const drafts = Array.isArray(savedDrafts) ? savedDrafts.filter((saved) => {
    const existing = createCustomTripDraft(saved?.destination, saved?.country);
    return existing?.id !== draft.id;
  }) : [];
  drafts.push({ destination: draft.data.destination, country: draft.data.country });
  const wasSaved = writeStoredJSON("skymate_custom_trip_drafts", drafts);

  registerCustomTripDraft(draft);
  changeActiveDestination(draft.id);
  switchTab("explore");
  alert("Created a personal trip draft for " + draft.label + ". It contains no verified local travel facts yet." +
    (wasSaved ? "" : " This browser could not save it, so it may not be available after closing the app."));
}
function renderEtiquette() {
  const data = getActiveData();
  const title = document.getElementById("etiquetteTitle");
  const grid = document.getElementById("etiquetteGrid");
  const destName = data.destination || (currentDestination === "tokyo" ? "Tokyo" : "Local");
  
  if (title) title.textContent = `Essential ${destName} Etiquette & Customs`;
  if (grid) {
    const etiquette = data.overview?.etiquette || [];
    if (data.isCustomDraft) {
      grid.innerHTML = `
        <div class="p-3 rounded-2xl bg-amber-500/10 border border-amber-500/20 text-slate-300">
          No local etiquette has been verified for this trip draft. Check official local guidance before traveling.
        </div>
      `;
    } else if (etiquette.length === 0) {
      grid.innerHTML = `
        <div class="p-3 rounded-2xl bg-white/5 border border-white/10 text-slate-300">
          General international travel etiquette applies. Be polite, respect local traditions, and check offline notes.
        </div>
      `;
    } else {
      grid.innerHTML = etiquette.map((rule, idx) => `
        <div class="flex items-start space-x-3 p-3 rounded-2xl ${idx % 2 === 0 ? 'bg-emerald-500/10 border border-emerald-500/20' : 'bg-rose-500/10 border border-rose-500/20'} text-slate-200">
          <i class="fa-solid ${idx % 2 === 0 ? 'fa-circle-check text-emerald-400' : 'fa-circle-xmark text-rose-400'} mt-0.5"></i>
          <span>${rule}</span>
        </div>
      `).join("");
    }
  }
}

// ==================== AIRPORTS & HOTELS LOGISTICS ====================

function renderLogisticsEmptyState(kind, data) {
  const isHotel = kind === "hotel";
  const place = [data.destination, data.country].filter(Boolean).map(escapeHTML).join(", ") || "this destination";
  const label = isHotel ? "hotel and stay" : "airport and transit";
  const icon = isHotel ? "fa-hotel text-pink-400" : "fa-plane text-emerald-400";
  return `
    <div class="col-span-full p-6 sm:p-8 rounded-3xl glass-pill border border-white/10 text-center">
      <i class="fa-solid ${icon} text-2xl mb-3 block"></i>
      <h4 class="text-white font-bold text-sm sm:text-base">No ${label} guide for ${place} yet</h4>
      <p class="max-w-2xl mx-auto mt-2 text-slate-300 text-xs sm:text-sm leading-relaxed">
        Custom trip drafts don’t include verified ${label} details. Add information you’ve checked with official providers to Trip Notes, or open a curated offline destination guide.
      </p>
      <div class="mt-5 flex flex-wrap justify-center gap-3">
        <button type="button" onclick="switchTab('planner')" class="px-4 py-2 rounded-xl bg-emerald-500/15 border border-emerald-400/30 text-emerald-200 hover:bg-emerald-500/25 text-xs font-bold transition">Add details in Trip Notes</button>
        <button type="button" onclick="switchTab('downloads')" class="px-4 py-2 rounded-xl bg-white/5 border border-white/10 text-slate-200 hover:bg-white/10 text-xs font-bold transition">Browse curated guides</button>
      </div>
    </div>
  `;
}

function renderHotels() {
  const container = document.getElementById("hotelsGrid");
  if (!container) return;
  const data = getActiveData();
  const hotels = data.hotels || [];

  if (hotels.length === 0) {
    container.innerHTML = renderLogisticsEmptyState("hotel", data);
    return;
  }

  container.innerHTML = hotels.map(h => `
    <div class="glass-card rounded-3xl overflow-hidden border border-white/10 flex flex-col justify-between group hover:border-white/20 transition duration-300 shadow-xl">
      <div class="relative h-44 overflow-hidden">
        <img src="${escapeHTMLAttribute(h.image || '')}" alt="${escapeHTMLAttribute(h.name)}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src='${imageFallbackDataUri('Hotel stay')}';this.alt='Illustration for ${escapeHTMLAttribute(h.name)}'" class="w-full h-full object-cover group-hover:scale-105 transition duration-500">
        <div class="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/20 to-transparent"></div>
        
        <div class="absolute top-3 left-3 right-3 flex items-center justify-between">
          <span class="text-[10px] font-bold px-2.5 py-1 rounded-full bg-pink-500/20 text-pink-300 border border-pink-500/30">
            ${h.tier}
          </span>
        </div>
        ${h.image ? `<span title="Reference images may not show this exact property." class="absolute top-12 left-3 text-[10px] px-2 py-1 rounded-full bg-slate-950/80 text-slate-200 border border-white/15">${imageSourceLabel(h.image)}</span>` : ""}

        <div class="absolute bottom-3 left-3 right-3 flex items-center justify-between text-xs">
          <span class="text-emerald-300 font-bold">${h.guide_type === "area" ? "Check current provider rates" : "Indicative range: " + (h.price_night || "Check provider")}</span>
          <span class="text-slate-300 text-[11px] font-medium"><i class="fa-solid fa-map-pin mr-1 text-pink-400"></i>${h.neighborhood}</span>
        </div>
      </div>

      <div class="p-5 flex-1 flex flex-col justify-between space-y-3">
        <div>
          <h4 class="font-bold text-base text-white group-hover:text-pink-300 transition">${h.name}</h4>
          
          <!-- Airport Distance Pill -->
          <div class="mt-2 p-2 rounded-xl bg-slate-900/90 border border-white/5 flex items-center space-x-2 text-[11px] text-emerald-300">
            <i class="fa-solid fa-plane-departure text-emerald-400 shrink-0"></i>
            <span class="truncate">${h.airport_distance}</span>
          </div>

          <p class="text-sm text-slate-300 mt-2 leading-relaxed">${h.description}</p>
        </div>

        <p class="text-xs text-slate-300">Prices and routes are estimates; confirm with the hotel and transit provider.</p>
        <div class="pt-3 border-t border-white/5 space-y-2 text-xs">
          <div class="text-[11px] text-slate-400">
            <span class="text-slate-300 font-semibold"><i class="fa-solid fa-train-subway text-slate-400 mr-1"></i>Transit:</span> ${h.nearest_transit}
          </div>
          <div class="flex items-center justify-between pt-1">
            <span class="text-amber-200 text-xs leading-relaxed mr-2 min-w-0 flex-1 break-words">
              <i class="fa-solid fa-lightbulb text-amber-400 mr-1"></i>${h.tips}
            </span>
            <button onclick="askPrompt('Tell me about ${h.name} and how to get there from the airport')" class="shrink-0 px-3 py-1.5 rounded-full glass-pill hover:bg-pink-500/20 text-pink-300 text-[11px] font-semibold transition">
              Directions
            </button>
          </div>
        </div>
      </div>
    </div>
  `).join("");
}

function renderAirports() {
  const container = document.getElementById("airportsGrid");
  if (!container) return;
  const data = getActiveData();
  const airports = data.airports || [];

  if (airports.length === 0) {
    container.innerHTML = renderLogisticsEmptyState("airport", data);
    return;
  }

  container.innerHTML = airports.map(ap => `
    <div class="glass-card rounded-3xl p-6 border border-white/10 space-y-4 hover:border-white/20 transition shadow-xl">
      <div class="flex items-start justify-between">
        <div>
          <div class="flex items-center space-x-2">
            <h4 class="font-extrabold text-white text-lg">${ap.name}</h4>
            <span class="text-xs px-2.5 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 font-mono font-bold border border-emerald-500/30">${ap.code}</span>
          </div>
          <p class="text-xs text-slate-400 mt-1"><i class="fa-solid fa-location-arrow text-emerald-400 mr-1"></i>Distance to center: <b class="text-slate-200">${ap.distance_to_center}</b></p>
        </div>
      </div>

      <div class="space-y-2.5 text-xs">
        <div class="p-3 rounded-2xl bg-slate-900/80 border border-white/5 space-y-1">
          <div class="flex items-center space-x-1.5 text-emerald-400 font-bold">
            <i class="fa-solid fa-train"></i>
            <span>Express Train Link</span>
          </div>
          <p class="text-slate-300 leading-relaxed">${ap.express_train}</p>
        </div>

        <div class="p-3 rounded-2xl bg-slate-900/80 border border-white/5 space-y-1">
          <div class="flex items-center space-x-1.5 text-amber-400 font-bold">
            <i class="fa-solid fa-taxi"></i>
            <span>Taxi fare estimate</span>
          </div>
          <p class="text-slate-300 leading-relaxed">${ap.taxi_estimate}</p>
        </div>

        <div class="p-3 rounded-2xl bg-emerald-500/10 border border-emerald-500/20 space-y-1">
          <div class="flex items-center space-x-1.5 text-emerald-300 font-bold">
            <i class="fa-solid fa-circle-info"></i>
            <span>Arrival Tip</span>
          </div>
          <p class="text-slate-300 leading-relaxed">${ap.arrival_tips}</p>
        </div>
      </div>
    </div>
  `).join("");
}

function populateTransitCalculator() {
  const data = getActiveData();
  const airportSel = document.getElementById("estimatorAirportSelect");
  const hotelSel = document.getElementById("estimatorHotelSelect");
  if (!airportSel || !hotelSel) return;

  const airports = data.airports || [];
  const hotels = data.hotels || [];

  if (airports.length === 0 || hotels.length === 0) {
    airportSel.innerHTML = `<option value="none">No airports listed</option>`;
    hotelSel.innerHTML = `<option value="none">No hotels listed</option>`;
    return;
  }

  airportSel.innerHTML = airports.map(a => `<option value="${a.code}">${a.name} (${a.code})</option>`).join("");
  hotelSel.innerHTML = hotels.map(h => `<option value="${h.id}">${h.name} (${h.neighborhood})</option>`).join("");

  updateTransitEstimate();
}

function updateTransitEstimate() {
  const data = getActiveData();
  const airportSel = document.getElementById("estimatorAirportSelect");
  const hotelSel = document.getElementById("estimatorHotelSelect");
  if (!airportSel || !hotelSel) return;

  const apCode = airportSel.value;
  const hotelId = hotelSel.value;
  const hotel = (data.hotels || []).find(h => h.id === hotelId);
  const airport = (data.airports || []).find(a => a.code === apCode);

  const estDist = document.getElementById("estDistance");
  const estSub = document.getElementById("estSub");
  const estTrain = document.getElementById("estTrain");
  const estTrainFare = document.getElementById("estTrainFare");
  const estTaxi = document.getElementById("estTaxi");
  const estTaxiNote = document.getElementById("estTaxiNote");

  if (hotel && airport) {
    if (estDist) estDist.textContent = hotel.airport_distance ? hotel.airport_distance.split('|')[0].trim() : "18 km";
    if (estSub) estSub.textContent = `Destination: ${hotel.neighborhood}`;
    if (estTrain) estTrain.textContent = "30 - 45 mins";
    if (estTrainFare) estTrainFare.textContent = airport.express_train ? `${airport.express_train.split('.')[0]}` : "Express Rail";
    if (estTaxi) estTaxi.textContent = airport.taxi_estimate ? airport.taxi_estimate.split('(')[0].replace('Official legal flat rates:', '').replace('Official Yellow Cab flat rate to Manhattan:', '').trim() : "Metered Fare";
    if (estTaxiNote) estTaxiNote.textContent = "Highway / Expressway Route";
  }
}

function changeActiveDestination(destId) {
  if (!destinations[destId]) return;
  const previousDestination = currentDestination;
  if (previousDestination !== destId) {
    writeStoredJSON(`skymate_planner_days_${previousDestination}`, plannerData);
  }
  currentDestination = destId;
  writeStoredText("skymate_active_destination", destId);
  const data = getActiveData();
  const destName = data.destination || (destId === "tokyo" ? "Tokyo" : destId);
  const countryName = data.country || (destId === "tokyo" ? "Japan" : "");
  if (previousDestination !== destId) {
    const savedPlan = readStoredJSON(`skymate_planner_days_${destId}`, null) ||
      (destId === "tokyo" ? readStoredJSON("skymate_planner_days", null) : null);
    plannerData = isValidPlannerData(savedPlan) ? savedPlan : createEmptyPlannerData(destName);
    loadPlannerNotes();
  }

  // Update header indicators
  const sub = document.getElementById("flightSubtitle");
  const size = document.getElementById("packageSizeBadge");
  const tipping = document.getElementById("tippingBadge");
  const time = document.getElementById("timeBadge");
  const emerg = document.getElementById("emergencyBadge");
  const sel = document.getElementById("destinationSelect");

  if (sel) sel.value = destId;

  // Update destination chip buttons active states
  const allDestinations = ['tokyo', 'paris', 'nyc', 'bali', 'rome', 'dubai', 'goa', 'london'];
  allDestinations.forEach(id => {
    const chip = document.getElementById(`destChip-${id}`);
    if (chip) {
      if (id === destId) {
        chip.className = "dest-chip px-3.5 py-2 rounded-xl text-xs font-bold transition shrink-0 bg-emerald-500 text-white shadow-md shadow-emerald-500/25";
      } else {
        chip.className = "dest-chip px-3.5 py-2 rounded-xl text-xs font-bold transition shrink-0 glass-pill text-slate-300 hover:text-white hover:bg-white/10";
      }
    }
  });
  if (sub) sub.textContent = data.isCustomDraft
    ? `Personal trip draft • ${destName}${countryName ? `, ${countryName}` : ""}`
    : `Offline travel guide • ${destName}${countryName ? `, ${countryName}` : ""}`;
  if (size) size.textContent = data.isCustomDraft ? "Personal draft" : "Guide data";
  if (tipping) tipping.textContent = data.tipping || 'Standard Tipping';
  if (time) time.textContent = data.timezone || 'Local Time';
  if (emerg) emerg.textContent = data.emergency || '112 / 911';

  // Update Hero & Section Titles
  const heroTitle = document.getElementById("heroTitle");
  const heroTagline = document.getElementById("heroTagline");
  const heroBg = document.getElementById("heroBg");
  const tabExploreText = document.getElementById("tabExploreText");
  const heroQuizBtnText = document.getElementById("heroQuizBtnText");
  const quizHeaderTitle = document.getElementById("quizHeaderTitle");
  const phrasesHeaderTitle = document.getElementById("phrasesHeaderTitle");
  const phrasesHeaderSub = document.getElementById("phrasesHeaderSub");
  const plannerHeaderTitle = document.getElementById("plannerHeaderTitle");
  const hotelsHeaderTitle = document.getElementById("hotelsHeaderTitle");
  const hotelsHeaderSub = document.getElementById("hotelsHeaderSub");
  const mapHeaderTitle = document.getElementById("mapHeaderTitle");
  const chatHeaderSub = document.getElementById("chatHeaderSub");

  if (heroTitle) heroTitle.textContent = data.hero?.title || `${destName}, ${countryName}`;
  if (heroTagline) heroTagline.textContent = data.hero?.tagline || data.overview?.tagline || '';
  if (heroBg && data.hero?.bg) heroBg.style.backgroundImage = `url('${data.hero.bg}')`;
  if (tabExploreText) tabExploreText.textContent = `Discover ${destName}`;
  if (heroQuizBtnText) heroQuizBtnText.textContent = `Take ${destName} Quiz`;
  if (quizHeaderTitle) quizHeaderTitle.textContent = `${destName} Trivia Challenge`;
  if (phrasesHeaderTitle) phrasesHeaderTitle.textContent = `${destName} Phrase Companion`;
  if (phrasesHeaderSub) phrasesHeaderSub.textContent = `Master essential travel phrases and etiquette for ${destName}`;
  if (plannerHeaderTitle) plannerHeaderTitle.textContent = `${destName} Journey Planner`;
  if (hotelsHeaderTitle) hotelsHeaderTitle.textContent = `${destName} Airport Transit & Hotels`;
  if (hotelsHeaderSub) hotelsHeaderSub.textContent = `Offline airport, transit, and hotel reference notes for ${destName}. Verify current routes, fares, and availability with official providers.`;
  if (mapHeaderTitle) mapHeaderTitle.textContent = data.isCustomDraft ? `${destName} Map` : (DESTINATION_CONFIGS[destId]?.mapTitle || `${destName} Map`);
  if (chatHeaderSub) chatHeaderSub.textContent = `Offline guide search • ${destName}`;

  // Re-render views
  renderLandmarks();
  renderFoods();
  renderPhrases();
  renderQuiz();
  renderEtiquette();
  renderHotels();
  renderAirports();
  populateTransitCalculator();
  renderCurrencyTab();
  initPlannerMap();

  // Reset chat welcome with dynamic destination persona
  const history = document.getElementById("chatHistory");
  if (history) {
    const greeting = destId === 'paris' ? "Bonjour!" :
                     destId === 'rome' ? "Buongiorno!" :
                     destId === 'bali' ? "Selamat pagi!" :
                     destId === 'dubai' ? "Marhaba!" :
                     destId === 'goa' ? "Koshi asa!" :
                     destId === 'tokyo' ? "Konnichiwa!" : "Hello!";

    const firstLm = data.landmarks?.[0]?.name || destName;
    const firstFood = data.foods?.[0]?.name || 'local specialties';
    const welcomeText = data.isCustomDraft
      ? "This personal trip draft has no verified offline destination facts yet. Use the trip notes and itinerary to save your research before going offline."
      : `${greeting} I am SkyMate's offline guide search for ${destName}. Without internet, I search bundled destination notes and show matching places, food, phrases, and etiquette. Offline mode is guide search, not open-ended AI chat.`;
    const suggestions = data.isCustomDraft ? "" : `
      <div class="pt-1">
        <p class="text-xs text-slate-400 mb-2 font-medium">Quick suggestions to ask:</p>
        <div class="flex flex-wrap gap-2">
          <button onclick="askPrompt(${escapeHTMLAttribute(JSON.stringify(`What are the rules for tipping and etiquette in ${destName}?`))})" class="text-xs px-3 py-1.5 rounded-full glass-pill hover:bg-emerald-500/20 hover:text-emerald-300 text-slate-300 transition">💡 Tipping & Etiquette?</button>
          <button onclick="askPrompt(${escapeHTMLAttribute(JSON.stringify(`Tell me about ${firstLm}`))})" class="text-xs px-3 py-1.5 rounded-full glass-pill hover:bg-emerald-500/20 hover:text-emerald-300 text-slate-300 transition">🏛️ ${escapeHTML(firstLm)} tips?</button>
          <button onclick="askPrompt(${escapeHTMLAttribute(JSON.stringify(`Where can I try ${firstFood}?`))})" class="text-xs px-3 py-1.5 rounded-full glass-pill hover:bg-emerald-500/20 hover:text-emerald-300 text-slate-300 transition">🍴 Must-try ${escapeHTML(firstFood)}?</button>
          <button onclick="askPrompt(${escapeHTMLAttribute(JSON.stringify(`Essential phrases and greeting in ${destName}`))})" class="text-xs px-3 py-1.5 rounded-full glass-pill hover:bg-emerald-500/20 hover:text-emerald-300 text-slate-300 transition">🗣️ Essential phrases?</button>
        </div>
      </div>`;

    history.innerHTML = `
      <div class="flex items-start space-x-3 max-w-xl">
        <div class="w-8 h-8 rounded-xl bg-teal-600 flex items-center justify-center shrink-0 mt-1 shadow-md">
          <i class="fa-solid fa-robot text-xs text-white"></i>
        </div>
        <div class="glass-card p-4 rounded-3xl rounded-tl-sm border border-white/10 text-slate-200 text-sm space-y-3 leading-relaxed">
          <p>${escapeHTML(welcomeText)}</p>
          ${suggestions}
        </div>
      </div>
    `;
  }
}

// Navigation Tabs
function switchTab(tab) {
  const tabs = ['explore', 'planner', 'hotels', 'ai', 'quiz', 'phrases', 'currency', 'downloads'];
  tabs.forEach(t => {
    const btn = document.getElementById(`tab-${t}`);
    const content = document.getElementById(`content-${t}`);
    if (btn) {
      if (t === tab) {
        btn.className = "tab-btn active-pill px-5 py-2.5 rounded-full text-xs font-semibold transition flex items-center space-x-2 bg-emerald-500 text-white shadow-lg shadow-emerald-500/25";
      } else {
        btn.className = "tab-btn px-5 py-2.5 rounded-full text-xs font-semibold text-slate-400 hover:text-white glass-pill transition flex items-center space-x-2";
      }
    }
    if (content) {
      if (t === tab) {
        content.classList.remove("hidden");
      } else {
        content.classList.add("hidden");
      }
    }
  });

  if (tab === 'planner') {
    setTimeout(initPlannerMap, 150);
  }
  if (tab === 'hotels') {
    renderHotels();
    renderAirports();
    populateTransitCalculator();
  }
  if (tab === 'currency') {
    renderCurrencyTab();
  }
}

// ==================== MODULE 5: TRIP PLANNER & ITINERARY LOGIC ====================

function selectPlannerDay(dayNum) {
  currentPlannerDay = dayNum;
  [1, 2, 3].forEach(d => {
    const btn = document.getElementById(`dayTab-${d}`);
    if (btn) {
      if (d === dayNum) {
        btn.className = "planner-day-btn active-day-tab px-4 py-2 rounded-2xl text-xs font-bold bg-emerald-500 text-white shadow-lg shadow-emerald-500/20 transition";
      } else {
        btn.className = "planner-day-btn px-4 py-2 rounded-2xl text-xs font-bold glass-pill text-slate-400 hover:text-white transition";
      }
    }
  });
  renderPlannerDay(dayNum);
}

function renderPlannerDay(dayNum) {
  const day = plannerData[dayNum];
  if (!day) return;

  const titleEl = document.getElementById("plannerDayTitle");
  const subEl = document.getElementById("plannerDaySub");
  const container = document.getElementById("timelineContainer");

  if (titleEl) titleEl.textContent = day.title;
  if (subEl) subEl.textContent = day.sub;

  if (!container) return;

  if (!day.stops.length) {
    container.innerHTML = '<div class="p-7 rounded-2xl bg-slate-900/70 border border-white/10 text-center"><p class="text-sm text-slate-200 font-semibold">Nothing planned for this day yet</p><p class="mt-1 text-sm text-slate-300">Add a stop to start building your itinerary.</p><button type="button" onclick="toggleAddStopModal()" class="mt-4 px-4 py-2 rounded-xl bg-emerald-500/20 border border-emerald-400/30 text-emerald-200 hover:bg-emerald-500/30 text-sm font-bold">Add your first stop</button></div>';
    return;
  }

  container.innerHTML = day.stops.map((stop) => {
    const stopId = escapeHTMLAttribute(JSON.stringify(String(stop.id)));
    const prompt = escapeHTMLAttribute(JSON.stringify(`Tips for ${String(stop.title || "this stop")}`));
    return `
    <div class="glass-pill rounded-2xl p-4 border border-white/10 flex items-center justify-between gap-4 group hover:border-white/20 transition ${stop.done ? 'opacity-60 bg-slate-900/40' : ''}">
      <div class="flex items-center space-x-3.5">
        <button onclick="toggleStopDone(${stopId})" class="w-6 h-6 rounded-lg border ${stop.done ? 'bg-emerald-500 border-emerald-400 text-white' : 'border-slate-500 hover:border-emerald-400 text-transparent'} flex items-center justify-center transition shrink-0" title="Mark as visited">
          ${stop.done ? "✓" : ""}
        </button>
        <img src="${escapeHTMLAttribute(stop.img || imageFallbackDataUri(stop.title))}" onerror="this.onerror=null;this.src='${imageFallbackDataUri(stop.title)}'" class="w-12 h-12 rounded-xl object-cover shrink-0 border border-white/10" alt="Illustration for ${escapeHTMLAttribute(stop.title)}">
        <div>
          <div class="flex items-center space-x-2">
            <span class="text-[10px] font-mono text-emerald-400 font-bold">${escapeHTML(stop.time)}</span>
            <span class="text-[9px] px-2 py-0.2 rounded-full bg-slate-800 text-slate-300 font-semibold uppercase">${escapeHTML(stop.category)}</span>
          </div>
          <h4 class="font-bold text-sm text-white ${stop.done ? 'line-through text-slate-400' : ''}">${escapeHTML(stop.title)}</h4>
          <p class="text-sm text-slate-300 mt-1 leading-relaxed">${escapeHTML(stop.notes)}</p>
        </div>
      </div>
      <div class="flex items-center space-x-2 shrink-0">
        <button onclick="askPrompt(${prompt})" class="px-2.5 h-8 rounded-full glass-pill flex items-center justify-center text-emerald-300 hover:bg-emerald-500/20 transition text-[11px] font-bold" title="Ask AI About This Stop" aria-label="Ask AI about ${escapeHTMLAttribute(stop.title)}">
          Ask AI
        </button>
        <button onclick="deletePlannerStop(${stopId})" class="w-8 h-8 rounded-full glass-pill flex items-center justify-center text-slate-400 hover:text-rose-400 transition" title="Remove Stop">
          <i class="fa-solid fa-trash-can text-xs"></i>
        </button>
      </div>
    </div>
  `;
  }).join("");
}

function toggleAddStopModal() {
  const form = document.getElementById("addStopForm");
  if (form) form.classList.toggle("hidden");
}

function saveNewStop() {
  const titleInput = document.getElementById("newStopTitle");
  const timeInput = document.getElementById("newStopTime");
  const notesInput = document.getElementById("newStopNotes");

  const title = titleInput.value.trim();
  const time = timeInput.value.trim() || "12:00 PM";
  const notes = notesInput.value.trim() || "Planned offline stop.";

  if (!title) {
    alert("Please enter an activity or place name.");
    return;
  }

  const newStop = {
    id: "s_" + Date.now(),
    time,
    title,
    category: "Custom",
    notes,
    done: false,
    img: ""
  };

  plannerData[currentPlannerDay].stops.push(newStop);
  writeStoredJSON(`skymate_planner_days_${currentDestination}`, plannerData);
  queueSyncEvent("ITINERARY_ITEM_ADDED", { day: currentPlannerDay, stop: newStop });

  titleInput.value = "";
  timeInput.value = "";
  notesInput.value = "";
  toggleAddStopModal();
  renderPlannerDay(currentPlannerDay);
}

function deletePlannerStop(stopId) {
  plannerData[currentPlannerDay].stops = plannerData[currentPlannerDay].stops.filter(s => s.id !== stopId);
  writeStoredJSON(`skymate_planner_days_${currentDestination}`, plannerData);
  queueSyncEvent("ITINERARY_ITEM_DELETED", { day: currentPlannerDay, stopId });
  renderPlannerDay(currentPlannerDay);
}

function toggleStopDone(stopId) {
  const stop = plannerData[currentPlannerDay].stops.find(s => s.id === stopId);
  if (stop) {
    stop.done = !stop.done;
    writeStoredJSON(`skymate_planner_days_${currentDestination}`, plannerData);
    renderPlannerDay(currentPlannerDay);
  }
}

// Checklist Functions
function renderChecklist() {
  const container = document.getElementById("checklistContainer");
  const badge = document.getElementById("checklistProgressBadge");
  const bar = document.getElementById("checklistProgressBar");

  if (!container) return;

  const completedCount = checklistItems.filter(i => i.done).length;
  const total = checklistItems.length;
  const pct = total ? Math.round((completedCount / total) * 100) : 0;

  if (badge) badge.textContent = `${completedCount} / ${total} Done (${pct}%)`;
  if (bar) bar.style.width = `${pct}%`;

  container.innerHTML = checklistItems.map((item, idx) => `
    <div onclick="toggleChecklistItem(${idx})" class="flex items-center space-x-3 p-2.5 rounded-xl glass-pill border border-white/5 hover:border-white/20 transition cursor-pointer">
      <div class="w-5 h-5 rounded-md border ${item.done ? 'bg-emerald-500 border-emerald-400 text-white' : 'border-slate-500 text-transparent'} flex items-center justify-center shrink-0 text-xs">
        <i class="fa-solid fa-check"></i>
      </div>
      <span class="text-xs ${item.done ? 'line-through text-slate-500' : 'text-slate-200'} select-none">${escapeHTML(item.text)}</span>
    </div>
  `).join("");
}

function toggleChecklistItem(idx) {
  checklistItems[idx].done = !checklistItems[idx].done;
  writeStoredJSON("skymate_checklist", checklistItems);
  renderChecklist();
  queueSyncEvent("TRAVEL_NOTE_UPDATED", { item: checklistItems[idx] });
}

// Quick Notes Functions
function loadPlannerNotes() {
  const input = document.getElementById("plannerNotesInput");
  let saved = "";
  try {
    saved = localStorage.getItem(`skymate_planner_notes_${currentDestination}`) ||
      (currentDestination === "tokyo" ? localStorage.getItem("skymate_planner_notes") : "") || "";
  } catch (error) {}
  if (input) input.value = saved;
}

function handleNotesAutoSave(val) {
  const saved = writeStoredText(`skymate_planner_notes_${currentDestination}`, val);
  const statusEl = document.getElementById("noteAutoSaveStatus");
  if (statusEl) {
    statusEl.textContent = saved ? "Saved" : "Could not save on this device";
    if (saved) setTimeout(() => { statusEl.textContent = "Auto-saved"; }, 1500);
  }
}

// ==================== MULTI-DESTINATION CONFIGURATIONS (Currency, Lang, Vector Maps) ====================
const DESTINATION_CONFIGS = {
  tokyo: {
    langCode: 'ja-JP',
    langName: 'Japanese',
    currency: 'JPY',
    currencySymbol: '¥',
    tippingRule: "Strictly Zero Tipping",
    tippingAdvice: "Tipping is not part of Japanese culture and can be considered offensive. High-standard service is always included. Pay the exact bill amount.",
    cardVsCash: "Cash & Transit IC Heavy (Suica / Pasmo / 7-Eleven ATM)",
    benchmarks: [
      { name: "Matcha Latte / Espresso", local: "¥450", usd: "$2.95", icon: "☕" },
      { name: "Tonkotsu Ramen Bowl", local: "¥950", usd: "$6.25", icon: "🍜" },
      { name: "Tokyo Metro Single Ride", local: "¥210", usd: "$1.38", icon: "🚇" },
      { name: "Keisei Skyliner Express", local: "¥2,570", usd: "$16.90", icon: "🚊" },
      { name: "Smart Pod Hotel (1 night)", local: "¥6,500", usd: "$42.75", icon: "🏨" },
      { name: "10GB Pocket eSIM", local: "¥2,800", usd: "$18.40", icon: "📱" }
    ],
    mapTitle: "Tokyo District & Landmark Map",
    mapRadar: "RADAR: 35.6762° N, 139.6503° E • TOKYO BAY",
    pins: {
      sensoji: { title: "Sensō-ji Temple (浅草寺)", icon: "⛩️", x: 390, y: 75, color: "#F43F5E", desc: "Tokyo's oldest Buddhist temple founded in 645 AD • Asakusa", prompt: "Tell me about Sensō-ji Temple and Omikuji fortune" },
      akihabara: { title: "Akihabara Electric Town", icon: "⚡", x: 320, y: 115, color: "#A855F7", desc: "Anime, gaming, arcades & retro subculture • Chuo-dori", prompt: "What to do in Akihabara Electric Town?" },
      tsukiji: { title: "Tsukiji Outer Market", icon: "🐟", x: 340, y: 210, color: "#F59E0B", desc: "Fresh sashimi rice bowls & rolled tamagoyaki omelets • Chuo", prompt: "What should I eat at Tsukiji Outer Market?" },
      meiji: { title: "Meiji Jingu Shrine", icon: "🌲", x: 130, y: 140, color: "#22C55E", desc: "Tranquil 170-acre forest shrine • Harajuku / Shibuya", prompt: "Etiquette and tips for Meiji Shrine" },
      shibuya: { title: "Shibuya Scramble Crossing", icon: "🚦", x: 135, y: 210, color: "#0EA5E9", desc: "World's busiest crossing (up to 3,000 pedestrians per light)", prompt: "Where is the best view of Shibuya Crossing?" }
    }
  },
  paris: {
    langCode: 'fr-FR',
    langName: 'French',
    currency: 'EUR',
    currencySymbol: '€',
    tippingRule: "Service Compris (Round up €1-2)",
    tippingAdvice: "15% service charge is included by law in all café and restaurant bills ('service compris'). Leaving €1 to €2 in spare coins for great table service is customary.",
    cardVsCash: "Cards are common. Carry a little cash and check acceptance before you order.",
    benchmarks: [
      { name: "Espresso & Croissant", local: "€3.50", usd: "$3.76", icon: "☕" },
      { name: "Boeuf Bourguignon Bistro", local: "€16.00", usd: "$17.20", icon: "🍲" },
      { name: "Paris Metro Single (T+)", local: "€2.15", usd: "$2.31", icon: "🚇" },
      { name: "RER B Airport Train", local: "€11.80", usd: "$12.68", icon: "🚊" },
      { name: "Boutique Stay (1 night)", local: "€120.00", usd: "$129.00", icon: "🏨" },
      { name: "10GB Europe eSIM", local: "€15.00", usd: "$16.12", icon: "📱" }
    ],
    mapTitle: "Paris Arrondissements & River Seine Map",
    mapRadar: "RADAR: 48.8566° N, 2.3522° E • SEINE RIVER AXIS",
    pins: {
      eiffel: { title: "Eiffel Tower (Tour Eiffel)", icon: "🗼", x: 120, y: 170, color: "#0EA5E9", desc: "Iron Lady iconic monument built in 1889 • Champ de Mars", prompt: "Best photo spots and ticket tips for Eiffel Tower" },
      louvre: { title: "Musée du Louvre", icon: "🎨", x: 250, y: 150, color: "#F59E0B", desc: "World's largest museum & Mona Lisa • 1st Arrondissement", prompt: "How to beat the lines at the Louvre Museum" },
      montmartre: { title: "Sacré-Cœur & Montmartre", icon: "⛪", x: 260, y: 60, color: "#A855F7", desc: "Panoramic hilltop basilica & bohemian artists quarter", prompt: "Walking tour of Montmartre and Sacré-Cœur" },
      notredame: { title: "Notre-Dame Cathedral", icon: "🔔", x: 320, y: 180, color: "#22C55E", desc: "Masterpiece of French Gothic architecture • Île de la Cité", prompt: "Tell me about Notre-Dame and Île de la Cité" },
      champs: { title: "Arc de Triomphe", icon: "🏛️", x: 160, y: 110, color: "#F43F5E", desc: "Triumphal arch at the western end of the Champs-Élysées", prompt: "Visiting Arc de Triomphe and rooftop view" }
    }
  },
  nyc: {
    langCode: 'en-US',
    langName: 'English (US)',
    currency: 'USD',
    currencySymbol: '$',
    tippingRule: "18% - 22% Expected",
    tippingAdvice: "Tipping is customary and vital for service staff. 18%-20% for sit-down restaurants, $1-$2 per drink at bars, $2-$5 per bag for hotel bellhops.",
    cardVsCash: "Contactless payment is useful on transit. Keep a backup payment option.",
    benchmarks: [
      { name: "Cold Brew / Drip Coffee", local: "$4.50", usd: "$4.50", icon: "☕" },
      { name: "NY Pastrami on Rye", local: "$19.50", usd: "$19.50", icon: "🥪" },
      { name: "MTA Subway Tap (OMNY)", local: "$2.90", usd: "$2.90", icon: "🚇" },
      { name: "JFK AirTrain + LIRR", local: "$13.25", usd: "$13.25", icon: "🚊" },
      { name: "Manhattan Pod Hotel", local: "$145.00", usd: "$145.00", icon: "🏨" },
      { name: "10GB US Tourist eSIM", local: "$20.00", usd: "$20.00", icon: "📱" }
    ],
    mapTitle: "New York City Manhattan Transit Map",
    mapRadar: "RADAR: 40.7128° N, 74.0060° W • HUDSON & EAST RIVERS",
    pins: {
      timessq: { title: "Times Square & Broadway", icon: "✨", x: 230, y: 150, color: "#F59E0B", desc: "Neon crossroads of the world & Broadway theatre district", prompt: "How to get cheap Broadway tickets at TKTS booth" },
      centralpark: { title: "Central Park Great Lawn", icon: "🌲", x: 240, y: 70, color: "#22C55E", desc: "843-acre urban oasis in the center of Manhattan", prompt: "Best scenic spots inside Central Park" },
      empire: { title: "Empire State Building", icon: "🏙️", x: 250, y: 180, color: "#0EA5E9", desc: "102-story Art Deco skyscraper with 360-degree observation deck", prompt: "Empire State Building vs Top of the Rock" },
      brooklyn: { title: "Brooklyn Bridge", icon: "🌉", x: 300, y: 260, color: "#F43F5E", desc: "Iconic suspension bridge connecting Manhattan and Brooklyn", prompt: "Tips for walking the Brooklyn Bridge at sunset" }
    }
  },
  bali: {
    langCode: 'id-ID',
    langName: 'Indonesian',
    currency: 'IDR',
    currencySymbol: 'Rp',
    tippingRule: "5% - 10% Appreciated",
    tippingAdvice: "Tipping is not customary in local warungs, but 5%-10% or rounding up Rp 10,000–20,000 is warmly welcomed for drivers, spa therapists, and guides.",
    cardVsCash: "Cash Dominant (Keep Rp 2,000 / 5,000 notes for temple parking)",
    benchmarks: [
      { name: "Kopi Bali / Fresh Coconut", local: "Rp 25,000", usd: "$1.58", icon: "🥥" },
      { name: "Warung Nasi Goreng", local: "Rp 35,000", usd: "$2.21", icon: "🍛" },
      { name: "Scooter Rental (Full Day)", local: "Rp 85,000", usd: "$5.37", icon: "🛵" },
      { name: "Airport Grab to Canggu", local: "Rp 220,000", usd: "$13.92", icon: "🚖" },
      { name: "Tropical Bamboo Villa", local: "Rp 450,000", usd: "$28.48", icon: "🏡" },
      { name: "10GB Telkomsel eSIM", local: "Rp 120,000", usd: "$7.59", icon: "📱" }
    ],
    mapTitle: "Bali Island Coastline & Temple Radar",
    mapRadar: "RADAR: 8.3405° S, 115.0920° E • BALI SEA",
    pins: {
      ubud: { title: "Ubud Monkey Forest & Rice Terraces", icon: "🐒", x: 280, y: 100, color: "#22C55E", desc: "Sacred sanctuary with over 1,000 long-tailed macaques", prompt: "Etiquette with monkeys at Ubud Monkey Forest" },
      tanahlot: { title: "Tanah Lot Sea Temple", icon: "⛩️", x: 180, y: 150, color: "#F59E0B", desc: "Ancient Hindu temple perched on an offshore rock formation", prompt: "Best sunset time for Tanah Lot" },
      uluwatu: { title: "Uluwatu Cliff Temple & Kecak Dance", icon: "🔥", x: 220, y: 260, color: "#F43F5E", desc: "Dramatic 70m ocean cliff temple with fire trance dance", prompt: "Booking Kecak fire dance at Uluwatu" }
    }
  },
  rome: {
    langCode: 'it-IT',
    langName: 'Italian',
    currency: 'EUR',
    currencySymbol: '€',
    tippingRule: "Coperto on Bill (€1-2 Spare Coins)",
    tippingAdvice: "Most Italian trattorias add a 'Coperto' (bread/cover fee €1-3 per person) to the bill. Extra tipping is not required, but rounding up a couple euros is polite.",
    cardVsCash: "Cards are common; small cash can help at kiosks and some public facilities.",
    benchmarks: [
      { name: "Espresso al Banco (Bar)", local: "€1.20", usd: "$1.29", icon: "☕" },
      { name: "Classic Cacio e Pepe", local: "€12.00", usd: "$12.90", icon: "🍝" },
      { name: "ATAC Metro Single (100 min)", local: "€1.50", usd: "$1.61", icon: "🚇" },
      { name: "Leonardo Express Train", local: "€14.00", usd: "$15.05", icon: "🚊" },
      { name: "Trastevere Boutique Room", local: "€95.00", usd: "$102.15", icon: "🏨" },
      { name: "10GB Italy eSIM", local: "€14.00", usd: "$15.05", icon: "📱" }
    ],
    mapTitle: "Rome Historic Center & Tiber River Map",
    mapRadar: "RADAR: 41.9028° N, 12.4964° E • TIBER RIVER BEND",
    pins: {
      colosseum: { title: "Colosseum & Roman Forum", icon: "⚔️", x: 300, y: 180, color: "#F59E0B", desc: "World's largest ancient amphitheatre built in 70-80 AD", prompt: "How to book underground Colosseum tickets" },
      vatican: { title: "Vatican City & St. Peter's", icon: "🇻🇦", x: 130, y: 110, color: "#0EA5E9", desc: "Sistine Chapel, Michelangelo's Pieta, and papal basilica", prompt: "Dress code and skipping lines at the Vatican" },
      trevi: { title: "Trevi Fountain (Fontana di Trevi)", icon: "🪙", x: 260, y: 130, color: "#22C55E", desc: "Baroque fountain; toss a coin over your left shoulder", prompt: "Coin tossing legend at Trevi Fountain" }
    }
  },
  dubai: {
    langCode: 'ar-SA',
    langName: 'Arabic',
    currency: 'AED',
    currencySymbol: 'AED',
    tippingRule: "10% - 15% Standard",
    tippingAdvice: "While upscale venues include a municipality service fee, waiters often do not receive it directly. 10%-15% cash or card tip is customary for good service.",
    cardVsCash: "A Nol card is useful for public transit. Check card acceptance and keep a backup payment method.",
    benchmarks: [
      { name: "Cardamom Karak Chai", local: "AED 3.00", usd: "$0.82", icon: "☕" },
      { name: "Chicken Shawarma Plate", local: "AED 18.00", usd: "$4.90", icon: "🥙" },
      { name: "Dubai Metro Silver Card (Zone 1)", local: "AED 5.00", usd: "$1.36", icon: "🚇" },
      { name: "Dubai Airport Metro Direct", local: "AED 7.50", usd: "$2.04", icon: "🚊" },
      { name: "Downtown Marina Hotel", local: "AED 380.00", usd: "$103.54", icon: "🏨" },
      { name: "10GB UAE Tourist eSIM", local: "AED 110.00", usd: "$29.97", icon: "📱" }
    ],
    mapTitle: "Dubai Coastal & Sheikh Zayed Radar",
    mapRadar: "RADAR: 25.2048° N, 55.2708° E • ARABIAN GULF COAST",
    pins: {
      burjkhalifa: { title: "Burj Khalifa & Dubai Mall", icon: "🏙️", x: 270, y: 140, color: "#0EA5E9", desc: "World's tallest skyscraper (828m) and Dubai Fountain", prompt: "At the Top Burj Khalifa observation deck tips" },
      creek: { title: "Dubai Creek & Gold Souk", icon: "⛵", x: 340, y: 70, color: "#F59E0B", desc: "Take a traditional AED 1 abra wooden boat across the creek", prompt: "Bargaining tips at the Gold Souk" },
      palm: { title: "Palm Jumeirah & Atlantis", icon: "🌴", x: 150, y: 220, color: "#22C55E", desc: "Iconic palm tree-shaped archipelago & Aquaventure", prompt: "Palm Monorail transit tips" }
    }
  },
  goa: {
    langCode: 'hi-IN',
    langName: 'Hindi',
    currency: 'INR',
    currencySymbol: '₹',
    tippingRule: "5% - 10% in Restaurants",
    tippingAdvice: "5% to 10% is customary at beach shacks and restaurants if no service charge is already added. UPI payments (PhonePe/GPay) and cash are ubiquitous.",
    cardVsCash: "Cash & UPI QR Dominant (Keep cash for beach sunbeds & scooter fuel)",
    benchmarks: [
      { name: "South Indian Filter Coffee", local: "₹40", usd: "$0.48", icon: "☕" },
      { name: "Goan Fish Thali", local: "₹250", usd: "$2.97", icon: "🍛" },
      { name: "Activa Scooter Rental (Day)", local: "₹400", usd: "$4.76", icon: "🛵" },
      { name: "GoaMiles Airport Taxi (Mopa)", local: "₹1,400", usd: "$16.66", icon: "🚖" },
      { name: "Beach Heritage Cottage", local: "₹2,200", usd: "$26.19", icon: "🏖️" },
      { name: "10GB Jio/Airtel 5G eSIM", local: "₹349", usd: "$4.15", icon: "📱" }
    ],
    mapTitle: "Goa Coastline & Heritage Radar",
    mapRadar: "RADAR: 15.2993° N, 74.1240° E • ARABIAN SEA",
    pins: {
      aguada: { title: "Fort Aguada & Lighthouse", icon: "🏰", x: 180, y: 120, color: "#0EA5E9", desc: "17th-century Portuguese fortress overlooking Sinquerim Beach", prompt: "History and sunset view from Fort Aguada" },
      bomjesus: { title: "Basilica of Bom Jesus", icon: "⛪", x: 280, y: 160, color: "#F59E0B", desc: "UNESCO World Heritage holding relics of St. Francis Xavier", prompt: "Visiting Basilica of Bom Jesus in Old Goa" },
      anjuna: { title: "Anjuna Beach & Flea Market", icon: "🏖️", x: 160, y: 70, color: "#22C55E", desc: "Famous hippie trance beach & Wednesday flea market", prompt: "Tips for Anjuna flea market and beach shacks" }
    }
  },
  london: {
    langCode: 'en-GB',
    langName: 'English (UK)',
    currency: 'GBP',
    currencySymbol: '£',
    tippingRule: "12.5% Optional Service Charge",
    tippingAdvice: "Most London sit-down restaurants add an optional 12.5% service charge to the bill. At traditional pubs when ordering at the bar, tipping is not expected.",
    cardVsCash: "Contactless bank cards are useful on transit. Check fare rules and keep a backup payment method.",
    benchmarks: [
      { name: "Flat White / Tea", local: "£3.60", usd: "$4.61", icon: "☕" },
      { name: "Haddock Fish & Chips", local: "£14.50", usd: "$18.59", icon: "🐟" },
      { name: "Tube Fare (Zone 1 Peak)", local: "£2.80", usd: "$3.59", icon: "🚇" },
      { name: "Elizabeth Line Heathrow", local: "£13.30", usd: "$17.05", icon: "🚊" },
      { name: "Boutique West End Room", local: "£135.00", usd: "$173.07", icon: "🏨" },
      { name: "10GB UK eSIM", local: "£12.00", usd: "$15.38", icon: "📱" }
    ],
    mapTitle: "London River Thames & Tube Corridor Map",
    mapRadar: "RADAR: 51.5074° N, 0.1278° W • RIVER THAMES MEANDER",
    pins: {
      bigben: { title: "Big Ben & Westminster", icon: "🕰️", x: 210, y: 180, color: "#F59E0B", desc: "Elizabeth Tower & Houses of Parliament alongside River Thames", prompt: "Best photography angles for Big Ben and Westminster" },
      towerbridge: { title: "Tower Bridge & Tower of London", icon: "🏰", x: 360, y: 170, color: "#0EA5E9", desc: "Victorian suspension bridge & historic royal palace", prompt: "Tower Bridge glass floor walkway and bridge lift schedule" },
      britishmuseum: { title: "The British Museum", icon: "🏛️", x: 230, y: 100, color: "#22C55E", desc: "Rosetta Stone, Egyptian mummies, and Parthenon Sculptures", prompt: "Must-see highlights in 2 hours at the British Museum" }
    }
  }
};

const CURRENCY_RATES_AS_OF = "2026-11-20"; // Frankfurter reference snapshot, not a live quote
const CURRENCY_USD_RATES = {
  USD: 1.0,
  EUR: 0.91,
  GBP: 0.76,
  INR: 93.11,
  JPY: 159.66,
  IDR: 18250.0,
  AED: 3.67,
  AUD: 1.49,
  CAD: 1.43,
  SGD: 1.29
};

const CURRENCY_SYMBOLS = {
  USD: "$", EUR: "€", GBP: "£", INR: "₹", JPY: "¥", IDR: "Rp", AED: "AED", AUD: "A$", CAD: "C$", SGD: "S$"
};

// ==================== OFFLINE SCHEMATIC VECTOR MAP ====================
let currentMapPins = {};

function highlightMapPin(key) {
  const pin = currentMapPins[key];
  if (!pin) return;

  const iconEl = document.getElementById("mapPinIcon");
  const titleEl = document.getElementById("mapPinTitle");
  const descEl = document.getElementById("mapPinDesc");
  const btnEl = document.getElementById("mapPinActionBtn");

  if (iconEl) iconEl.textContent = pin.icon || "📍";
  if (titleEl) titleEl.textContent = pin.title || key;
  if (descEl) descEl.textContent = pin.desc || "";
  if (btnEl) {
    btnEl.onclick = () => askPrompt(pin.prompt || `Tell me about ${pin.title}`);
  }
}

function initPlannerMap() {
  const wrapper = document.getElementById("tokyoMapWrapper");
  if (!wrapper) return;

  const data = getActiveData();
  if (data.isCustomDraft) {
    currentMapPins = {};
    wrapper.innerHTML = '<div class="p-8 rounded-2xl bg-slate-900/80 border border-white/10 text-center text-xs text-slate-400">No verified offline map is available for this trip draft.</div>';
    return;
  }
  const cfg = DESTINATION_CONFIGS[currentDestination] || DESTINATION_CONFIGS.tokyo;
  currentMapPins = cfg.pins || {};

  // Build pins SVG
  const pinsSvg = Object.entries(currentMapPins).map(([k, p]) => `
    <g class="cursor-pointer group" onclick="highlightMapPin('${k}')">
      <circle cx="${p.x}" cy="${p.y}" r="15" fill="${p.color}" fill-opacity="0.2" filter="url(#glow)"/>
      <circle cx="${p.x}" cy="${p.y}" r="6" fill="${p.color}" stroke="#FFFFFF" stroke-width="2"/>
      <text x="${p.x}" y="${p.y - 12}" text-anchor="middle" fill="#FFFFFF" font-size="10" font-weight="bold">${p.title.split(' ')[0]}</text>
      <text x="${p.x}" y="${p.y + 18}" text-anchor="middle" fill="#94A3B8" font-size="8">${p.desc.split('•')[1] || ''}</text>
    </g>
  `).join("");

  wrapper.innerHTML = `
    <div class="flex items-center justify-between text-[10px] text-slate-500 font-mono mb-2 px-1">
      <span>${cfg.mapRadar}</span>
      <span class="text-emerald-400 flex items-center"><span class="w-1.5 h-1.5 rounded-full bg-emerald-400 mr-1 animate-pulse"></span>SCHEMATIC GUIDE</span>
    </div>

    <!-- Vector Blueprint SVG (Pure offline graphics, zero tile downloads, zero API key) -->
    <svg viewBox="0 0 500 320" class="w-full h-56 rounded-xl bg-slate-900/90 shadow-inner select-none">
      <defs>
        <pattern id="grid" width="25" height="25" patternUnits="userSpaceOnUse">
          <path d="M 25 0 L 0 0 0 25" fill="none" stroke="rgba(255,255,255,0.03)" stroke-width="1"/>
        </pattern>
        <filter id="glow" x="-20%" y="-20%" width="140%" height="140%">
          <feGaussianBlur stdDeviation="3" result="blur" />
          <feComposite in="SourceGraphic" in2="blur" operator="over" />
        </filter>
      </defs>
      <rect width="500" height="320" fill="url(#grid)" />

      <!-- Transit Corridor River / Bay Water Contour -->
      <path d="M 50 320 Q 200 240 320 280 T 500 220 L 500 320 Z" fill="rgba(14, 165, 233, 0.08)" stroke="rgba(14, 165, 233, 0.25)" stroke-width="1.5" stroke-dasharray="3 3"/>
      <path d="M 400 0 Q 360 80 340 160 T 360 320" fill="none" stroke="rgba(56, 189, 248, 0.3)" stroke-width="3.5" stroke-linecap="round"/>

      <!-- Core Transit Loop / Highway -->
      <path d="M 120 200 Q 100 140 130 90 T 240 40 T 360 60 T 380 160 T 340 240 T 200 260 Z" fill="none" stroke="#22C55E" stroke-width="2" stroke-dasharray="6 4" opacity="0.6"/>

      <!-- Landmark Interactive Nodes -->
      ${pinsSvg}
    </svg>

    <!-- Selected Landmark Drawer Card -->
    <div id="selectedMapCard" class="mt-3 p-3 rounded-xl bg-slate-900 border border-white/10 flex items-center justify-between">
      <div class="flex items-center space-x-3">
        <div id="mapPinIcon" class="w-8 h-8 rounded-lg bg-emerald-500/20 text-emerald-400 flex items-center justify-center font-bold text-sm">
          ${Object.values(currentMapPins)[0]?.icon || "📍"}
        </div>
        <div>
          <h5 id="mapPinTitle" class="font-bold text-xs text-white">${Object.values(currentMapPins)[0]?.title || "Select a Landmark"}</h5>
          <p id="mapPinDesc" class="text-[11px] text-slate-400">${Object.values(currentMapPins)[0]?.desc || "Click any pin on radar"}</p>
        </div>
      </div>
      <button id="mapPinActionBtn" onclick="askPrompt('${Object.values(currentMapPins)[0]?.prompt || "Tell me about this city"}')" class="px-3 py-1 rounded-full bg-emerald-500/20 hover:bg-emerald-500 text-emerald-300 hover:text-white text-[10px] font-semibold transition">
        Ask AI
      </button>
    </div>
  `;
}

// ==================== OFFLINE CURRENCY & BUDGET ENGINE ====================
function renderCurrencyTab() {
  const data = getActiveData();
  const cfg = DESTINATION_CONFIGS[currentDestination] || DESTINATION_CONFIGS.tokyo;
  const toSelect = document.getElementById("currencyToSelect");
  const targetBadge = document.getElementById("activeCurrencyCodeBadge");
  const tippingCard = document.getElementById("tippingDetailedCard");
  const benchmarksGrid = document.getElementById("costBenchmarksGrid");

  if (data.isCustomDraft) {
    if (toSelect) {
      toSelect.value = "";
      toSelect.disabled = true;
    }
    if (targetBadge) targetBadge.textContent = "Destination currency not set";
    if (tippingCard) tippingCard.innerHTML = '<div class="p-3 rounded-xl bg-slate-950/80 border border-white/5 text-slate-400">No verified local payment guidance is available in this trip draft.</div>';
    if (benchmarksGrid) benchmarksGrid.innerHTML = '<div class="col-span-full p-4 rounded-xl bg-slate-950/60 border border-white/5 text-xs text-slate-400">No verified local price data is available in this trip draft.</div>';
    if (document.getElementById("currencyFormulaText")) document.getElementById("currencyFormulaText").textContent = "Set a destination currency to calculate an estimate.";
    return;
  }

  if (toSelect) {
    toSelect.disabled = false;
    toSelect.value = cfg.currency;
  }
  if (targetBadge) targetBadge.textContent = `Target: ${cfg.currency} (${cfg.currencySymbol})`;

  // Tipping Card Details
  if (tippingCard) {
    tippingCard.innerHTML = `
      <div class="p-3 rounded-xl bg-slate-950/80 border border-white/5 space-y-1.5">
        <div class="flex items-center justify-between">
          <span class="text-slate-400 font-semibold">Tipping Standard:</span>
          <span class="text-amber-300 font-bold">${cfg.tippingRule}</span>
        </div>
        <p class="text-[11px] text-slate-400">${cfg.tippingAdvice}</p>
      </div>
      <div class="p-3 rounded-xl bg-slate-950/80 border border-white/5 space-y-1.5">
        <div class="flex items-center justify-between">
          <span class="text-slate-400 font-semibold">Payment Culture:</span>
          <span class="text-emerald-300 font-bold">Payment tips</span>
        </div>
        <p class="text-[11px] text-slate-400">${cfg.cardVsCash}</p>
      </div>
    `;
  }

  // Benchmarks Grid
  if (benchmarksGrid) {
    benchmarksGrid.innerHTML = (cfg.benchmarks || []).map(b => `
      <div class="glass-card rounded-2xl p-4 border border-white/10 flex flex-col justify-between space-y-2 hover:border-white/20 transition">
        <div class="text-2xl">${b.icon}</div>
        <div>
          <div class="text-[11px] text-slate-400 font-medium leading-tight">${b.name}</div>
          <div class="text-base font-extrabold text-white mt-1">${b.local}</div>
          <div class="text-[10px] text-emerald-400 font-mono">≈ ${b.usd} USD</div>
        </div>
      </div>
    `).join("");
  }

  recalculateCurrency();
}

function recalculateCurrency() {
  const fromSelect = document.getElementById("currencyFromSelect");
  const toSelect = document.getElementById("currencyToSelect");
  const inputEl = document.getElementById("currencyFromInput");
  const resultEl = document.getElementById("currencyToResult");
  const fromSymbolEl = document.getElementById("currencyFromSymbol");
  const toSymbolEl = document.getElementById("currencyToSymbol");
  const formulaEl = document.getElementById("currencyFormulaText");

  if (!fromSelect || !toSelect || !inputEl || !resultEl) return;

  const fromCurr = fromSelect.value;
  const toCurr = toSelect.value;
  const amount = parseFloat(inputEl.value) || 0;

  if (!fromSelect.value || !toSelect.value) {
    if (resultEl) resultEl.textContent = "—";
    if (formulaEl) formulaEl.textContent = "Set a destination currency to calculate an estimate.";
    return;
  }

  if (fromSymbolEl) fromSymbolEl.textContent = CURRENCY_SYMBOLS[fromCurr] || fromCurr;
  if (toSymbolEl) toSymbolEl.textContent = CURRENCY_SYMBOLS[toCurr] || toCurr;

  const fromRate = CURRENCY_USD_RATES[fromCurr] || 1.0;
  const toRate = CURRENCY_USD_RATES[toCurr] || 1.0;

  // Convert via USD anchor
  const amountInUSD = amount / fromRate;
  const converted = amountInUSD * toRate;

  // Format nicely
  let formattedResult = "";
  if (toCurr === "JPY" || toCurr === "IDR" || toCurr === "INR") {
    formattedResult = Math.round(converted).toLocaleString();
  } else {
    formattedResult = converted.toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 });
  }

  resultEl.textContent = formattedResult;

  if (formulaEl) {
    const singleUnit = (1 / fromRate) * toRate;
    const inverse = 1 / singleUnit;
    formulaEl.innerHTML = `
      <span>Reference rate: 1 ${fromCurr} = ${singleUnit < 1 ? singleUnit.toFixed(4) : singleUnit.toFixed(2)} ${toCurr}</span>
      <span class="text-amber-300 font-mono text-xs">${CURRENCY_RATES_AS_OF} • Frankfurter reference snapshot • not live</span>
    `;
  }
}

function swapCurrencies() {
  const fromSelect = document.getElementById("currencyFromSelect");
  const toSelect = document.getElementById("currencyToSelect");
  if (!fromSelect || !toSelect) return;

  const tmp = fromSelect.value;
  fromSelect.value = toSelect.value;
  toSelect.value = tmp;
  recalculateCurrency();
}

function setCurrencyInput(amt) {
  const inputEl = document.getElementById("currencyFromInput");
  if (inputEl) {
    inputEl.value = amt;
    recalculateCurrency();
  }
}

// ==================== NATIVE OFFLINE VOICE PRONUNCIATION (TTS) ====================
let currentSpeechSpeed = 1.0;

function setSpeechSpeed(speed) {
  currentSpeechSpeed = speed;
  const btnNorm = document.getElementById("speedBtnNormal");
  const btnSlow = document.getElementById("speedBtnSlow");
  if (speed === 1.0) {
    btnNorm?.classList.add("bg-emerald-500", "text-white", "font-bold");
    btnNorm?.classList.remove("bg-white/5", "text-slate-300");
    btnSlow?.classList.remove("bg-emerald-500", "text-white", "font-bold");
    btnSlow?.classList.add("bg-white/5", "text-slate-300");
  } else {
    btnSlow?.classList.add("bg-emerald-500", "text-white", "font-bold");
    btnSlow?.classList.remove("bg-white/5", "text-slate-300");
    btnNorm?.classList.remove("bg-emerald-500", "text-white", "font-bold");
    btnNorm?.classList.add("bg-white/5", "text-slate-300");
  }
}

function speakPhrase(text, btnEl) {
  if (!('speechSynthesis' in window)) {
    alert("Speech Synthesis is not supported in this browser.");
    return;
  }

  window.speechSynthesis.cancel();

  const cfg = DESTINATION_CONFIGS[currentDestination] || { langCode: 'en-US' };
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = cfg.langCode;
  utterance.rate = currentSpeechSpeed;

  const voices = window.speechSynthesis.getVoices();
  const langPrefix = cfg.langCode.split('-')[0].toLowerCase();
  const matchingVoice = voices.find(v => v.lang.toLowerCase().startsWith(langPrefix));
  if (matchingVoice) {
    utterance.voice = matchingVoice;
  }

  if (btnEl) {
    const icon = btnEl.querySelector("i") || btnEl;
    icon.className = "fa-solid fa-volume-high text-emerald-400 scale-125 transition duration-200 animate-pulse";
    utterance.onend = () => {
      icon.className = "fa-solid fa-volume-high text-slate-400";
    };
    utterance.onerror = () => {
      icon.className = "fa-solid fa-volume-high text-slate-400";
    };
  }

  window.speechSynthesis.speak(utterance);
}

// ==================== PWA INSTALL MANAGEMENT ====================
let deferredPWAEvent = null;

async function initOfflineSupport() {
  const status = document.getElementById("offlineCacheStatus");
  if (!status) return;
  const setStatus = (message, ready = false) => {
    status.textContent = message;
    status.className = `mt-3 text-xs ${ready ? "text-emerald-300" : "text-amber-200"}`;
  };
  if (!("serviceWorker" in navigator) || !window.isSecureContext) {
    setStatus("This browser or address does not support the app’s offline cache. Open SkyMate over HTTPS or localhost.");
    return;
  }
  try {
    await navigator.serviceWorker.register("./sw.js");
    const activeRegistration = await Promise.race([
      navigator.serviceWorker.ready,
      new Promise((resolve) => window.setTimeout(() => resolve(null), 10000))
    ]);
    if (!activeRegistration) throw new Error("Offline cache activation timed out");
    setStatus("App files are cached on this device. Photos cache as they load; uncached remote photos need internet.", true);
  } catch (error) {
    setStatus("Offline cache could not start. Reload while online, then check this status again.");
    console.warn("[SkyMate] Offline cache registration failed", error);
  }
}

function initPWAInstall() {
  window.addEventListener('beforeinstallprompt', (e) => {
    e.preventDefault();
    deferredPWAEvent = e;
    const btn = document.getElementById('pwaInstallHeaderBtn');
    if (btn) btn.classList.remove('hidden');
    console.log('[SkyMate] PWA Install prompt captured');
  });

  window.addEventListener('appinstalled', () => {
    deferredPWAEvent = null;
    const btn = document.getElementById('pwaInstallHeaderBtn');
    if (btn) btn.classList.add('hidden');
    console.log('[SkyMate] App installed successfully');
  });
}

function triggerPWAInstall() {
  const modal = document.getElementById('installModal');
  if (deferredPWAEvent) {
    deferredPWAEvent.prompt();
    deferredPWAEvent.userChoice.then((choice) => {
      if (choice.outcome === 'accepted') {
        console.log('[SkyMate] User accepted the installation');
      }
      deferredPWAEvent = null;
    });
  } else {
    if (modal) {
      modal.classList.remove('hidden');
      modal.classList.add('flex');
    }
  }
}

function executeNativeInstall() {
  if (deferredPWAEvent) {
    deferredPWAEvent.prompt();
  } else {
    alert("To install on Chrome or Android: Tap the three dots menu ⋮ in your browser and select 'Install app' or 'Add to Home screen'.");
  }
}

function closeInstallModal() {
  const modal = document.getElementById('installModal');
  if (modal) {
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  }
}

// Render Landmarks as High-Fidelity Cards (Travely style)
function renderLandmarks() {
  const container = document.getElementById("landmarksCardsGrid");
  if (!container) return;

  const data = getActiveData();
  const countBadge = document.getElementById("landmarkCountBadge");
  if (countBadge) countBadge.textContent = data.isCustomDraft
    ? "Personal trip draft"
    : `${data.landmarks?.length || 0} places in this guide`;
  if (!data.landmarks?.length) {
    container.innerHTML = '<div class="col-span-full p-8 rounded-3xl glass-pill border border-white/10 text-center text-xs text-slate-400">No verified attractions are included in this personal trip draft.</div>';
    return;
  }
  container.innerHTML = (data.landmarks || []).map(l => `
    <div class="glass-card rounded-3xl overflow-hidden border border-white/10 flex flex-col justify-between group hover:border-white/20 transition duration-300 shadow-xl">
      <div class="relative h-48 overflow-hidden">
        <img src="${escapeHTMLAttribute(l.image || "")}" alt="${escapeHTMLAttribute(l.name)}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src='${imageFallbackDataUri(l.category)}'" class="w-full h-full object-cover group-hover:scale-105 transition duration-500">
        <div class="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/20 to-transparent"></div>
        
        <!-- Top Badges -->
        <div class="absolute top-3 left-3 right-3 flex items-center justify-between">
          <span class="text-[10px] font-bold px-2.5 py-1 rounded-full glass-pill text-white tracking-wide">
            ${l.category}
          </span>
          <button onclick="bookmarkPlace('${l.id}', '${l.name}')" class="w-8 h-8 rounded-full glass-pill flex items-center justify-center text-white/80 hover:text-rose-400 hover:bg-rose-500/20 transition" title="Save Offline">
            <i class="fa-regular fa-heart text-xs"></i>
          </button>
        </div>

        <!-- Rating & Neighborhood -->
        <div class="absolute bottom-3 left-3 right-3 flex items-center justify-between text-xs">
          <span class="text-emerald-300 font-semibold"><i class="fa-solid fa-location-dot mr-1 text-emerald-400"></i>${l.neighborhood}</span>
          <span title="Remote reference images may not show this exact place." class="glass-pill px-2 py-0.5 rounded-full text-slate-200 text-[10px]">${imageSourceLabel(l.image)}</span>
        </div>
      </div>

      <div class="p-5 flex-1 flex flex-col justify-between space-y-3">
        <div>
          <h3 class="font-bold text-lg text-white group-hover:text-emerald-300 transition">${l.name}</h3>
          <p class="text-sm text-slate-300 mt-1 leading-relaxed">${l.description}</p>
        </div>

        <div class="pt-3 border-t border-white/5 flex items-center justify-between text-xs">
          <span class="text-amber-200 text-xs leading-relaxed mr-2 min-w-0 flex-1 break-words">
            <i class="fa-solid fa-lightbulb text-amber-400 mr-1"></i>${l.tips}
          </span>
          <button onclick="askPrompt('Tell me about ${l.name}')" class="shrink-0 px-3 py-1.5 rounded-full glass-pill hover:bg-emerald-500/20 text-emerald-300 text-[11px] font-semibold transition">
            Ask AI
          </button>
        </div>
      </div>
    </div>
  `).join("");
}

// Render Foods Cards
function renderFoods() {
  const container = document.getElementById("foodCardsGrid");
  if (!container) return;

  const data = getActiveData();
  if (!data.foods?.length) {
    container.innerHTML = '<div class="col-span-full p-8 rounded-3xl glass-pill border border-white/10 text-center text-xs text-slate-400">No verified local food guide is included in this personal trip draft.</div>';
    return;
  }
  const foods = data.foods || [];
  container.innerHTML = foods.map((f, index) => `
    <div class="glass-card rounded-3xl overflow-hidden border border-white/10 flex flex-col justify-between group hover:border-white/20 transition duration-300 shadow-xl ${foods.length % 2 === 1 && index === foods.length - 1 ? 'md:col-span-2' : ''}">
      <div class="relative h-44 overflow-hidden">
        <img src="${escapeHTMLAttribute(f.image || "")}" alt="${escapeHTMLAttribute(f.name)}" loading="lazy" decoding="async" onerror="this.onerror=null;this.src='${imageFallbackDataUri(f.category)}'" class="w-full h-full object-cover group-hover:scale-105 transition duration-500">
        <div class="absolute inset-0 bg-gradient-to-t from-slate-950 via-slate-950/20 to-transparent"></div>
        <div class="absolute top-3 right-3">
          <span class="text-xs font-bold px-2.5 py-1 rounded-full bg-emerald-500/20 text-emerald-300 border border-emerald-500/30">
            ${f.price}
          </span>
        </div>
        <div class="absolute bottom-3 left-3 right-3 flex items-center justify-between gap-2">
          <span class="text-xs text-slate-200 font-medium">${f.category}</span>
          <span title="Remote reference images may not show this exact dish." class="text-[10px] px-2 py-1 rounded-full bg-slate-950/80 text-slate-200 border border-white/15">${imageSourceLabel(f.image)}</span>
        </div>
      </div>
      <div class="p-5 space-y-2">
        <h3 class="font-bold text-lg text-white">${f.name} <span class="text-xs text-slate-400 font-normal">(${f.local_name})</span></h3>
        <p class="text-sm text-slate-300 leading-relaxed">${f.description}</p>
        <p class="text-xs text-emerald-100/75 leading-relaxed"><span class="font-semibold text-emerald-300">Dietary:</span> ${f.dietary_notes || "Ask the venue about ingredients and allergens."}</p>
        <div class="pt-2 text-xs text-slate-300">
          <span class="text-emerald-400 font-semibold">Where:</span> ${f.where}
        </div>
      </div>
    </div>
  `).join("");
}

// Render Phrases
function renderPhrases() {
  const container = document.getElementById("phrasesList");
  if (!container) return;

  const data = getActiveData();
  if (!data.phrases?.length) {
    container.innerHTML = '<div class="col-span-full p-8 rounded-3xl glass-pill border border-white/10 text-center text-xs text-slate-400">No verified phrase pack is included in this personal trip draft.</div>';
    return;
  }
  const cfg = DESTINATION_CONFIGS[currentDestination] || { langCode: 'en-US', langName: 'English' };

  // Update language indicator badge
  const ttsEl = document.getElementById("ttsLangIndicator");
  if (ttsEl) {
    ttsEl.textContent = `${cfg.langCode} • ${cfg.langName} Voice`;
  }

  container.innerHTML = (data.phrases || []).map(p => `
    <div class="glass-card rounded-2xl p-5 border border-white/10 flex flex-col justify-between hover:border-white/20 transition group">
      <div>
        <div class="flex items-center justify-between text-xs text-emerald-400 font-medium">
          <span>${p.en}</span>
          <button onclick="speakPhrase('${p.jp.replace(/'/g, "\\'")}', this)" class="w-8 h-8 rounded-full glass-pill flex items-center justify-center text-slate-400 hover:text-white hover:bg-emerald-500/20 transition shadow-sm" title="Play using an installed device voice">
            <i class="fa-solid fa-volume-high text-xs"></i>
          </button>
        </div>
        <div class="text-xl font-bold text-white mt-1 group-hover:text-emerald-300 transition">${p.jp}</div>
        <div class="text-xs text-amber-400 font-mono mt-0.5">${p.romaji}</div>
      </div>
      <div class="mt-3 text-xs text-slate-400 pt-2 border-t border-white/5 flex items-center justify-between">
        <span><i class="fa-solid fa-circle-info mr-1 text-slate-500"></i> ${p.tip}</span>
        <span class="text-[10px] text-emerald-400 font-semibold cursor-pointer hover:underline" onclick="speakPhrase('${p.jp.replace(/'/g, "\\'")}', this.parentElement.parentElement.querySelector('button'))">🔊 Play</span>
      </div>
    </div>
  `).join("");
}

// Render Quiz (Matching Image 4: Big tactile rounded cards + Vibrant Lime selection)
function renderQuiz() {
  const container = document.getElementById("quizContainer");
  if (!container) return;

  const data = getActiveData();
  if (!data.quizzes?.length) {
    container.innerHTML = '<div class="p-8 rounded-3xl glass-pill border border-white/10 text-center text-xs text-slate-400">No destination quiz is included in this personal trip draft.</div>';
    return;
  }
  container.innerHTML = (data.quizzes || []).map((q, qIdx) => `
    <div class="glass-card rounded-3xl p-6 border border-white/10 space-y-4">
      <div class="flex items-center space-x-2">
        <span class="w-6 h-6 rounded-full bg-emerald-500/20 text-emerald-400 text-xs font-bold flex items-center justify-center">
          ${qIdx + 1}
        </span>
        <h3 class="text-base font-bold text-white">${q.question}</h3>
      </div>

      <!-- Big tactile cards (like DR Congo in image 4) -->
      <div class="space-y-3 pt-2">
        ${q.options.map((opt, optIdx) => `
          <button 
            onclick="handleQuizOption('${q.id}', ${optIdx}, ${q.correct}, this)"
            class="quiz-opt-btn w-full text-center py-4 px-6 rounded-2xl text-sm font-semibold glass-pill text-slate-200 hover:border-white/30 transition duration-200 shadow-sm block"
          >
            ${opt}
          </button>
        `).join("")}
      </div>
      <div id="quiz-msg-${q.id}" class="text-xs pt-1 hidden"></div>
    </div>
  `).join("");
}

function handleQuizOption(qId, selectedIdx, correctIdx, btnEl) {
  const parent = btnEl.parentElement;
  parent.querySelectorAll("button").forEach(b => b.disabled = true);
  const msgEl = document.getElementById(`quiz-msg-${qId}`);
  msgEl.classList.remove("hidden");

  if (selectedIdx === correctIdx) {
    // Exactly like Image 4 ("DR Congo"): High-contrast bright lime green button!
    btnEl.className = "w-full text-center py-4 px-6 rounded-2xl text-sm font-extrabold bg-[#B7F200] text-slate-950 transition duration-200 shadow-lg shadow-lime-500/20 block scale-[1.02]";
    msgEl.innerHTML = `<span class="text-emerald-400 font-semibold"><i class="fa-solid fa-circle-check mr-1"></i> Correct! Points recorded offline.</span>`;
    quizPoints++;
    document.getElementById("quizScore").textContent = quizPoints;

    queueSyncEvent("QUIZ_COMPLETED", { quiz_id: qId, score: quizPoints });
  } else {
    btnEl.className = "w-full text-center py-4 px-6 rounded-2xl text-sm font-semibold bg-rose-500/30 text-rose-200 border border-rose-500/50 block";
    msgEl.innerHTML = `<span class="text-rose-400 font-semibold"><i class="fa-solid fa-circle-xmark mr-1"></i> Incorrect. Good try!</span>`;
  }
}

function bookmarkPlace(placeId, name) {
  queueSyncEvent("PLACE_SAVED", { place_id: placeId, name });
  alert(`Saved "${name}" to offline wishlist! Will sync upon landing.`);
}

// Tokenized Search & AI
const STOP_WORDS = new Set(["a", "an", "the", "in", "on", "at", "to", "for", "of", "and", "or", "is", "are", "can", "i", "where", "what", "which", "how", "do", "does", "place", "places", "some", "any", "my", "me", "tell", "show"]);

function tokenizeQuery(text) {
  return text.toLowerCase()
    .replace(/[^\w\s]/g, ' ')
    .split(/\s+/)
    .filter(t => t.length > 1 && !STOP_WORDS.has(t));
}

function searchOffline(query) {
  const tokens = tokenizeQuery(query);
  if (tokens.length === 0) return [];

  const data = getActiveData();
  const scoredResults = [];
  const scoreText = (text, weight = 1) => {
    if (!text) return 0;
    const lower = text.toLowerCase();
    let score = 0;
    tokens.forEach(tok => {
      if (lower.includes(tok)) score += (tok.length * weight);
    });
    return score;
  };

  (data.foods || []).forEach(f => {
    let score = scoreText(f.name, 4) + scoreText(f.category, 3) + scoreText(f.description, 2) + scoreText(f.where, 3);
    if (score > 0) {
      scoredResults.push({
        score,
        type: "FOOD",
        title: f.name,
        body: `${f.description} Price: ${f.price}. Where: ${f.where}`
      });
    }
  });

  (data.landmarks || []).forEach(l => {
    let score = scoreText(l.name, 4) + scoreText(l.neighborhood, 3) + scoreText(l.category, 2) + scoreText(l.description, 2) + scoreText(l.tips, 2);
    if (score > 0) {
      scoredResults.push({
        score,
        type: "LANDMARK",
        title: l.name,
        body: `${l.neighborhood} — ${l.description} Tip: ${l.tips}`
      });
    }
  });

  (data.phrases || []).forEach(p => {
    let score = scoreText(p.en, 4) + scoreText(p.romaji, 3) + scoreText(p.tip, 2);
    if (score > 0) {
      scoredResults.push({
        score,
        type: "PHRASE",
        title: p.en,
        body: `${p.jp} (${p.romaji}) — ${p.tip}`
      });
    }
  });

  (data.overview?.etiquette || []).forEach(e => {
    let score = scoreText(e, 3);
    if (query.toLowerCase().includes("rule") || query.toLowerCase().includes("etiquette") || query.toLowerCase().includes("custom")) {
      score += 2;
    }
    if (score > 0) {
      scoredResults.push({
        score,
        type: "ETIQUETTE",
        title: "Cultural Rule",
        body: e
      });
    }
  });

  scoredResults.sort((a, b) => b.score - a.score);
  return scoredResults;
}

function handleChatSubmit(e) {
  e.preventDefault();
  const input = document.getElementById("chatInput");
  const text = input.value.trim();
  if (!text) return;
  askPrompt(text);
  input.value = "";
}

async function askPrompt(question) {
  switchTab('ai');
  appendUserMessage(question);

  try {
    const res = await fetch("/api/ai/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ destination_id: currentDestination, message: question })
    });
    if (res.ok) {
      const data = await res.json();
      if (data.sources && data.sources.length > 0) {
        let replyHtml = `<div class="space-y-3">
          <div class="text-[11px] font-bold text-emerald-400 uppercase tracking-wider flex items-center">
            <i class="fa-solid fa-bolt mr-1.5 text-amber-400"></i> Guide results (${currentDestination.toUpperCase()})
          </div>` + 
          data.sources.slice(0, 3).map(s => `
            <div class="p-3.5 rounded-2xl glass-pill border border-white/10 text-xs">
              <div class="flex items-center space-x-2 mb-1">
                <span class="text-[9px] font-extrabold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 uppercase">${escapeHTML(s.entity_type)}</span>
                <b class="text-white text-sm">${escapeHTML(s.title)}</b>
              </div>
              <p class="text-slate-300 leading-relaxed">${escapeHTML(s.body)}</p>
            </div>
          `).join("") + `</div>`;
        appendBotMessage(replyHtml);
        return;
      }
    }
  } catch (err) {}

  setTimeout(() => {
    const hits = searchOffline(question);
    let replyText = "";
    if (hits.length > 0) {
      replyText = `<div class="space-y-3">
        <div class="text-[11px] font-bold text-emerald-400 uppercase tracking-wider flex items-center">
          <i class="fa-solid fa-bolt mr-1.5 text-amber-400"></i> Offline guide matches
        </div>` + 
        hits.slice(0, 3).map(h => `
          <div class="p-3.5 rounded-2xl glass-pill border border-white/10 text-xs">
            <div class="flex items-center space-x-2 mb-1">
              <span class="text-[9px] font-extrabold px-2 py-0.5 rounded-full bg-emerald-500/20 text-emerald-300 uppercase">${escapeHTML(h.type)}</span>
              <b class="text-white text-sm">${escapeHTML(h.title)}</b>
            </div>
            <p class="text-slate-300 leading-relaxed">${escapeHTML(h.body)}</p>
          </div>
        `).join("") + `</div>`;
    } else {
      const activeData = getActiveData();
      replyText = activeData.isCustomDraft
        ? "This trip draft has no verified offline destination guide yet. Add your own researched notes or activate a curated guide before going offline."
        : `I couldn't find a direct match in the offline ${escapeHTML(activeData.destination || currentDestination)} guide. Try a landmark, food, phrase, or etiquette topic from this guide.`;
    }
    appendBotMessage(replyText);
  }, 120);
}

function appendUserMessage(text) {
  const history = document.getElementById("chatHistory");
  const div = document.createElement("div");
  div.className = "flex items-start justify-end space-x-3";
  div.innerHTML = `
    <div class="bg-gradient-to-r from-emerald-500 to-teal-600 text-white rounded-3xl rounded-tr-sm p-4 text-sm max-w-lg shadow-lg">
      <p>${escapeHTML(text)}</p>
    </div>
  `;
  history.appendChild(div);
  history.scrollTop = history.scrollHeight;
}

function appendBotMessage(html) {
  const history = document.getElementById("chatHistory");
  const div = document.createElement("div");
  div.className = "flex items-start space-x-3 max-w-xl";
  div.innerHTML = `
    <div class="w-8 h-8 rounded-xl bg-teal-600 flex items-center justify-center shrink-0 mt-1 shadow-md">
      <i class="fa-solid fa-robot text-xs text-white"></i>
    </div>
    <div class="glass-card p-4 rounded-3xl rounded-tl-sm border border-white/10 text-slate-200 text-sm w-full leading-relaxed">
      ${html}
    </div>
  `;
  history.appendChild(div);
  history.scrollTop = history.scrollHeight;
}

const catalogCountryGuideIds = {
  Japan: "tokyo",
  France: "paris",
  "United States": "nyc",
  Indonesia: "bali",
  Italy: "rome",
  "United Arab Emirates": "dubai",
  "United Kingdom": "london"
};

function renderDestinationSearchResults(query) {
  const panel = document.getElementById("destinationSearchResults");
  if (!panel) return;
  panel.replaceChildren();
  if (!query || !destinationCatalog) {
    panel.classList.add("hidden");
    return;
  }

  const normalized = query.toLocaleLowerCase();
  const entries = [
    ...(destinationCatalog.countries || []).map(name => ({
      name,
      type: "Country",
      country: name,
      aliases: destinationCatalog.country_aliases?.[name] || [],
      guideId: catalogCountryGuideIds[name] || publishedGuidePackages.find(packageEntry =>
        String(packageEntry.country || "").toLocaleLowerCase() === name.toLocaleLowerCase() && !packageEntry.region)?.destination_id || null
    })),
    ...(destinationCatalog.india_regions || []).map(region => ({
      name: region.name,
      type: region.type === "state" ? "Indian state" : "Indian union territory",
      country: "India",
      aliases: destinationCatalog.india_region_aliases?.[region.name] || [],
      guideId: region.guide_id || publishedGuidePackages.find(packageEntry =>
        String(packageEntry.region || "").toLocaleLowerCase() === String(region.name).toLocaleLowerCase())?.destination_id || null
    })),
    ...(destinationCatalog.cities || []).map(city => ({
      name: city.name,
      type: "City guide",
      country: city.country,
      aliases: [],
      guideId: city.guide_id || null
    })),
    ...publishedGuidePackages
      .filter(packageEntry => !(destinationCatalog.cities || []).some(city => city.guide_id === packageEntry.destination_id))
      .map(packageEntry => ({
        name: packageEntry.name,
        type: "City guide",
        country: packageEntry.country,
        aliases: [],
        guideId: packageEntry.destination_id
      }))
  ];

  const textOf = value => {
    if (Array.isArray(value)) return value.map(textOf).join(" ");
    if (value && typeof value === "object") return Object.values(value).map(textOf).join(" ");
    return typeof value === "string" || typeof value === "number" ? String(value) : "";
  };
  const addContentEntries = (guideId, guide, section, type, nameFor, viewTab) => {
    for (const content of guide[section] || []) {
      const contentText = type === "Place"
        ? [content.description, content.tips].filter(Boolean).join("\n\n")
        : type === "Food"
          ? [content.description, content.dietary_notes, content.where].filter(Boolean).join("\n\n")
          : type === "Phrase"
            ? [content.en || content.english, content.jp || content.translated, content.romaji || content.phonetic, content.tip || content.context_tip].filter(Boolean).join("\n")
            : type === "Quiz"
              ? [content.question, ...(content.options || []), content.exp || content.explanation].filter(Boolean).join("\n")
              : type === "Fact"
                ? [content.topic, content.fact].filter(Boolean).join("\n\n")
                : [content.description, content.where, content.tips, content.arrival_tips].filter(Boolean).join("\n\n");
      entries.push({
        name: nameFor(content),
        type,
        country: `${guide.destination}, ${guide.country}`,
        aliases: [],
        searchText: textOf(content),
        contentText,
        guideId,
        viewTab,
        contentSection: section
      });
    }
  };
  for (const [guideId, guide] of Object.entries(destinations)) {
    addContentEntries(guideId, guide, "landmarks", "Place", item => item.name || "Place", "explore");
    addContentEntries(guideId, guide, "foods", "Food", item => item.name || item.local_name || "Food", "explore");
    addContentEntries(guideId, guide, "phrases", "Phrase", item => item.en || item.english || item.name || "Phrase", "phrases");
    addContentEntries(guideId, guide, "quizzes", "Quiz", item => item.question || item.title || "Quiz", "quiz");
    addContentEntries(guideId, guide, "facts", "Fact", item => item.topic || item.title || "Fact", "ai");
    addContentEntries(guideId, guide, "hotels", "Stay", item => item.name || "Stay", "hotels");
    addContentEntries(guideId, guide, "airports", "Airport", item => item.name || "Airport", "hotels");
  }
  const filteredEntries = entries.filter(item =>
    `${item.name} ${item.aliases.join(" ")} ${item.country} ${item.type} ${item.searchText || ""}`
      .toLocaleLowerCase().includes(normalized)).slice(0, 40);

  if (!filteredEntries.length) {
    panel.classList.add("hidden");
    return;
  }

  for (const item of filteredEntries) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "flex w-full items-start justify-between gap-3 rounded-xl px-3 py-2 text-left hover:bg-white/10";
    const label = document.createElement("span");
    label.className = "text-sm font-semibold text-white";
    label.textContent = `${item.name}${item.country !== item.name ? `, ${item.country}` : ""}`;
    const status = document.createElement("span");
    status.className = "shrink-0 text-right text-[10px] text-slate-400";
    status.textContent = item.guideId && destinations[item.guideId]
      ? item.type === "Country"
        ? `Offline city guide: ${destinations[item.guideId].destination}`
        : item.type === "Indian state" || item.type === "Indian union territory"
          ? `Offline regional guide: ${destinations[item.guideId].destination}`
          : ["Place", "Food", "Phrase", "Quiz", "Fact", "Stay", "Airport"].includes(item.type)
            ? `${item.type} · ${destinations[item.guideId].destination} guide`
            : `Offline city guide: ${destinations[item.guideId].destination}`
      : `${item.type} · guide not included`;
    button.append(label, status);
    button.addEventListener("click", () => {
      if (item.guideId && destinations[item.guideId]) {
        changeActiveDestination(item.guideId);
        document.getElementById("quickSearchInput").value = "";
        handleQuickFilter("");
        if (item.viewTab) switchTab(item.viewTab);
        if (item.contentSection === "landmarks" || item.contentSection === "foods") {
          window.setTimeout(() => {
            const container = document.getElementById(item.contentSection === "landmarks" ? "landmarksCardsGrid" : "foodCardsGrid");
            const target = [...(container?.children || [])].find(card => card.textContent.toLocaleLowerCase().includes(String(item.name).toLocaleLowerCase()));
            target?.scrollIntoView({ behavior: "smooth", block: "center" });
          }, 80);
        } else if (item.type === "Phrase" || item.type === "Quiz" || item.type === "Fact") {
          const details = item.contentText || item.searchText || item.name;
          window.alert(details);
        }
      } else {
        window.alert(`SkyMate lists ${item.name}, but its full offline guide is not included yet.`);
      }
    });
    panel.appendChild(button);
  }
  const note = document.createElement("p");
  note.className = "px-3 py-2 text-[10px] text-slate-500";
  note.textContent = "Searches places, food, phrases, quizzes and facts in available guides. Country listings without guide labels are directory entries only.";
  panel.appendChild(note);
  panel.classList.remove("hidden");
}

// Search the visible guide cards and suggest matching country/state entries.
function handleQuickFilter(val) {
  const query = val.toLocaleLowerCase().trim();
  const selectors = ["#landmarksCardsGrid > div", "#foodCardsGrid > div"];
  selectors.forEach(selector => {
    document.querySelectorAll(selector).forEach(card => {
      const matches = !query || card.textContent.toLocaleLowerCase().includes(query);
      card.hidden = !matches;
    });
  });
  renderDestinationSearchResults(query);
}

// Queue & Sync
function queueSyncEvent(action, payload) {
  const evt = {
    event_id: "evt_" + (typeof crypto !== "undefined" && crypto.randomUUID
      ? crypto.randomUUID()
      : `${Date.now()}-${Math.random().toString(36).slice(2)}`),
    device_id: "web_pwa_client",
    timestamp: Date.now(),
    action,
    payload
  };
  syncQueue.push(evt);
  writeStoredJSON("skymate_sync_queue", syncQueue);
  updateSyncBadge();
}

function updateSyncBadge() {
  const badge = document.getElementById("syncBadge");
  const text = document.getElementById("syncText");
  if (!badge || !text) return;
  if (syncQueue.length > 0) {
    badge.classList.remove("hidden");
    text.textContent = `Queue: ${syncQueue.length} pending`;
  } else {
    badge.classList.add("hidden");
    text.textContent = `All synced`;
  }
}

async function flushSyncQueue() {
  if (syncQueue.length === 0) return false;
  const batch = [...syncQueue];
  try {
    const res = await fetch("/api/sync", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ user_id: "usr_web_local", events: batch })
    });
    const result = await res.json().catch(() => ({}));
    if (!res.ok || result.offline || !Array.isArray(result.synced_event_ids) || result.failed_count > 0) return false;
    const acknowledged = new Set(result.synced_event_ids);
    if (acknowledged.size === 0) return false;
    syncQueue = syncQueue.filter((event) => !acknowledged.has(event.event_id));
    if (syncQueue.length > 0) {
      writeStoredJSON("skymate_sync_queue", syncQueue);
    } else {
      try { localStorage.removeItem("skymate_sync_queue"); } catch (error) {}
    }
    updateSyncBadge();
    return syncQueue.length === 0;
  } catch (err) {
    return false;
  }
}

// ==================== MOBILE PHONE ACCESS HELPERS ====================
function openMobileQRModal() {
  const modal = document.getElementById("mobileQRModal");
  const urlDisplay = document.getElementById("mobileUrlDisplay");
  if (urlDisplay) urlDisplay.textContent = getMobileShareUrl();
  if (modal) {
    modal.classList.remove("hidden");
    modal.classList.add("flex");
  }
}

function getMobileShareUrl() {
  return window.location.origin + window.location.pathname;
}

function closeMobileQRModal() {
  const modal = document.getElementById("mobileQRModal");
  if (modal) {
    modal.classList.add("hidden");
    modal.classList.remove("flex");
  }
}

function copyMobileUrl() {
  const url = getMobileShareUrl();
  if (["localhost", "127.0.0.1", "::1"].includes(window.location.hostname)) {
    alert("This local preview address will not open on your phone. Use a hosted link or a network-accessible address first.");
    return;
  }
  if (navigator.clipboard) {
    navigator.clipboard.writeText(url).then(() => {
      alert("Mobile Link copied to clipboard:\n" + url);
    }).catch(() => {
      prompt("Copy this URL to open on your phone:", url);
    });
  } else {
    prompt("Copy this URL to open on your phone:", url);
  }
}
