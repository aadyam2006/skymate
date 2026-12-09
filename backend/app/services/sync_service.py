import logging
from typing import Dict, Any, List, Set
from backend.app.schemas.sync import SyncBatchRequest, SyncBatchResponse, SyncActionType
from datetime import datetime, timezone

logger = logging.getLogger("skymate.sync")

class SyncService:
    def __init__(self):
        # In-memory deduplication set for prototype; in production backed by PostgreSQL sync_events table
        self.processed_event_ids: Set[str] = set()

    def process_offline_batch(self, batch: SyncBatchRequest) -> SyncBatchResponse:
        synced_ids = []
        failed_count = 0

        # Sort events chronologically to guarantee correct order of execution
        sorted_events = sorted(batch.events, key=lambda e: e.timestamp)

        for event in sorted_events:
            if event.event_id in self.processed_event_ids:
                # Idempotent skip: already processed
                synced_ids.append(event.event_id)
                continue

            try:
                self._apply_event(batch.user_id, event.action, event.payload)
                self.processed_event_ids.add(event.event_id)
                synced_ids.append(event.event_id)
            except Exception as e:
                logger.error(f"Failed to process event {event.event_id}: {e}")
                failed_count += 1

        return SyncBatchResponse(
            processed_count=len(synced_ids),
            failed_count=failed_count,
            synced_event_ids=synced_ids,
            server_time=datetime.now(timezone.utc).isoformat()
        )

    def _apply_event(self, user_id: str, action: SyncActionType, payload: Dict[str, Any]):
        if action == SyncActionType.PLACE_SAVED:
            # Save landmark to user wishlist
            place_id = payload.get("place_id")
            # e.g., db.execute("INSERT INTO saved_places ... ON CONFLICT DO NOTHING")
            pass
        elif action == SyncActionType.QUIZ_COMPLETED:
            quiz_id = payload.get("quiz_id")
            score = payload.get("score")
            # e.g., db.execute("INSERT INTO user_quiz_results ...")
            pass
        elif action == SyncActionType.ITINERARY_ITEM_ADDED:
            # Add item to day itinerary
            pass
