import json
from pathlib import Path
from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel
from typing import List, Optional

from backend.app.schemas.sync import SyncBatchRequest, SyncBatchResponse
from backend.app.services.sync_service import SyncService
from backend.app.services.offline_ai_engine import OfflineAIEngine

app = FastAPI(
    title="SkyMate API",
    description="Backend services for SkyMate - Offline-First AI Travel Companion",
    version="1.0.0"
)

# CORS configuration for web and mobile dev
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

BASE_DIR = Path(__file__).resolve().parent.parent.parent
PACKAGES_DIR = BASE_DIR / "shared" / "packages"

sync_service = SyncService()

class ChatRequest(BaseModel):
    destination_id: str
    message: str
    is_offline: Optional[bool] = False

@app.get("/")
def root():
    return {
        "app": "SkyMate",
        "status": "online",
        "version": "1.0.0",
        "docs_url": "/docs"
    }

@app.get("/api/packages")
def list_available_packages():
    """
    Returns list of downloadable destination packages.
    """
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
    return {"packages": packages}

@app.get("/api/packages/{destination_id}/manifest")
def get_package_manifest(destination_id: str):
    dest_dir = PACKAGES_DIR / destination_id
    if not dest_dir.exists():
        raise HTTPException(status_code=404, detail="Destination not found")
    
    manifest_files = list(dest_dir.glob("*_v*.json"))
    if not manifest_files:
        raise HTTPException(status_code=404, detail="No package versions available")
    
    with open(manifest_files[0], "r", encoding="utf-8") as f:
        data = json.load(f)
    return data.get("manifest", {})

@app.get("/api/packages/{destination_id}/download")
def download_sqlite_package(destination_id: str):
    """
    Serves the precompiled, offline-ready SQLite database for the destination.
    The Flutter mobile app or web client downloads and stores this locally.
    """
    sqlite_file = PACKAGES_DIR / destination_id / f"{destination_id}_jp_v1.sqlite"
    if not sqlite_file.exists():
        raise HTTPException(status_code=404, detail="Precompiled SQLite package not found")
    
    return FileResponse(
        path=sqlite_file,
        filename=f"{destination_id}_v1.skypack",
        media_type="application/x-sqlite3"
    )

@app.post("/api/ai/chat")
def ai_chat(req: ChatRequest):
    """
    Orchestration endpoint for AI chat.
    If online, queries cloud LLM.
    If requested offline or simulating offline, uses local SQLite FTS5 engine.
    """
    sqlite_file = PACKAGES_DIR / req.destination_id / f"{req.destination_id}_jp_v1.sqlite"
    if not sqlite_file.exists():
        raise HTTPException(status_code=404, detail=f"Knowledge package for '{req.destination_id}' not found")

    engine = OfflineAIEngine(sqlite_file)
    destination_names = {"nyc": "New York City", "goa": "Goa", "bali": "Bali"}
    result = engine.answer_question(req.message, destination_name=destination_names.get(req.destination_id, req.destination_id.replace("_", " ").title()))
    return result

@app.post("/api/sync", response_model=SyncBatchResponse)
def sync_events(batch: SyncBatchRequest):
    """
    Receives batched offline events and processes them idempotently.
    """
    return sync_service.process_offline_batch(batch)
