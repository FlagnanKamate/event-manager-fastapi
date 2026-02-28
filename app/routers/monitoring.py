import json
from fastapi import APIRouter, HTTPException
from app.database import get_connection
from app.schemas import EventStatusUpdate
from datetime import datetime, timezone

router = APIRouter()

# HEALTH
@router.get("/health")
def health():
# Retourne l'état du service
    return {
        "status": "ok",
        "version": "1.0.0",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

# METRICS
@router.get("/metrics")
def metrics():
    conn = get_connection()
    cursor = conn.cursor()
    
# Compte le total des événements
    cursor.execute("SELECT COUNT(*) as total FROM events")
    total = cursor.fetchone()["total"]
    
 # Compte par statut
    cursor.execute("""
        SELECT status, COUNT(*) as count 
        FROM events 
        GROUP BY status
    """)
    rows = cursor.fetchall()
    by_status = {row["status"]: row["count"] for row in rows}
    
 # Compte par type d'événement
    cursor.execute("""
        SELECT event_type, COUNT(*) as count 
        FROM events 
        GROUP BY event_type
    """)
    rows = cursor.fetchall()
    by_type = {row["event_type"]: row["count"] for row in rows}
    
    conn.close()
    
    return {
        "total": total,
        "by_status": by_status,
        "by_type": by_type
    }

# LISTE DES ÉVÉNEMENTS 
@router.get("/events")
def get_events(
    status: str = None,
    event_type: str = None,
    source_service: str = None,
    page: int = 1,
    limit: int = 10
):
    conn = get_connection()
    cursor = conn.cursor()
    
# On construit la requête SQL avec les filtres
    query = "SELECT * FROM events WHERE 1=1"
    params = []
    
# On ajoute les filtres seulement s'ils sont fournis
    if status:
        query += " AND status = ?"
        params.append(status)
    
    if event_type:
        query += " AND event_type = ?"
        params.append(event_type)
    
    if source_service:
        query += " AND source_service = ?"
        params.append(source_service)
    
# Pagination : on calcule combien de lignes sauter
    offset = (page - 1) * limit
    query += " ORDER BY created_at DESC LIMIT ? OFFSET ?"
    params.append(limit)
    params.append(offset)
    
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()
    
# On convertit chaque ligne en dictionnaire
    events = []
    for row in rows:
        events.append({
            "id": row["id"],
            "event_type": row["event_type"],
            "source_service": row["source_service"],
            "payload": row["payload"],
            "status": row["status"],
            "retry_count": row["retry_count"],
            "version": row["version"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"]
        })
    
    return {"events": events, "page": page, "limit": limit}

# DÉTAIL D'UN ÉVÉNEMENT
@router.get("/events/{event_id}")
def get_event(event_id: str):
    conn = get_connection()
    cursor = conn.cursor()
    
    cursor.execute("SELECT * FROM events WHERE id = ?", (event_id,))
    row = cursor.fetchone()
    conn.close()
    
# Si l'événement n'existe pas on retourne une erreur 404
    if not row:
        raise HTTPException(status_code=404, detail="Événement non trouvé")
    
    return {
        "id": row["id"],
        "event_type": row["event_type"],
        "source_service": row["source_service"],
        "payload": row["payload"],
        "status": row["status"],
        "retry_count": row["retry_count"],
        "version": row["version"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"]
    }
    
# MISE À JOUR DU STATUT D'UN ÉVÉNEMENT
# MISE À JOUR DU STATUT D'UN ÉVÉNEMENT
@router.patch("/events/{event_id}")
def update_event_status(event_id: str, update: EventStatusUpdate):
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM events WHERE id = ?", (event_id,))
    row = cursor.fetchone()

    if not row:
        conn.close()
        raise HTTPException(status_code=404, detail="Evenement non trouve")

    now = datetime.now(timezone.utc).isoformat()
    cursor.execute("""
        UPDATE events 
        SET status = ?, updated_at = ?
        WHERE id = ?
    """, (update.status, now, event_id))

    conn.commit()
    conn.close()

    return {"message": f"Statut mis a jour vers {update.status}"}
    
    
    
    