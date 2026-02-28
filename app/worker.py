import asyncio
import os
import httpx
from datetime import datetime, timezone
from app.database import get_connection

# Configuration
MAX_RETRIES = int(os.getenv("MAX_RETRIES", "3"))
NOTIFICATION_WEBHOOK_URL = os.getenv("NOTIFICATION_WEBHOOK_URL", "http://127.0.0.1:8001/webhook")

async def process_pending_events():
    """Tâche de fond qui traite les événements PENDING."""
    while True:
        try:
            conn = get_connection()
            cursor = conn.cursor()
            
            # Récupérer les événements PENDING
            cursor.execute("SELECT * FROM events WHERE status = 'PENDING'")
            events = cursor.fetchall()
            
            for event in events:
                event_id = event["id"]
                retry_count = event["retry_count"]
                payload = event["payload"]
                event_type = event["event_type"]
                version = event["version"]
                
                # Tentative d'envoi via Webhook (Push)
                success = False
                try:
                    async with httpx.AsyncClient() as client:
                        response = await client.post(
                            NOTIFICATION_WEBHOOK_URL,
                            json={
                                "id": event_id,
                                "event_type": event_type,
                                "payload": payload,
                                "version": version
                            },
                            timeout=5.0
                        )
                        if response.status_code == 200:
                            success = True
                except Exception as e:
                    print(f"Erreur webhook pour {event_id}: {e}")
                
                now = datetime.now(timezone.utc).isoformat()
                
                if success:
                    # Traité avec succès
                    cursor.execute("""
                        UPDATE events SET status = 'PROCESSED', updated_at = ? WHERE id = ?
                    """, (now, event_id))
                else:
                    # Échec : on incrémente le retry
                    new_retry = retry_count + 1
                    new_status = 'FAILED' if new_retry >= MAX_RETRIES else 'PENDING'
                    cursor.execute("""
                        UPDATE events SET status = ?, retry_count = ?, updated_at = ? WHERE id = ?
                    """, (new_status, new_retry, now, event_id))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            print(f"Erreur dans le worker: {e}")
            
        # Pause avant de re-vérifier la base
        await asyncio.sleep(5)

def start_worker():
    """Démarre le worker en arrière-plan."""
    loop = asyncio.get_event_loop()
    loop.create_task(process_pending_events())
