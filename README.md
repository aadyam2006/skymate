# SkyMate ✈️ — AI-Powered Offline-First Travel Companion

[![Architecture: Offline-First](https://img.shields.io/badge/Architecture-Offline--First-sky)](https://github.com)
[![Platform](https://img.shields.io/badge/Platform-Web%20PWA%20%7C%20Flutter%20source-indigo)](https://github.com)
[![AI Engine](https://img.shields.io/badge/AI-SQLite%20FTS5%20%2B%20BM25-emerald)](https://github.com)
[![Coverage](https://img.shields.io/badge/Destinations-Global%20%2B%20Custom%20Generator-amber)](https://github.com)

> **SkyMate** is an offline-first travel-guide project with a web PWA and Flutter mobile source. Eight curated destination guides, planning tools, phrases, and quizzes are bundled for offline use. Photos and server sync may require a connection. Android and iOS release builds still need platform setup and device testing.

---

## 🎯 The Core Philosophy: "The 35,000 FT Airplane Test"
Unlike standard travel apps that freeze or display blank cached screens without connectivity:
1. **Modular On-Demand Packages (`.skypack`):** Travelers pre-cache lightweight (~150 KB) SQLite bundles before departure rather than burdening device storage with 50+ GB of worldwide data.
2. **True In-Flight Autonomy:** Sub-10ms lexical BM25 retrieval over SQLite FTS5 virtual tables delivers instant contextual Q&A, localized etiquette rules, phrase phonetics, and interactive trivia with **0 ms network latency**.
3. **Local-First Idempotency:** An append-only event queue captures user interactions (saved wishlist places, quiz streaks, itinerary changes) and reconciles them with the server upon landing with UUID deduplication.
4. **Fly Anywhere Generator:** Travelers heading to *any* country, state, or province (e.g. *Switzerland*, *California*, *Hawaii*, *Sydney*, *Iceland*) can generate and activate an offline pack in seconds.

---

## 🌍 Supported Global Destinations

SkyMate comes pre-compiled with 8 major worldwide destination packages, plus an on-demand generator for any city, state, or country on Earth:

| Flag & Destination | Country / State | Pre-Compiled Package ID | Flight Route | Offline Features Included |
| :--- | :--- | :--- | :--- | :--- |
| 🇯🇵 **Tokyo** | Japan | `tokyo_jp_v1.sqlite` | `JL-408 (DEL → NRT)` | Sensō-ji, Shibuya, Ramen guide, Chopsticks taboo, JST time |
| 🇫🇷 **Paris** | France | `paris_fr_v1.sqlite` | `AF-225 (DEL → CDG)` | Eiffel Tower, Louvre, Croissants, Service Compris etiquette |
| 🇺🇸 **New York City** | New York, USA | `nyc_us_v1.sqlite` | `UA-83 (LHR → JFK)` | Lady Liberty, Central Park, NY Pizza, 18-22% Tipping, Subway |
| 🇮🇩 **Bali** | Indonesia | `bali_id_v1.sqlite` | `GA-882 (SIN → DPS)` | Uluwatu Temple, Rice Terraces, Nasi Goreng, Sarong dress codes |
| 🇮🇹 **Rome** | Italy | `rome_it_v1.sqlite` | `AZ-608 (LHR → FCO)` | Colosseum, Trevi Fountain, Carbonara (No cream!), Morning coffee rules |
| 🇦🇪 **Dubai** | UAE | `dubai_ae_v1.sqlite` | `EK-512 (BOM → DXB)` | Burj Khalifa, Old Creek, Shawarma, Modest attire customs |
| 🇮🇳 **Goa** | Goa State, India | `goa_in_v1.sqlite` | `6E-621 (DEL → GOI)` | Basilica Bom Jesus, Beach Shacks, Goan Fish Curry, Susegad lifestyle |
| 🇬🇧 **London** | United Kingdom | `london_uk_v1.sqlite` | `BA-178 (JFK → LHR)` | Big Ben, Tower of London, Fish & Chips, Tube escalator etiquette |
| 🌐 **Any Destination** | Any Country / State | `*_custom_v1` (Dynamic) | `SKY-700 (Transit)` | On-the-fly offline compilation with sights, safety, and food |

---

## 🏗️ System Architecture

```
                                  [ SkyMate Architecture ]

       USER CLIENTS                             BACKEND (FLASK / FASTAPI)
 ┌──────────────────────┐                    ┌───────────────────────────────┐
 │   Flutter Mobile     │                    │  • Destination Package CDN    │
 │ (iOS / Android Native)│ ◄── REST / Sync ──►│  • Cloud LLM Orchestration    │
 ├──────────────────────┤                    │  • Idempotent Sync Ingestion  │
 │   Web PWA Cockpit    │                    │  • Manifest Versioning        │
 └──────────┬───────────┘                    └───────────────┬───────────────┘
            │                                                │
   [ OFFLINE LAYER ]                                [ PERSISTENCE ]
 ┌──────────────────────┐                    ┌───────────────────────────────┐
 │ • SQLite FTS5 BM25   │                    │  SQLite / PostgreSQL          │
 │ • Vector Radar Map   │                    │  FTS5 Full-Text Virtual Tables│
 │ • Append-Only Queue  │                    │  Pre-Compiled .skypack Store  │
 └──────────────────────┘                    └───────────────────────────────┘
```

---

## 🎨 Design System: Modern Travely Dark Glassmorphism

Built adhering to the user-supplied high-fidelity mobile and web design references:
- **Color Palette:** Midnight Obsidian (`#060911`), Deep Slate (`#0B1120`), Neon Sky Blue (`#38BDF8`), Royal Indigo (`#6366F1`), Amber Glow (`#F59E0B`).
- **Tactile Elements:** Frosted glass pill navigation, rounded-3xl cards with backdrop-blur, interactive question radio options with instant color feedback.
- **Vector In-Flight Radar Map:** Pure SVG map with interactive landmark pins and no external map-tile dependency.
- **Module 5 Trip Planner:** Day 1-3 interactive timeline, custom checklist progress bar, and auto-saving flight notes scratchpad.

---

## 📂 Repository Structure

```
skymate/
├── apps/
│   ├── web/                              # In-flight Web Cockpit (Tailwind + JS)
│   │   ├── index.html                    # Dark glassmorphic cockpit UI
│   │   └── app.js                        # Multi-destination engine & offline cache
│   └── mobile/                           # Native Flutter Mobile Application
│       ├── lib/main.dart                 # Cross-platform mobile shell
│       └── lib/core/database/            # Drift / sqflite offline storage
├── backend/
│   ├── app/
│   │   ├── schemas/sync.py               # Pydantic models for sync events
│   │   ├── services/
│   │   │   ├── offline_ai_engine.py      # BM25 lexical SQLite FTS5 Q&A engine
│   │   │   ├── package_compiler.py       # JSON to SQLite FTS5 compiler
│   │   │   └── sync_service.py           # Deduplication & idempotent replay
│   │   └── server_flask.py               # Zero-dependency local server engine
│   ├── scripts/
│   │   └── generate_and_compile_packages.py # Multi-destination package compiler
│   └── test_api.py                       # Backend API test suite
└── shared/
    ├── content-schemas/                  # JSON Schema draft-07 contract
    └── packages/                         # Pre-compiled .skypack SQLite bundles
        ├── tokyo/                        # tokyo_jp_v1.sqlite
        ├── paris/                        # paris_fr_v1.sqlite
        ├── nyc/                          # nyc_us_v1.sqlite
        ├── bali/                         # bali_id_v1.sqlite
        ├── rome/                         # rome_it_v1.sqlite
        ├── dubai/                        # dubai_ae_v1.sqlite
        ├── goa/                          # goa_in_v1.sqlite
        └── london/                       # london_uk_v1.sqlite
```

---

## 🚀 Quickstart & Verification

### 1. Run the End-to-End Test Suite:
```bash
python backend/test_api.py
```
*Validates API health, package counts, multi-destination AI Q&A across Tokyo, Paris, NYC, London, Bali, and custom fallback, plus idempotent event deduplication.*

### 2. Launch the SkyMate Server:
```bash
python backend/app/server_flask.py
```

### 3. Open the In-Flight Web App:
Navigate to `http://127.0.0.1:8000` in your browser:
- **Switch Destinations:** Use the top header dropdown or click **"Offline Packs"** to activate Tokyo, Paris, New York, Bali, Rome, Dubai, Goa, or London.
- **Add Any Country / State:** Go to **"Offline Packs"**, click one of the quick chips (`🇨🇭 Switzerland`, `🇺🇸 California`, `🇦🇺 Sydney`, etc.) or type any custom destination to instantly compile and activate.
- **Airplane Mode Simulation:** Click the **"Flight Mode: ACTIVE"** pill to simulate toggling offline/online states and test sync queue reconciliation.
