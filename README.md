# SkyMate ✈️ — AI-Powered Offline-First Travel Companion

[![Architecture: Offline-First](https://img.shields.io/badge/Architecture-Offline--First-sky)](https://github.com)
[![Platform](https://img.shields.io/badge/Platform-Web%20PWA%20%7C%20Flutter%20source-indigo)](https://github.com)
[![AI Engine](https://img.shields.io/badge/AI-SQLite%20FTS5%20%2B%20BM25-emerald)](https://github.com)
[![Coverage](https://img.shields.io/badge/Offline%20country%20guides-195-amber)](https://github.com)

> **SkyMate** is an offline-first travel-guide project with a web PWA and Flutter mobile app. The Android app bundles 195 country guides plus 10 city and regional guides, including their SQLite search data and available photos. Search and open a destination without downloading its guide first; Copilot answers from the selected offline guide. Network access is needed only for sync or optional updates.

---

## 🎯 The Core Philosophy: "The 35,000 FT Airplane Test"
Unlike standard travel apps that freeze or display blank cached screens without connectivity:
1. **Bundled Offline Guides:** Country and city guides, SQLite search databases, and available photos ship inside the Android app so travellers can open destinations without downloading packs separately.
2. **True In-Flight Autonomy:** Sub-10ms lexical BM25 retrieval over SQLite FTS5 virtual tables delivers instant contextual Q&A, localized etiquette rules, phrase phonetics, and interactive trivia with **0 ms network latency**.
3. **Local-First Idempotency:** An append-only event queue captures user interactions (saved wishlist places, quiz streaks, itinerary changes) and reconciles them with the server upon landing with UUID deduplication.
4. **Custom Trip Drafts:** Travelers can create a personal workspace for another destination, but it does not automatically create verified local facts or a curated offline guide.

---

## 🌍 Supported Global Destinations

The Flutter app includes offline packages for **195 countries** and **10 city or regional destinations**. The eight featured city guides below remain available as quick picks; use **Search all countries and Indian states** to open any bundled country guide. The package index and mobile assets are generated from `shared/packages`.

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

The country guide catalog covers 195 destinations. Subnational regions are separate packages where content is available; state and province counts vary by country and do not have one global total.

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
 │       ├── assets/packages/guides/       # Bundled manifests, databases, and photos
 │       └── scripts/bundle-guides.js      # Rebuild mobile assets from shared packages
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
    └── packages/                         # Published destination guide packages
        ├── index.json                    # Searchable guide catalog
        └── ...                           # Country, city, and regional guides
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
- **Create a trip draft:** Use the custom destination form to save a trip workspace. Drafts are not curated offline guides and do not contain verified destination facts.
- **Airplane Mode Simulation:** Click the **"Flight Mode: ACTIVE"** pill to simulate toggling offline/online states and test sync queue reconciliation.
