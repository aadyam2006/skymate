import json
from pathlib import Path
from flask import Flask, jsonify, request, send_file
from pydantic import ValidationError
import sys

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.app.schemas.sync import SyncBatchRequest
from backend.app.services.sync_service import SyncService
from backend.app.services.offline_ai_engine import OfflineAIEngine

app = Flask("SkyMateAPI")

PACKAGES_DIR = BASE_DIR / "shared" / "packages"
WEB_DIR = BASE_DIR / "apps" / "web"
sync_service = SyncService()

@app.route("/", methods=["GET"])
def root():
    # Serves the visual in-flight dashboard directly in the browser!
    index_path = WEB_DIR / "index.html"
    if index_path.exists():
        return send_file(index_path)
    return jsonify({
        "app": "SkyMate",
        "status": "online",
        "version": "1.0.0",
        "mode": "Local Offline Server Engine"
    })

@app.route("/app.js", methods=["GET"])
def serve_web_js():
    js_path = WEB_DIR / "app.js"
    if js_path.exists():
        return send_file(js_path, mimetype="application/javascript")
    return jsonify({"error": "app.js not found"}), 404

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "app": "SkyMate",
        "status": "online",
        "version": "1.0.0"
    })

@app.route("/api/packages", methods=["GET"])
def list_available_packages():
    packages = []
    if PACKAGES_DIR.exists():
        for dest_dir in PACKAGES_DIR.iterdir():
            if dest_dir.is_dir():
                for json_file in dest_dir.glob("*_v*.json"):
                    try:
                        with open(json_file, "r", encoding="utf-8") as f:
                            data = json.load(f)
                            manifest = data.get("manifest", {})
                            packages.append(manifest)
                    except Exception:
                        continue
    return jsonify({"packages": packages})

@app.route("/api/packages/<destination_id>/manifest", methods=["GET"])
def get_package_manifest(destination_id):
    dest_dir = PACKAGES_DIR / destination_id
    if not dest_dir.exists():
        return jsonify({"error": "Destination not found"}), 404
    
    manifest_files = list(dest_dir.glob("*_v*.json"))
    if not manifest_files:
        return jsonify({"error": "No package versions available"}), 404
    
    with open(manifest_files[0], "r", encoding="utf-8") as f:
        data = json.load(f)
    return jsonify(data.get("manifest", {}))

@app.route("/api/packages/<destination_id>/download", methods=["GET"])
def download_sqlite_package(destination_id):
    dest_dir = PACKAGES_DIR / destination_id
    if not dest_dir.exists():
        return jsonify({"error": "Destination not found"}), 404
    
    sqlite_files = list(dest_dir.glob("*.sqlite"))
    if not sqlite_files:
        return jsonify({"error": "Precompiled SQLite package not found"}), 404
    
    sqlite_file = sqlite_files[0]
    return send_file(
        sqlite_file,
        as_attachment=True,
        download_name=f"{sqlite_file.name}",
        mimetype="application/x-sqlite3"
    )

@app.route("/api/ai/chat", methods=["POST"])
def ai_chat():
    data = request.get_json(force=True) or {}
    dest_id = data.get("destination_id", "tokyo").lower()
    message = data.get("message", "")

    dest_dir = PACKAGES_DIR / dest_id
    if not dest_dir.exists():
        return jsonify({
            "status": "custom_fallback",
            "destination_id": dest_id,
            "query": message,
            "answer": f"Searching offline local cache for {dest_id.title()}...",
            "sources": []
        }), 200

    sqlite_files = list(dest_dir.glob("*.sqlite"))
    if not sqlite_files:
        return jsonify({
            "status": "custom_fallback",
            "destination_id": dest_id,
            "query": message,
            "answer": f"Searching offline local cache for {dest_id.title()}...",
            "sources": []
        }), 200

    sqlite_file = sqlite_files[0]
    engine = OfflineAIEngine(sqlite_file)
    destination_names = {"nyc": "New York City", "goa": "Goa", "bali": "Bali"}
    result = engine.answer_question(message, destination_name=destination_names.get(dest_id, dest_id.replace("_", " ").title()))
    return jsonify(result)

@app.route("/api/sync", methods=["POST"])
def sync_events():
    payload = request.get_json(force=True)
    try:
        batch_req = SyncBatchRequest.model_validate(payload)
        resp = sync_service.process_offline_batch(batch_req)
        return jsonify(resp.model_dump())
    except ValidationError as e:
        return jsonify({"error": "Invalid sync payload", "details": e.errors()}), 400

if __name__ == "__main__":
    print("Starting SkyMate API server on http://0.0.0.0:8000 (Local: http://127.0.0.1:8000 | Mobile LAN: http://192.168.1.218:8000)...")
    app.run(host="0.0.0.0", port=8000, debug=False)
