"""Fill missing country currency, language and timezone fields from offline data."""
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACKAGES = ROOT / "shared" / "packages"
sys.path.insert(0, str(ROOT))
from backend.app.services.package_compiler import compile_package_to_sqlite
from countryinfo import all_countries
import pycountry


def norm(value):
    value = unicodedata.normalize("NFKD", str(value or "")).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", " ", value.lower()).strip()


ALIASES = {
    "cote d ivoire": ["cote d ivoire", "ivory coast"],
    "congo": ["republic of the congo", "congo"],
    "democratic republic of the congo": ["democratic republic of the congo", "dr congo"],
    "micronesia": ["federated states of micronesia", "micronesia"],
    "turkiye": ["turkey", "turkiye"],
    "vatican city holy see": ["vatican city", "holy see"],
    "gambia": ["the gambia", "gambia"],
    "eswatini": ["swaziland", "eswatini"],
    "cabo verde": ["cape verde", "cabo verde"],
    "bahamas": ["bahamas", "the bahamas"],
}

SYMBOLS = {
    "USD": "$", "CAD": "CA$", "AUD": "A$", "NZD": "NZ$", "EUR": "€",
    "GBP": "£", "JPY": "¥", "CNY": "¥", "INR": "₹", "KRW": "₩",
    "RUB": "₽", "TRY": "₺", "THB": "฿", "VND": "₫", "IDR": "Rp",
    "PHP": "₱", "ILS": "₪", "AED": "د.إ", "SAR": "﷼", "BRL": "R$",
    "MXN": "MX$", "ZAR": "R", "SGD": "S$", "HKD": "HK$", "TWD": "NT$",
}


def language_name(code):
    record = pycountry.languages.get(alpha_2=code) or pycountry.languages.get(alpha_3=code)
    return (getattr(record, "name", None) or getattr(record, "common_name", None) or code)


def main():
    country_rows = [obj.info() for obj in all_countries()]
    by_alias = {}
    for row in country_rows:
        for value in [row.get("name"), *row.get("altSpellings", [])]:
            if value:
                by_alias.setdefault(norm(value), row)

    index = json.loads((PACKAGES / "index.json").read_text(encoding="utf-8"))
    changed = []
    misses = []
    for entry in index["packages"]:
        if entry.get("coverage_scope") != "country":
            continue
        source = PACKAGES / entry["folder"] / entry["manifest_file"]
        package = json.loads(source.read_text(encoding="utf-8"))
        key = norm(entry["country"])
        record = next((by_alias.get(norm(alias)) for alias in ALIASES.get(key, [entry["country"]]) if by_alias.get(norm(alias))), None)
        if not record:
            misses.append(entry["country"])
            continue

        overview = package.setdefault("overview", {})
        before = json.dumps({k: overview.get(k) for k in ("currency", "language", "timezone")}, ensure_ascii=False, sort_keys=True)
        codes = record.get("currencies") or []
        if codes:
            code = codes[0]
            currency = pycountry.currencies.get(alpha_3=code)
            name = getattr(currency, "name", None) or code
            current = overview.get("currency") if isinstance(overview.get("currency"), dict) else {}
            if not current.get("code") or "check local" in str(current.get("name", "")).lower():
                overview["currency"] = {
                    **current,
                    "name": name,
                    "code": code,
                    "symbol": SYMBOLS.get(code, current.get("symbol") or code),
                    "tipping_culture": current.get("tipping_culture") or "Tipping customs vary by service and region; ask locally and check the bill.",
                }
        languages = record.get("languages") or []
        language = ", ".join(dict.fromkeys(language_name(code) for code in languages))
        if language and (not overview.get("language") or "see linked" in str(overview["language"]).lower()):
            overview["language"] = language
        zones = record.get("timezones") or []
        timezone = ", ".join(zones)
        if timezone and (not overview.get("timezone") or "check local" in str(overview["timezone"]).lower()):
            overview["timezone"] = timezone

        after = json.dumps({k: overview.get(k) for k in ("currency", "language", "timezone")}, ensure_ascii=False, sort_keys=True)
        if before == after:
            continue
        package.setdefault("content_sources", [])
        package["content_sources"] = [s for s in package["content_sources"] if s.get("id") != "country_metadata_reference"]
        package["content_sources"].append({
            "id": "country_metadata_reference",
            "title": "CountryInfo and pycountry reference data",
            "publisher": "CountryInfo contributors; pycountry contributors",
            "url": "https://github.com/porimol/countryinfo",
            "history_url": "https://github.com/porimol/countryinfo/commits/main",
            "license": "CountryInfo MIT; ISO reference values from pycountry",
            "changes_made": "Country currency code, language code and timezone fields copied from packaged reference data; confirm before travel.",
        })
        source.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        database = source.with_name(package["manifest"]["checksum_file"])
        compile_package_to_sqlite(source, database)
        package["manifest"]["size_bytes"] = database.stat().st_size
        package["manifest"]["checksum_sha256"] = hashlib.sha256(database.read_bytes()).hexdigest()
        source.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
        changed.append(entry["country"])

    print(f"Updated country metadata for {len(changed)} packages.")
    print("Not matched:", ", ".join(misses) or "none")


if __name__ == "__main__":
    main()
