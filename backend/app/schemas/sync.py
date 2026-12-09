from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum

class SyncActionType(str, Enum):
    PLACE_SAVED = "PLACE_SAVED"
    PLACE_UNSAVED = "PLACE_UNSAVED"
    QUIZ_COMPLETED = "QUIZ_COMPLETED"
    ITINERARY_ITEM_ADDED = "ITINERARY_ITEM_ADDED"
    ITINERARY_ITEM_DELETED = "ITINERARY_ITEM_DELETED"
    TRAVEL_NOTE_UPDATED = "TRAVEL_NOTE_UPDATED"

class SyncEventItem(BaseModel):
    event_id: str = Field(..., description="Unique client-generated UUID for idempotency")
    device_id: str = Field(..., description="Client device identifier")
    timestamp: int = Field(..., description="Epoch milliseconds when event occurred offline")
    action: SyncActionType
    payload: Dict[str, Any]

class SyncBatchRequest(BaseModel):
    user_id: str
    events: List[SyncEventItem]

class SyncBatchResponse(BaseModel):
    processed_count: int
    failed_count: int
    synced_event_ids: List[str]
    server_time: str
