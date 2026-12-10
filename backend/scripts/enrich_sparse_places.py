"""Add missing sights from each country's Wikivoyage article sections."""
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "backend" / "scripts"))
from backend.app.services.package_compiler import compile_package_to_sqlite
import generate_country_batch_38_100 as generator

SKIP = {
    "the green flash", "get married", "ministry of agriculture forestry and fisheries",
    "national parks", "rain forests", "mountain ranges", "watch cricket",
    "other water sports", "other boat activities", "football", "golf",
    "fishing", "dining", "shopping", "restaurants", "nightlife", "sleep",
}


def main():
    root = ROOT / "shared" / "packages"
    index = json.loads((root / "index.json").read_text(encoding="utf-8"))
    report = []
    for entry in index["packages"]:
        if entry.get("coverage_scope") != "country":
            continue
        source = root / entry["folder"] / entry["manifest_file"]
        package = json.loads(source.read_text(encoding="utf-8"))
        existing = package.setdefault("landmarks", [])
        if len(existing) >= 10:
            continue
        try:
            page, soup, _ = generator.parse_page(generator.ALIAS.get(entry["country"], entry["country"]))
        except Exception as exc:
            report.append((entry["country"], len(existing), f"source unavailable: {exc}"))
            continue

        candidates = []
        # Explicit destination listings first, then sourced local sightseeing and activities.
        sections = [
            ("Cities", "city"), ("Towns", "city"), ("Other destinations", "destination"),
            ("Islands", "island"), ("See", "sight"), ("Do", "experience"),
        ]
        for section_name, kind in sections:
            extraction_kind = "city" if section_name in ("Cities", "Towns", "Other destinations") else "see"
            for item in generator.list_destinations(generator.section_html(soup, section_name), extraction_kind):
                key = generator.norm(item["name"])
                if not key or key in SKIP or key == generator.norm(entry["country"]):
                    continue
                if re.fullmatch(r"[+()\d\s-]{6,}", item["name"]):
                    continue
                if len(item["name"]) > 80 or len(item["description"]) < 15:
                    continue
                candidates.append({**item, "category": kind})

        # Wikivoyage's region lists are rendered as tables, not bullet lists.
        # These named islands/atolls/areas were invisible to the earlier extractor.
        for section_name in ("Regions", "Islands", "Other destinations"):
            region_section = generator.section_html(soup, section_name)
            for row in region_section.select("table.regionlistitem-table"):
                holder = row.select_one(".regionlistitem-textholder")
                if not holder:
                    continue
                name_node = holder.find(["b", "strong"]) or holder.find("a")
                if not name_node:
                    continue
                name = generator.clean(name_node.get_text(" ", strip=True))
                description = generator.clean(holder.get_text(" ", strip=True))
                if description.lower().startswith(name.lower()):
                    description = description[len(name):].lstrip(" –—-:;,. ")
                key = generator.norm(name)
                if not key or key in SKIP or key == generator.norm(entry["country"]):
                    continue
                if len(name) > 80:
                    continue
                if len(description) < 18:
                    description = f"{name} is one of the named island or regional areas in the {entry['country']} travel guide. Check local access and transport before visiting."
                candidates.append({"name": name, "description": generator.sentence(description, 420), "category": "region"})

        # Add named places linked from region descriptions, preserving the
        # explanatory sentence so an atoll or island is not just a bare name.
        for section_name in ("Regions", "Islands"):
            region_section = generator.section_html(soup, section_name)
            for anchor in region_section.select('a[href^="/wiki/"]'):
                name = generator.clean(anchor.get_text(" ", strip=True))
                key = generator.norm(name)
                if not key or len(key) < 3 or key in SKIP or key == generator.norm(entry["country"]):
                    continue
                parent = anchor.find_parent(["td", "li", "p", "dd"]) or anchor.parent
                description = generator.clean(parent.get_text(" ", strip=True)).replace(name, "", 1).strip(" –—-:;,. ")
                if len(description) < 18:
                    description = f"{name} is identified as a regional island or area in the {entry['country']} travel guide. Check local access and transport before visiting."
                candidates.append({"name": name, "description": generator.sentence(description, 420), "category": "region"})

        # Capture short, linked entries (e.g. islands/regions) when Wikivoyage
        # has no standard listing template. Keep only place-sized link labels.
        if len(existing) + len(candidates) < 10:
            for item in generator.supplemental_destinations(soup, existing + candidates):
                key = generator.norm(item["name"])
                if key and key not in SKIP and key != generator.norm(entry["country"]):
                    candidates.append({**item, "category": item.get("category", "destination")})

        seen = {generator.norm(item.get("name")) for item in existing}
        added = 0
        for item in candidates:
            key = generator.norm(item["name"])
            if key in seen:
                continue
            seen.add(key)
            desc = generator.sentence(item["description"], 420)
            package["landmarks"].append({
                "id": generator.slug(item["name"]),
                "name": item["name"],
                "category": item["category"].replace("_", " ").title() + " in the country guide",
                "neighborhood": entry["country"],
                "description": desc,
                "tips": ["Check current local access, transport and opening details before setting out."],
                "tags": [entry["country"], item["category"], "travel"],
                "source_id": "wikivoyage_country",
            })
            added += 1
            if len(package["landmarks"]) >= 10:
                break

        if added:
            source.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            database = source.with_name(package["manifest"]["checksum_file"])
            compile_package_to_sqlite(source, database)
            package["manifest"]["size_bytes"] = database.stat().st_size
            package["manifest"]["checksum_sha256"] = hashlib.sha256(database.read_bytes()).hexdigest()
            source.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        report.append((entry["country"], len(package["landmarks"]), f"added {added}"))

    for country, count, status in report:
        if count < 10 or status != "added 0":
            print(f"{country}: {count} places ({status})")


if __name__ == "__main__":
    main()
