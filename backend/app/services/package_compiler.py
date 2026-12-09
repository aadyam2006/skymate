"""
SkyMate Package Compiler
Compiles a destination package JSON (e.g. tokyo_jp_v1.json) into a high-speed SQLite database with FTS5 search.
This SQLite database can be directly copied or downloaded into the Flutter mobile app (Drift/sqflite)
or queried by the Python backend.
"""

import json
import sqlite3
import hashlib
from pathlib import Path

def calculate_sha256(filepath: Path) -> str:
    hasher = hashlib.sha256()
    with open(filepath, 'rb') as f:
        while chunk := f.read(65536):
            hasher.update(chunk)
    return hasher.hexdigest()

def compile_package_to_sqlite(json_path: Path, output_sqlite_path: Path):
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    if output_sqlite_path.exists():
        output_sqlite_path.unlink()

    conn = sqlite3.connect(output_sqlite_path)
    cur = conn.cursor()

    # 1. Meta / Manifest table
    cur.execute("""
        CREATE TABLE package_metadata (
            key TEXT PRIMARY KEY,
            value TEXT
        );
    """)
    manifest = data.get("manifest", {})
    # These describe the compiled SQLite artifact itself. Omitting them from
    # the database metadata keeps its bytes stable so the SHA-256 can be
    # embedded in the source JSON manifest without a circular hash.
    for k, v in manifest.items():
        if k in {"checksum_sha256", "checksum_file", "size_bytes"}:
            continue
        cur.execute("INSERT INTO package_metadata VALUES (?, ?)", (k, json.dumps(v) if isinstance(v, (dict, list)) else str(v)))

    # 2. Overview table
    cur.execute("""
        CREATE TABLE overview (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            tagline TEXT,
            summary TEXT,
            currency_json TEXT,
            language TEXT,
            timezone TEXT,
            emergency_json TEXT,
            cultural_rules_json TEXT
        );
    """)
    overview = data.get("overview", {})
    cur.execute("""
        INSERT INTO overview VALUES (1, ?, ?, ?, ?, ?, ?, ?);
    """, (
        overview.get("tagline", ""),
        overview.get("summary", ""),
        json.dumps(overview.get("currency", {})),
        overview.get("language", ""),
        overview.get("timezone", ""),
        json.dumps(overview.get("emergency_numbers", {})),
        json.dumps(overview.get("cultural_dos_and_donts", {}))
    ))

    # 3. Landmarks table
    cur.execute("""
        CREATE TABLE landmarks (
            id TEXT PRIMARY KEY,
            name TEXT,
            local_name TEXT,
            category TEXT,
            neighborhood TEXT,
            description TEXT,
            lat REAL,
            lng REAL,
            tips_json TEXT,
            tags_json TEXT
        );
    """)
    for lm in data.get("landmarks", []):
        coords = lm.get("coordinates", {})
        cur.execute("""
            INSERT INTO landmarks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            lm.get("id"),
            lm.get("name"),
            lm.get("local_name"),
            lm.get("category"),
            lm.get("neighborhood"),
            lm.get("description"),
            coords.get("lat", 0.0),
            coords.get("lng", 0.0),
            json.dumps(lm.get("tips", [])),
            json.dumps(lm.get("tags", []))
        ))

    # 4. Foods table
    cur.execute("""
        CREATE TABLE foods (
            id TEXT PRIMARY KEY,
            name TEXT,
            local_name TEXT,
            category TEXT,
            description TEXT,
            where_to_try TEXT,
            dietary_notes TEXT,
            price_range TEXT
        );
    """)
    for food in data.get("foods", []):
        recommended_spots = food.get("where_to_try")
        if not recommended_spots:
            spots = food.get("recommended_spots", [])
            recommended_spots = ", ".join(spots) if isinstance(spots, list) else spots
        cur.execute("""
            INSERT INTO foods VALUES (?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            food.get("id"),
            food.get("name"),
            food.get("local_name"),
            food.get("category"),
            food.get("description"),
            recommended_spots,
            food.get("dietary_notes"),
            food.get("price_range") or food.get("price_estimate") or food.get("price")
        ))

    # 5. Phrases table
    cur.execute("""
        CREATE TABLE phrases (
            id TEXT PRIMARY KEY,
            category TEXT,
            english TEXT,
            translated TEXT,
            phonetic TEXT,
            context_tip TEXT
        );
    """)
    for phrase in data.get("phrases", []):
        translated = phrase.get("translated") or phrase.get("phrase")
        phonetic = phrase.get("phonetic") or phrase.get("pronunciation") or phrase.get("romaji")
        context_tip = phrase.get("context_tip") or phrase.get("tip") or phrase.get("usage")
        cur.execute("""
            INSERT INTO phrases VALUES (?, ?, ?, ?, ?, ?);
        """, (
            phrase.get("id"),
            phrase.get("category"),
            phrase.get("english"),
            translated,
            phonetic,
            context_tip
        ))

    # 6. Quizzes table
    cur.execute("""
        CREATE TABLE quizzes (
            id TEXT PRIMARY KEY,
            title TEXT,
            difficulty TEXT,
            questions_json TEXT
        );
    """)
    for quiz in data.get("quizzes", []):
        questions = quiz.get("questions")
        if not isinstance(questions, list) or not questions:
            questions = [quiz] if quiz.get("question") else []
        normalized_questions = []
        for question_index, question in enumerate(questions, start=1):
            normalized = dict(question)
            normalized["id"] = question.get("id") or f"{quiz.get('id', 'quiz')}_{question_index}"
            normalized["correct_index"] = question.get(
                "correct_index",
                question.get("correct_option_index", question.get("correct", 0)),
            )
            normalized["explanation"] = question.get(
                "explanation", question.get("exp", "")
            )
            normalized_questions.append(normalized)
        cur.execute("""
            INSERT INTO quizzes VALUES (?, ?, ?, ?);
        """, (
            quiz.get("id"),
            quiz.get("title"),
            quiz.get("difficulty"),
            json.dumps(normalized_questions)
        ))

    # 7. Facts table
    cur.execute("""
        CREATE TABLE facts (
            id TEXT PRIMARY KEY,
            topic TEXT,
            fact TEXT
        );
    """)
    for fact in data.get("facts", []):
        cur.execute("INSERT INTO facts VALUES (?, ?, ?);", (fact.get("id"), fact.get("topic"), fact.get("fact")))

    # 8. Hotels table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS hotels (
            id TEXT PRIMARY KEY,
            name TEXT,
            neighborhood TEXT,
            tier TEXT,
            price_night TEXT,
            rating REAL,
            airport_distance TEXT,
            nearest_transit TEXT,
            description TEXT,
            tips TEXT
        );
    """)
    for h in data.get("hotels", []):
        cur.execute("""
            INSERT INTO hotels VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
        """, (
            h.get("id"),
            h.get("name"),
            h.get("neighborhood"),
            h.get("tier"),
            h.get("price_night"),
            h.get("rating"),
            h.get("airport_distance"),
            h.get("nearest_transit"),
            h.get("description"),
            h.get("tips")
        ))

    # 9. Airports table
    cur.execute("""
        CREATE TABLE IF NOT EXISTS airports (
            id TEXT PRIMARY KEY,
            name TEXT,
            code TEXT,
            distance_to_center TEXT,
            express_train TEXT,
            taxi_estimate TEXT,
            arrival_tips TEXT
        );
    """)
    for ap in data.get("airports", []):
        cur.execute("""
            INSERT INTO airports VALUES (?, ?, ?, ?, ?, ?, ?);
        """, (
            ap.get("id"),
            ap.get("name"),
            ap.get("code"),
            ap.get("distance_to_center"),
            ap.get("express_train"),
            ap.get("taxi_estimate"),
            ap.get("arrival_tips")
        ))

    # 10. FTS5 Unified Search Index for sub-millisecond offline lookup!
    cur.execute("""
        CREATE VIRTUAL TABLE fts_knowledge USING fts5(
            entity_type,
            entity_id UNINDEXED,
            title,
            body,
            tags
        );
    """)

    # Index Landmarks
    for lm in data.get("landmarks", []):
        tips_text = " ".join(lm.get("tips", []))
        tags_text = " ".join(lm.get("tags", []))
        body = f"{lm.get('neighborhood', '')} - {lm.get('description', '')} Tips: {tips_text}"
        cur.execute("""
            INSERT INTO fts_knowledge (entity_type, entity_id, title, body, tags)
            VALUES ('landmark', ?, ?, ?, ?);
        """, (lm.get("id"), lm.get("name"), body, tags_text))

    # Index Foods
    for food in data.get("foods", []):
        body = f"{food.get('category', '')} - {food.get('description', '')} Where: {food.get('where_to_try', '')} Notes: {food.get('dietary_notes', '')}"
        cur.execute("""
            INSERT INTO fts_knowledge (entity_type, entity_id, title, body, tags)
            VALUES ('food', ?, ?, ?, ?);
        """, (food.get("id"), food.get("name"), body, food.get("category", "")))

    # Index Cultural Rules & Customs
    for do in overview.get("cultural_dos_and_donts", {}).get("dos", []):
        cur.execute("""
            INSERT INTO fts_knowledge (entity_type, entity_id, title, body, tags)
            VALUES ('etiquette', 'do', 'Cultural Etiquette (Do)', ?, 'customs etiquette rules');
        """, (do,))

    for dont in overview.get("cultural_dos_and_donts", {}).get("donts", []):
        cur.execute("""
            INSERT INTO fts_knowledge (entity_type, entity_id, title, body, tags)
            VALUES ('etiquette', 'dont', ?, ?, 'customs etiquette rules taboo');
        """, ("Cultural Etiquette (Don't)", dont))

    # Index Phrases
    for phrase in data.get("phrases", []):
        translated = phrase.get("translated") or phrase.get("phrase") or ""
        phonetic = phrase.get("phonetic") or phrase.get("pronunciation") or phrase.get("romaji") or ""
        context_tip = phrase.get("context_tip") or phrase.get("tip") or phrase.get("usage") or ""
        body = f"{translated} ({phonetic}) - {context_tip}"
        cur.execute("""
            INSERT INTO fts_knowledge (entity_type, entity_id, title, body, tags)
            VALUES ('phrase', ?, ?, ?, ?);
        """, (phrase.get("id"), phrase.get("english"), body, phrase.get("category", "")))

    # Index Facts
    for fact in data.get("facts", []):
        cur.execute("""
            INSERT INTO fts_knowledge (entity_type, entity_id, title, body, tags)
            VALUES ('fact', ?, ?, ?, 'trivia fact in-flight');
        """, (fact.get("id"), fact.get("topic"), fact.get("fact")))

    # Index Hotels & Stays
    for h in data.get("hotels", []):
        body = f"{h.get('neighborhood', '')} ({h.get('tier', '')}) - Price: {h.get('price_night', '')}. Distance from airport: {h.get('airport_distance', '')}. Nearest transit: {h.get('nearest_transit', '')}. {h.get('description', '')} Tips: {h.get('tips', '')}"
        cur.execute("""
            INSERT INTO fts_knowledge (entity_type, entity_id, title, body, tags)
            VALUES ('hotel', ?, ?, ?, 'hotel stay accommodation lodging airport distance transit');
        """, (h.get("id"), h.get("name"), body))

    # Index Airports & Arrivals
    for ap in data.get("airports", []):
        body = f"{ap.get('name')} ({ap.get('code')}) - Distance to center: {ap.get('distance_to_center', '')}. Express Train: {ap.get('express_train', '')}. Taxi: {ap.get('taxi_estimate', '')}. Arrival Advice: {ap.get('arrival_tips', '')}"
        cur.execute("""
            INSERT INTO fts_knowledge (entity_type, entity_id, title, body, tags)
            VALUES ('airport', ?, ?, ?, 'airport arrival transit train taxi transfer flight terminal');
        """, (ap.get("id"), f"{ap.get('name')} ({ap.get('code')})", body))

    conn.commit()
    conn.close()
    print(f"Package successfully compiled into SQLite database at: {output_sqlite_path}")

if __name__ == "__main__":
    base_dir = Path(r"C:\Users\Admin\.gemini\antigravity\scratch\skymate")
    packages_dir = base_dir / "shared" / "packages"
    
    for dest_dir in packages_dir.iterdir():
        if dest_dir.is_dir():
            for json_file in dest_dir.glob("*_v*.json"):
                sqlite_file = dest_dir / f"{json_file.stem}.sqlite"
                compile_package_to_sqlite(json_file, sqlite_file)
