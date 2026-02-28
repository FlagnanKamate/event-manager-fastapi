import requests  # Pour envoyer des requêtes HTTP
import time      # Pour faire des pauses
import random    # Pour choisir un événement aléatoirement

# Adresse de l'Event Manager
EVENT_MANAGER_URL = "http://127.0.0.1:8000"

# Liste des faux événements qui simulent Order et Payment Service
FAKE_EVENTS = [
    {
        "event_type": "order.created",
        "source_service": "order",
        "version": "1.0",
        "payload": {
            "order_id": "ORD-001",
            "customer_id": "CUST-123",
            "amount": 49.99
        }
    },
    {
        "event_type": "order.cancelled",
        "source_service": "order",
        "version": "1.1",
        "payload": {
            "order_id": "ORD-002",
            "reason": "Client a changé d'avis"
        }
    },
    {
        "id": "PAYMENT-IDEMPOTENCE-TEST-001", # ID fixe pour tester le rejet (409 Conflict)
        "event_type": "payment.validated",
        "source_service": "payment",
        "version": "2.0",
        "payload": {
            "payment_id": "PAY-001",
            "order_id": "ORD-001",
            "amount": 49.99
        }
    },
    {
        "event_type": "payment.failed",
        "source_service": "payment",
        "version": "1.0",
        "payload": {
            "payment_id": "PAY-002",
            "reason": "Fonds insuffisants"
        }
    }
]

def send_event(event: dict):
    try:
        # Envoie l'événement via POST /events
        response = requests.post(
            f"{EVENT_MANAGER_URL}/events",
            json=event
        )
        if response.status_code == 200:
            print(f"Envoyé : {event['event_type']} ({event['source_service']})")
        else:
            print(f"Erreur : {response.status_code}")
    except Exception as e:
        # Si l'Event Manager n'est pas lancé
        print(f"Event Manager inaccessible : {e}")

def main():
    print("Simulateur démarré - CTRL+C pour arrêter\n")
    count = 0
    
    while True:
        # Choisit un événement aléatoire et l'envoie
        event = random.choice(FAKE_EVENTS)
        send_event(event)
        count += 1
        print(f"Total envoyés : {count}\n")
        
        # Attend 5 secondes avant le prochain envoi
        time.sleep(5)

if __name__ == "__main__":
    main()