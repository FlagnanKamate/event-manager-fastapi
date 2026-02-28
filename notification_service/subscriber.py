import requests
import time
from datetime import datetime

# L'adresse de l'Event Manager
EVENT_MANAGER_URL = "http://127.0.0.1:8000"

# Le fichier où on écrit les notifications
LOG_FILE = "notifications.log"

# Intervalle entre chaque vérification (en secondes)
POLL_INTERVAL = 10

def write_log(message: str):
    # Écrit un message dans notifications.log
    # et l'affiche dans le terminal
    timestamp = datetime.now().isoformat()
    log_message = f"[{timestamp}] {message}\n"
    
    # Affiche dans le terminal
    print(log_message)
    
    # Écrit dans le fichier
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(log_message)

def update_event_status(event_id: str, status: str):
    # Met à jour le statut d'un événement
    try:
        requests.patch(
            f"{EVENT_MANAGER_URL}/events/{event_id}",
            json={"status": status}
        )
    except Exception as e:
        write_log(f"Erreur mise à jour statut : {e}")

def process_events():
    # Récupère les événements PENDING et les traite
    try:
        # 1. Appelle GET /events?status=PENDING
        response = requests.get(
            f"{EVENT_MANAGER_URL}/events",
            params={"status": "PENDING"}
        )
        
        # 2. Vérifie que la requête a réussi
        if response.status_code != 200:
            write_log(f"Erreur API : {response.status_code}")
            return
        
        # 3. Récupère la liste des événements
        data = response.json()
        events = data.get("events", [])
        
        if not events:
            write_log("Aucun événement PENDING pour le moment...")
            return
        
        # 4. Traite chaque événement
        for event in events:
            event_id = event["id"]
            event_type = event["event_type"]
            source = event["source_service"]
            
            # Simule le traitement
            write_log(
                f"Traitement : {event_type} "
                f"de {source} (id: {event_id})"
            )
            
            # Met à jour le statut vers PROCESSED
            update_event_status(event_id, "PROCESSED")
            write_log(f"Événement {event_id} → PROCESSED ")
            
    except Exception as e:
        write_log(f"Erreur connexion Event Manager : {e}")

def main():
    write_log("Notification Service démarré ")
    write_log(f"Polling toutes les {POLL_INTERVAL} secondes...")
    
    # Boucle infinie
    while True:
        process_events()
        time.sleep(POLL_INTERVAL)

# Point d'entrée du script
if __name__ == "__main__":
    main()