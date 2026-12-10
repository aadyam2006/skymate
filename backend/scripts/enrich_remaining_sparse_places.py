"""Add explicitly sourced named places to the remaining short country guides."""
import hashlib
import json
import sys
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from backend.app.services.package_compiler import compile_package_to_sqlite

SIGHTS = {
    "Kiribati": [
        ("Kiritimati Island", "Line Islands", "Kiribati’s largest coral atoll, noted in the guide for its lagoons, wildlife and bone-fishing area.", "Check sanctuary access permissions and infrequent flights before planning a visit.", "Kiritimati"),
        ("Abaiang Atoll", "Gilbert Islands", "An outer island with lagoon scenery, beaches and historic church sites described in the island guide.", "Arrange local transport and confirm boat or flight schedules before travel.", "Abaiang"),
        ("Marakei Atoll", "Gilbert Islands", "An outer atoll known for its traditional welcome for first-time visitors and village life.", "Ask local hosts about access, customs and transport before visiting.", "Marakei"),
        ("Phoenix Islands Protected Area", "Phoenix Islands", "A remote protected marine area with coral atolls and ocean habitats; visits require careful planning.", "Do not travel without confirmed local authorization, transport and support.", "Phoenix Islands"),
    ],
    "Marshall Islands": [
        ("Jaluit Atoll", "Ralik Chain", "A remote inhabited atoll in the western island chain, with lagoon and community sites.", "Confirm local permission, transport and accommodation; schedules can be infrequent.", "Jaluit"),
        ("Ailinglaplap Atoll", "Ralik Chain", "An outer atoll named among the western chain’s island communities.", "Confirm transport and permission with local authorities or hosts before setting out.", "Ailinglaplap"),
        ("Arno Atoll", "Ratak Chain", "An inhabited atoll east of Majuro, part of the eastern island chain.", "Arrange a local boat and check weather and return transport in advance.", "Marshall Islands"),
    ],
    "Micronesia": [
        ("Lelu Ruins", "Kosrae", "Remains of a historic stone city on Lelu, connected to Kosrae by a causeway and surrounded by tropical vegetation.", "Ask locally about access and respectful conduct at the archaeological site.", "Federated States of Micronesia"),
    ],
    "Palau": [
        ("Jellyfish Lake (Ongeim’l Tketau)", "Rock Islands", "A marine lake within the Rock Islands; jellyfish numbers vary, so sightings are not guaranteed.", "Check current conservation notices, permits and tour conditions before visiting.", "Rock Islands"),
        ("German Channel", "Rock Islands", "A well-known channel and marine site among Palau’s diving and boat-tour destinations.", "Use a licensed local operator and follow current marine-protection guidance.", "Rock Islands"),
    ],
    "Saint Vincent and the Grenadines": [
        ("Fort Charlotte", "Saint Vincent", "A historic hilltop fort above Kingstown with views over the town and coast.", "Check local access and opening arrangements before visiting.", "Saint Vincent and the Grenadines"),
        ("Montreal Gardens", "Saint Vincent", "A landscaped garden attraction in the island’s interior, listed in the country travel guide.", "Confirm current access and transport locally.", "Saint Vincent and the Grenadines"),
        ("La Soufrière Volcano", "Saint Vincent", "A volcanic summit and hiking destination on northern Saint Vincent.", "Check official alerts, trail access and guide requirements before attempting the hike.", "Saint Vincent and the Grenadines"),
    ],
    "San Marino": [
        ("Guaita Tower", "Mount Titano", "The First Tower and a symbol of San Marino, standing above the historic centre on Mount Titano.", "Check current admission and opening times; the steep historic streets require comfortable footwear.", "San Marino"),
    ],
    "Sao Tome and Principe": [
        ("Pico Cão Grande", "São Tomé Island", "A distinctive volcanic plug rising above the rainforest in southern São Tomé.", "Viewpoints and trails can be remote; arrange local transport and confirm conditions before setting out.", "São Tomé and Príncipe"),
        ("Ilhéu das Rolas", "São Tomé Island", "A small island south of São Tomé, known for its equatorial marker and coastal scenery.", "Arrange boat transfers locally and confirm weather and return service.", "São Tomé and Príncipe"),
    ],
    "Tonga": [
        ("Nukuʻalofa", "Tongatapu", "Tonga’s capital, on Tongatapu’s north coast and a base for visiting nearby historic and coastal sites.", "Check Sunday opening arrangements and local transport before planning activities.", "Tonga"),
        ("Neiafu", "Vavaʻu", "The administrative centre of the Vavaʻu island group and a harbour town used by visiting yachts.", "Confirm inter-island transport and seasonal tour availability locally.", "Tonga"),
        ("Haʻamonga ʻa Maui Trilithon", "Tongatapu", "An archaeological stone trilithon near Niutōua, built from coral limestone blocks.", "Treat the site respectfully and check current access arrangements.", "Tonga"),
    ],
    "Trinidad and Tobago": [
        ("Asa Wright Nature Centre", "Arima, Trinidad", "A birdwatching and nature centre in the Northern Range, known for forest wildlife and guided visits.", "Check current visiting hours, booking requirements and transport before travelling.", "Arima"),
    ],
}


def page_url(title):
    return "https://en.wikivoyage.org/wiki/" + urllib.parse.quote(title.replace(" ", "_"), safe="()_,")


def main():
    root = ROOT / "shared" / "packages"
    index = json.loads((root / "index.json").read_text(encoding="utf-8"))
    reports = []
    for entry in index["packages"]:
        country = entry.get("country")
        if country not in SIGHTS:
            continue
        source = root / entry["folder"] / entry["manifest_file"]
        package = json.loads(source.read_text(encoding="utf-8"))
        existing = package.setdefault("landmarks", [])
        seen = {str(item.get("name", "")).casefold() for item in existing}
        added = 0
        for name, area, description, tip, source_page in SIGHTS[country]:
            if name.casefold() in seen or len(existing) >= 10:
                continue
            item_id = "sight_" + "_".join(name.casefold().replace("’", "").replace("ʻ", "").replace("'", "").split())
            existing.append({
                "id": item_id,
                "name": name,
                "category": "Place and local sightseeing",
                "neighborhood": area,
                "description": description,
                "tips": [tip],
                "tags": [country, area, "travel"],
                "source_id": "wikivoyage_sight_" + country.casefold().replace(" ", "_"),
            })
            seen.add(name.casefold())
            added += 1
            source_url = page_url(source_page)
            source_id = "wikivoyage_sight_" + country.casefold().replace(" ", "_")
            if not any(item.get("id") == source_id for item in package.setdefault("content_sources", [])):
                package["content_sources"].append({
                    "id": source_id,
                    "title": f"Wikivoyage: {source_page}",
                    "publisher": "Wikivoyage contributors",
                    "url": source_url,
                    "history_url": source_url.replace("/wiki/", "/w/index.php?title=") + "&action=history",
                    "license": "CC BY-SA 4.0",
                    "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
                    "changes_made": "Selected place names and concise visitor descriptions were structured for the offline guide.",
                })
        if added:
            source.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            database = source.with_name(package["manifest"]["checksum_file"])
            compile_package_to_sqlite(source, database)
            package["manifest"]["size_bytes"] = database.stat().st_size
            package["manifest"]["checksum_sha256"] = hashlib.sha256(database.read_bytes()).hexdigest()
            source.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        reports.append((country, len(existing), added))
    for row in reports:
        print(*row)


if __name__ == "__main__":
    main()
