from fastapi import FastAPI, Request
import json
from datetime import datetime

app = FastAPI(title="Notification Service (Webhook)")

LOG_FILE = "notifications.log"

def write_log(message: str):
    timestamp = datetime.now().isoformat()
    log_message = f"[{timestamp}] {message}\n"
    print(log_message, end="")
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(log_message)
    except Exception as e:
        print(f"Erreur d'écriture log: {e}")

@app.post("/webhook")
async def receive_webhook(request: Request):
    """Reçoit les événements poussés par l'Event Manager."""
    data = await request.json()
    event_id = data.get("id")
    event_type = data.get("event_type")
    
    write_log(f"WEBHOOK REÇU : Traitement de l'événement {event_type} (ID: {event_id})")
    
    return {"status": "ok", "message": "Notification processée"}
