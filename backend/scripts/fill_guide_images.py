"""Download openly licensed destination photos and attach them to guide records."""
from __future__ import annotations

import html
import json
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = ROOT / "shared" / "packages"
IMAGES = ROOT / "apps" / "mobile" / "assets" / "images"
API = "https://commons.wikimedia.org/w/api.php"
HEADERS = {"User-Agent": "SkyMateOfflineGuide/1.0 (bundled image attribution)"}

# item id: search words. Search terms are chosen to describe the depicted subject,
# avoiding generic destination imagery that could mislead guide users.
IMAGE_SEARCHES = {
    "ubud_monkey_forest": "Ubud Monkey Forest Bali macaque",
    "ulun_danu_beratan": "Ulun Danu Beratan Temple Bali",
    "sate_lilit": "Balinese sate lilit",
    "babi_guling": "Bali babi guling roasted pig",
    "lawar": "Balinese lawar food",
    "dubai_museum_al_fahidi": "Al Fahidi Historical Neighbourhood Dubai",
    "dubai_fountain": "Dubai Fountain Burj Khalifa fountain",
    "jumeirah_mosque": "Jumeirah Mosque Dubai",
    "luqaimat": "luqaimat Emirati dessert",
    "karak_chai": "karak chai Dubai tea",
    "chapora_fort": "Chapora Fort Goa",
    "fontainhas": "Fontainhas Panaji Goa houses",
    "bebinca": "bebinca Goa dessert",
    "pork_vindaloo": "Goan pork vindaloo",
    "xacuti": "Goan chicken xacuti",
    "st_pauls_cathedral": "St Paul's Cathedral London",
    "sunday_roast": "British Sunday roast meal",
    "pie_mash": "London pie mash liquor",
    "afternoon_tea": "afternoon tea scones sandwiches",
    "empire_state_building": "Empire State Building New York",
    "9_11_memorial": "National September 11 Memorial reflecting pools New York",
    "ny_hot_dog": "New York street hot dog",
    "ny_cheesecake": "New York cheesecake slice",
    "roman_forum": "Roman Forum Rome",
    "suppli": "suppli Rome fried rice ball",
    "maritozzo": "maritozzo Rome cream bun",
    "pizza_tonda_roma": "Roman thin crust pizza tonda",
    "shibuya_crossing": "Shibuya Crossing Tokyo aerial",
    "meiji_shrine": "Meiji Jingu Shrine Tokyo",
}

SEARCH_ALTERNATES = {
    "machboos": ["machboos food", "kabsa rice dish"],
    "karak_chai": ["karak tea chai", "chai tea glass"],
    "luqaimat": ["luqaimat dessert", "lokma dessert"],
    "xacuti": ["chicken xacuti", "Goan curry chicken"],
    "ny_hot_dog": ["New York hot dog cart", "hot dog street food"],
    "ny_cheesecake": ["New York cheesecake", "cheesecake dessert"],
    "afternoon_tea": ["English afternoon tea", "tea scones sandwiches"],
}

DIRECT_IMAGES = {
    "suppli": {
        "title": "File:Supplì.jpg",
        "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/a/a9/Suppl%C3%AC.jpg/960px-Suppl%C3%AC.jpg",
        "source": "https://commons.wikimedia.org/wiki/File:Suppl%C3%AC.jpg",
        "license": "CC BY-SA 3.0",
        "artist": "FrederikBianko",
    },
    "maritozzo": {
        "title": "File:Maritozzo presso Caffè delle colline, Reggio Emilia.jpg",
        "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/7/79/Maritozzo_presso_Caff%C3%A8_delle_colline%2C_Reggio_Emilia.jpg/960px-Maritozzo_presso_Caff%C3%A8_delle_colline%2C_Reggio_Emilia.jpg",
        "source": "https://commons.wikimedia.org/wiki/File:Maritozzo_presso_Caff%C3%A8_delle_colline,_Reggio_Emilia.jpg",
        "license": "CC BY-SA 4.0",
        "artist": "Ensahequ",
    },
    "pizza_tonda_roma": {
        "title": "File:Thin crust Roman style pizza on table.jpg",
        "url": "https://thumb.wikimedia.org/wikipedia/commons/thumb/b/b8/Thin_crust_Roman_style_pizza_on_table.jpg/960px-Thin_crust_Roman_style_pizza_on_table.jpg",
        "source": "https://commons.wikimedia.org/wiki/File:Thin_crust_Roman_style_pizza_on_table.jpg",
        "license": "CC BY-SA 4.0",
        "artist": "Dr-john",
    },
}


def clean(value: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", value or "")).strip()


def commons_file(search: str) -> dict:
    for attempt in range(5):
        result = requests.get(
            API,
            params={
            "action": "query",
            "generator": "search",
            "gsrsearch": f"filetype:bitmap {search}",
            "gsrnamespace": 6,
            "gsrlimit": 15,
            "prop": "imageinfo",
            "iiprop": "url|extmetadata",
            "iiurlwidth": 960,
            "format": "json",
            },
            headers=HEADERS,
            timeout=30,
        )
        if result.status_code == 429 and attempt < 4:
            delay = int(result.headers.get("Retry-After", "45"))
            print(f"Wikimedia rate limit; waiting {delay}s before retry", flush=True)
            time.sleep(delay)
            continue
        result.raise_for_status()
        break
    pages = result.json().get("query", {}).get("pages", {}).values()
    words = [w.lower() for w in re.findall(r"[a-z0-9]+", search) if len(w) > 2]
    ranked = []
    for page in pages:
        info = page.get("imageinfo", [{}])[0]
        url = info.get("thumburl") or info.get("url")
        if not url or not re.search(r"\.(jpg|jpeg|png)(\?|$)", url, re.I):
            continue
        title = page.get("title", "").lower()
        score = sum(word in title for word in words)
        meta = info.get("extmetadata", {})
        license_name = clean(meta.get("LicenseShortName", {}).get("value", ""))
        if not license_name:
            continue
        ranked.append((score, page, info, license_name))
    if not ranked:
        raise RuntimeError(f"No appropriately licensed Wikimedia photo found for: {search}")
    ranked.sort(key=lambda item: item[0], reverse=True)
    score, page, info, license_name = ranked[0]
    if score < max(1, len(words) // 3):
        raise RuntimeError(f"Search result is not a close title match for: {search} ({page['title']})")
    meta = info.get("extmetadata", {})
    artist = clean(meta.get("Artist", {}).get("value", "Unknown author"))
    return {
        "title": page["title"],
        "url": info.get("thumburl") or info["url"],
        "source": info.get("descriptionurl", "https://commons.wikimedia.org/"),
        "license": license_name,
        "artist": artist,
    }


def main() -> None:
    IMAGES.mkdir(parents=True, exist_ok=True)
    added = 0
    for city_dir in sorted(PACKAGES.iterdir()):
        for path in city_dir.glob("*_v1.json"):
            data = json.loads(path.read_text(encoding="utf-8"))
            changed = False
            for section in ("landmarks", "foods"):
                for entry in data.get(section, []):
                    if entry.get("image_asset"):
                        target = ROOT / "apps" / "mobile" / entry["image_asset"]
                        if target.exists() and entry.get("image_source"):
                            continue
                    item_id = entry.get("id")
                    if item_id not in IMAGE_SEARCHES:
                        continue
                    info = DIRECT_IMAGES.get(item_id)
                    if info is None:
                        for search in [IMAGE_SEARCHES[item_id], *SEARCH_ALTERNATES.get(item_id, [])]:
                            try:
                                info = commons_file(search)
                                break
                            except RuntimeError:
                                continue
                    if info is None:
                        print(f"NO OPEN PHOTO FOUND: {path.parent.name}/{item_id}")
                        continue
                    time.sleep(2.0)
                    filename = f"guide_{item_id}.jpg"
                    out = IMAGES / filename
                    if not out.exists():
                        response = requests.get(info["url"], headers=HEADERS, timeout=45)
                        response.raise_for_status()
                        if not response.content.startswith(b"\xff\xd8"):
                            raise RuntimeError(f"Expected JPEG photo from {info['url']}")
                        out.write_bytes(response.content)
                    entry["image_asset"] = f"assets/images/{filename}"
                    entry["image_credit"] = f"{info['artist']} · {info['license']} · Wikimedia Commons"
                    entry["image_source"] = info["source"]
                    entry["image_license"] = info["license"]
                    changed = True
                    added += 1
                    print(f"{path.parent.name}: {item_id} <- {info['title']} [{info['license']}]")
            if changed:
                path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    credits = ["# Bundled guide image credits", "", "Images are bundled for offline viewing.", ""]
    for path in sorted(PACKAGES.glob("*/*_v1.json")):
        data = json.loads(path.read_text(encoding="utf-8"))
        for section in ("landmarks", "foods"):
            for entry in data.get(section, []):
                if entry.get("image_source"):
                    credits.extend([
                        f"- **{entry.get('name', entry.get('id'))}** — {entry.get('image_credit')}.",
                        f"  Source: {entry['image_source']}",
                    ])
    (IMAGES / "GUIDE_IMAGE_CREDITS.md").write_text("\n".join(credits) + "\n", encoding="utf-8")
    print(f"Added {added} offline photos.")


if __name__ == "__main__":
    main()
