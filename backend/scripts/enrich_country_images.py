"""Add one attributed landmark photo and one food photo to each country pack."""
import hashlib
import html
import json
import re
import sys
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

from PIL import Image
from io import BytesIO

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from backend.app.services.package_compiler import compile_package_to_sqlite

USER_AGENT = "SkyMateTravelGuide/1.0 (offline guide images; attribution preserved)"
QUERY_ALIASES = {
    "Mount Fuji": "Mount Fuji from Lake Motosu",
    "Pyramid Fields of Giza": "Giza Pyramids",
    "Rye black bread (must leib)": "Estonian rye bread",
    "Rye bread (ruisleipä)": "Finnish rye bread",
    "Colosseum and Roman Forum": "Colosseum Rome",
    "Auckland and Tāmaki Makaurau": "Auckland New Zealand",
    "Hāngī": "hangi",
    "Swedish meatballs (köttbullar)": "Swedish meatballs",
    "Baghdad": "Baghdad Iraq",
    "Libreville": "Libreville Gabon",
    "Palikir": "Palikir Federated States of Micronesia",
    "Chișinău": "Chisinau Moldova",
    "Lake Te'Nggano": "Lake Tenggano Solomon Islands",
    "Colombo": "Colombo Sri Lanka",
    "Dushanbe": "Dushanbe Tajikistan",
    "Tongatapu": "Tongatapu Tonga",
    "Port-of-Spain": "Port of Spain Trinidad and Tobago",
    "Ajai Game Reserve": "Ajai Wildlife Reserve Uganda",
    "Monte Carlo Casino": "Monte Carlo Casino Monaco",
    "Nan Madol": "Nan Madol",
    "Honiara": "Honiara",
    "Bwindi Impenetrable National Park": "Bwindi",
    "Brik": "Tunisian brik pastry",
    "Escudella De Pages": "Andorran escudella stew",
    "foon-gee": "Antiguan fungi cornmeal",
    "Machboos": "Bahraini machboos rice dish",
    "pirazhki": "Belarusian pirozhki pies",
    "Boulettes de Poulet avec Sauce Rouge": "Benin chicken boulettes red sauce",
    "Kueh melayu": "Malay kuih cake",
    "Shkembe chorba (tripe soup)": "Bulgarian shkembe chorba tripe soup",
    "Poisson brézè": "Cameroon grilled fish",
    "beef brochettes": "Burundi beef brochettes",
    "papas saladas": "Colombian papas saladas potatoes",
    "Lagostada": "Cape Verde lobster stew",
    "mabawa": "Comorian grilled chicken wings",
    "Mabí": "Dominican mabi drink",
    "Akple": "Ghana akple maize dumpling",
    "Benachin": "Gambian benachin jollof rice",
    "megruli (მეგრული) or mingrelian": "Georgian megruli khachapuri cheese bread",
    "Kabāb bakhtiāri": "Iranian kabab bakhtiari grilled kebab",
    "tabouleh": "Lebanese tabbouleh salad",
    "Nakati": "Ugandan nakati greens dish",
    "daal-bhaat-tarkaari": "Nepali dal bhat tarkari meal",
    "dumbou": "Niger dumbou millet dish",
    "Mumu": "Papua New Guinea mumu earth oven food",
    "Batar da'an": "Timor-Leste batar daan corn mung bean stew",
    "Laghman": "Tajik laghman noodles",
    "plov": "Turkmen plov rice dish",
    "taketake": "Tuvalu taketake food",
    "jar jow": "British Chinese jar jow dish",
    "Foul": "Sudanese ful medames beans",
    "sambusas": "Somali sambusa pastry",
    "Lepinja": "Serbian lepinja flatbread",
    "fagioli con le cotiche": "San Marino beans with pork rind stew",
    "roast breadfruit and jackfish": "Saint Vincent roasted breadfruit jackfish",
    "ceebu jen": "Senegal thieboudienne ceebu jen fish rice",
    "Umu": "Samoan umu food earth oven",
    "Shuwaa": "Qatari shuwa meat dish",
    "Ikra": "Russian ikra caviar",
    "Zingalo": "Rwandan zingalo food",
    "sishwala": "Eswatini sishwala maize porridge",
    "palusami": "Fijian palusami taro coconut",
    "rooh-guy": "Mauritian rougaille curry",
    "kemem": "Marshallese bwiro breadfruit",
    "coconut fish": "Nauru coconut fish dish",
}

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_request_lock = threading.Lock()
_last_request = 0.0

def throttle():
    global _last_request
    with _request_lock:
        wait = 1.0 - (time.monotonic() - _last_request)
        if wait > 0:
            time.sleep(wait)
        _last_request = time.monotonic()

def open_retry(request, timeout):
    for attempt in range(6):
        try:
            throttle()
            return urllib.request.urlopen(request, timeout=timeout)
        except urllib.error.HTTPError as exc:
            if exc.code != 429 or attempt == 5:
                raise
            time.sleep(3 * (attempt + 1))

def clean(value):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", value or ""))).strip()

def commons_image(query, country=None):
    query = QUERY_ALIASES.get(query, query)
    params = {
        "action": "query", "generator": "search",
        "gsrsearch": f'filetype:bitmap "{query}"', "gsrnamespace": 6,
        "gsrlimit": 6, "prop": "imageinfo", "iiprop": "url|extmetadata",
        "iiurlwidth": 640, "format": "json", "formatversion": 2,
    }
    url = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(params)
    request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with open_retry(request, timeout=35) as response:
        data = json.load(response)
    pages = data.get("query", {}).get("pages", [])
    tokens = {t.lower() for t in re.findall(r"[\w]+", query) if len(t) > 2}
    candidates = []
    for page in pages:
        info = (page.get("imageinfo") or [{}])[0]
        meta = info.get("extmetadata") or {}
        license_name = clean((meta.get("LicenseShortName") or {}).get("value"))
        thumb = info.get("thumburl") or info.get("url")
        if not thumb or not license_name:
            continue
        title = page.get("title", "").removeprefix("File:")
        words = {t.lower() for t in re.findall(r"[\w]+", title)}
        score = len(tokens & words)
        # Prefer a result whose file name actually names the requested place or dish.
        if score == 0:
            continue
        candidates.append((score, title, info, meta, thumb, license_name))
    if not candidates:
        raise RuntimeError(f"No clearly matching Commons image found for {query}")
    candidates.sort(key=lambda x: (x[0], -len(x[1])), reverse=True)
    _, title, info, meta, thumb, license_name = candidates[0]
    page_url = info.get("descriptionurl") or (
        "https://commons.wikimedia.org/wiki/File:" +
        urllib.parse.quote(title.replace(" ", "_"), safe="():,_-."))
    artist = clean((meta.get("Artist") or {}).get("value")) or "Wikimedia Commons contributor"
    license_url = clean((meta.get("LicenseUrl") or {}).get("value")) or page_url
    request = urllib.request.Request(thumb, headers={"User-Agent": USER_AGENT})
    with open_retry(request, timeout=40) as response:
        raw = response.read()
    image = Image.open(BytesIO(raw)).convert("RGB")
    image.thumbnail((640, 440))
    output = BytesIO()
    image.save(output, format="WEBP", quality=78, method=5)
    return output.getvalue(), {
        "title": title, "author": artist, "license": license_name,
        "license_url": license_url, "source_url": page_url,
    }

def main():
    index = json.loads((ROOT / "shared/packages/index.json").read_text(encoding="utf-8"))
    entries = [x for x in index["packages"] if x.get("coverage_scope") == "country"]
    jobs = []
    for entry in entries:
        source = ROOT / "shared/packages" / entry["folder"] / entry["manifest_file"]
        package = json.loads(source.read_text(encoding="utf-8"))
        if not package.get("landmarks"):
            continue
        for section in ("landmarks", "foods"):
            if not package.get(section):
                continue
            item = package[section][0]
            if item.get("image_asset") and (source.parent / item["image_asset"]).is_file():
                continue
            jobs.append((entry, source, section, item))
    results = {}
    errors = []
    with ThreadPoolExecutor(max_workers=3) as pool:
        futures = {pool.submit(commons_image, item[3]["name"], item[0]["country"]): item for item in jobs}
        for done, future in enumerate(as_completed(futures), start=1):
            job = futures[future]
            try:
                results[(job[0]["package_id"], job[2])] = future.result()
            except Exception as exc:
                errors.append((job[0]["country"], job[2], job[3]["name"], str(exc)))
            print(f"Image slots fetched: {done}/{len(futures)}", flush=True)
    completed = 0
    for entry in entries:
        source = ROOT / "shared/packages" / entry["folder"] / entry["manifest_file"]
        package = json.loads(source.read_text(encoding="utf-8"))
        changed = False
        for section in ("landmarks", "foods"):
            if not package.get(section):
                continue
            item = package[section][0]
            result = results.get((entry["package_id"], section))
            if not result:
                continue
            image_bytes, attribution = result
            rel = f"images/{item['id']}.webp"
            target = source.parent / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(image_bytes)
            item["image_asset"] = rel
            item["image_author"] = attribution["author"]
            item["image_license"] = attribution["license"]
            item["image_license_url"] = attribution["license_url"]
            item["image_source_url"] = attribution["source_url"]
            item["image_credit"] = (
                f"{attribution['author']}, {attribution['license']}; "
                f'“{attribution["title"]}” — {attribution["source_url"]}; '
                f"license: {attribution['license_url']}"
            )
            source_id = f"image_{item['id']}"
            package["content_sources"] = [
                record for record in package.get("content_sources", [])
                if record.get("id") != source_id
            ]
            package.setdefault("content_sources", []).append({
                "id": source_id,
                "title": f"Wikimedia Commons image: {attribution['title']}",
                "publisher": "Wikimedia Commons",
                "url": attribution["source_url"],
                "checked_on": time.strftime("%Y-%m-%d", time.gmtime()),
            })
            changed = True
            completed += 1
        if changed:
            if package["manifest"].get("version", 1) <= 1 and entry.get("coverage_scope") == "country":
                package["manifest"]["version"] = 2
            source.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            database = source.with_name(package["manifest"]["checksum_file"])
            compile_package_to_sqlite(source, database)
            package["manifest"]["size_bytes"] = database.stat().st_size
            package["manifest"]["checksum_sha256"] = hashlib.sha256(database.read_bytes()).hexdigest()
            source.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"Added {completed} compressed, attributed offline images across {len(entries)} country guides.")
    if errors:
        print("Unfilled image slots:")
        for country, section, item, why in errors:
            print(f"- {country} / {section} / {item}: {why}")

if __name__ == "__main__":
    main()
