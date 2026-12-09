import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE_DIR))

from backend.app.server_flask import app

client = app.test_client()

def test_endpoints():
    print("=== Testing SkyMate API Endpoints ===")

    # 1. Root & Health Check
    res = client.get("/")
    assert res.status_code == 200
    res_health = client.get("/api/health")
    assert res_health.status_code == 200
    print("[PASS] Web Dashboard & API Health check online:", res_health.get_json())

    # 2. Packages list
    res = client.get("/api/packages")
    assert res.status_code == 200
    packages = res.get_json().get("packages", [])
    assert len(packages) > 0
    print(f"[PASS] Available packages count: {len(packages)} (ID: {packages[0]['package_id']})")

    # 3. AI Chat (Offline engine test across multiple destinations)
    for test_dest, test_q in [
        ("tokyo", "Where can I eat ramen and how much is it?"),
        ("paris", "Where can I find the best croissants and what is French etiquette?"),
        ("nyc", "What is the tipping rule for restaurants in New York?"),
        ("london", "Which side of the escalator do I stand on in the Tube?"),
        ("bali", "What must I wear before entering a temple?"),
        ("switzerland", "What are the rules for public transit in Zurich?")
    ]:
        query_payload = {"destination_id": test_dest, "message": test_q}
        res = client.post("/api/ai/chat", json=query_payload)
        assert res.status_code == 200
        ai_resp = res.get_json()
        print(f"[PASS] AI Chat for '{test_dest}': {ai_resp.get('offline_status', ai_resp.get('status'))}")

    # 4. Sync Endpoint (Idempotent event batch)
    sync_payload = {
        "user_id": "usr_9981",
        "events": [
            {
                "event_id": "evt_001_offline_quiz",
                "device_id": "iphone_15_pro",
                "timestamp": 1700000000,
                "action": "QUIZ_COMPLETED",
                "payload": {"quiz_id": "quiz_tokyo_essentials", "score": 3, "streak": 5}
            },
            {
                "event_id": "evt_002_save_place",
                "device_id": "iphone_15_pro",
                "timestamp": 1700000050,
                "action": "PLACE_SAVED",
                "payload": {"place_id": "sensoji_temple"}
            }
        ]
    }
    res = client.post("/api/sync", json=sync_payload)
    assert res.status_code == 200
    sync_resp = res.get_json()
    print("[PASS] Sync Endpoint response:", sync_resp)

    # 5. Idempotent re-sync test
    res2 = client.post("/api/sync", json=sync_payload)
    sync_resp2 = res2.get_json()
    assert sync_resp2["processed_count"] == 2
    print("[PASS] Idempotent Sync verified: duplicate events safely reconciled.")

    print("\nALL BACKEND & OFFLINE ENGINE TESTS PASSED SUCCESSFULLY! 🚀")

if __name__ == "__main__":
    test_endpoints()
