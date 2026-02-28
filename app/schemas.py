from pydantic import BaseModel
from typing import Optional

# Schema pour recevoir un événement (ce que l'émetteur envoie)
class EventCreate(BaseModel):
    id: Optional[str] = None # Idempotence : si fourni, sera l'id de l'événement
    event_type: str
    source_service: str
    payload: dict
    version: Optional[str] = "1.0" # Event Versioning

# Schema pour répondre avec un événement (ce qu'on renvoie)
class EventResponse(BaseModel):
    id: str
    event_type: str
    source_service: str
    payload: str
    status: str
    retry_count: int
    version: str
    created_at: str
    updated_at: str

# Schema pour les métriques
class MetricsResponse(BaseModel):
    total: int
    by_status: dict
    by_type: dict
    
# Schema pour mettre à jour le statut d'un événement
class EventStatusUpdate(BaseModel):
    status: str