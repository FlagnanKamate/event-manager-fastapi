import uuid
import json
import sqlite3
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException, status
from app.schemas import EventCreate, EventResponse
from app.database import get_connection

# APIRouter c'est comme un mini FastAPI
# ça permet d'organiser les routes dans des fichiers séparés
router = APIRouter()

@router.post("/events", response_model=EventResponse)
def receive_event(event: EventCreate):
    
    # 1. Idempotence : on utilise l'ID fourni, sinon on en génère un
    event_id = event.id if event.id else str(uuid.uuid4())
    
    # 2. On récupère la date et heure actuelle en UTC
    now = datetime.now(timezone.utc).isoformat()
    
    # 3. On convertit le payload (dictionnaire) en texte JSON
    # car SQLite stocke du texte, pas des dictionnaires Python
    payload_str = json.dumps(event.payload)
    
    # 4. On ouvre la connexion à la base de données
    conn = get_connection()
    cursor = conn.cursor()
    
    # 5. On insère l'événement dans la table
    try:
        cursor.execute("""
            INSERT INTO events 
            (id, event_type, source_service, payload, status, retry_count, version, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (event_id, event.event_type, event.source_service, payload_str, "PENDING", 0, event.version, now, now))
        
        # 6. On sauvegarde
        conn.commit()
    except sqlite3.IntegrityError:
        # L'événement existe déjà (ID dupliqué), on le considère comme traité par idempotence
        conn.rollback()
        # On peut soit renvoyer 409 Conflict, soit renvoyer 200 OK avec les données existantes.
        # Renvoyons une erreur 409 avec un message clair.
        conn.close()
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Événement avec l'id {event_id} existe déjà (Idempotence)."
        )
    finally:
        if conn:
            conn.close()
    
    # 7. On retourne l'événement créé
    return EventResponse(
        id=event_id,
        event_type=event.event_type,
        source_service=event.source_service,
        payload=payload_str,
        status="PENDING",
        retry_count=0,
        version=event.version,
        created_at=now,
        updated_at=now
    )