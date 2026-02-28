from dataclasses import dataclass
from datetime import datetime

@dataclass
class Event:
    id: str
    event_type: str
    source_service: str
    payload: str
    status: str
    retry_count: int
    version: str
    created_at: str
    updated_at: str