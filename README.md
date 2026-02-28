# Event Manager - Test Technique Backend

Ce dépôt contient l'implémentation du service Event Manager, réalisé dans le cadre du test technique Backend (Python / FastAPI). Le service centralise la réception, le stockage et la distribution d'événements asynchrones.

## Fonctionnalités implémentées

### Exigences de base
- Ingestion des événements : Endpoint `POST /events` permettant d'enregistrer les événements en base de données SQLite.
- Monitoring API REST : Différentes routes en lecture seule (`GET /health`, `GET /metrics`, `GET /events`, `GET /events/{id}`) incluant la pagination et le filtrage.
- Notification Service (Subscriber) : Un script fonctionnant en polling périodique pour consommer les événements en attente.

### Fonctionnalités bonus
- Worker asynchrone interne : Traitement en tâche de fond des événements au sein de l'application FastAPI.
- Mécanisme de Retry : Relance automatique des événements échoués (limite maximale configurable, par défaut 3).
- Idempotence : Rejet des requêtes dupliquées via un identifiant unique (renvoie une erreur HTTP 409 Conflict).
- Event Versioning : Support d'un champ version optionnel dans le payload.
- Mode Push / Webhook : Serveur secondaire permettant de recevoir les événements traités via webhook (en remplacement du polling).

## Architecture du projet

1. Event Manager (Port 8000) : Application principale FastAPI. Elle gère l'ingestion, expose les métriques et exécute le worker asynchrone en arrière-plan.
2. Notification Service (Port 8001) : Service de destination des événements. Deux modes sont disponibles :
   - Mode Webhook (Push) : Serveur léger démarré par défaut dans le Docker Compose, recevant les appels du worker.
   - Mode Poller (Pull) : Script autonome interrogeant l'API à intervalles réguliers.
3. Simulateur : Script générant des événements aléatoires (Order, Payment) pour simuler l'activité des microservices amonts.

## Lancement du projet

### Utilisation avec Docker Compose

C'est la méthode recommandée pour exécuter l'ensemble des services simultanément.

1. Initialiser les variables d'environnement (optionnel) :
   ```bash
   cp .env.example .env
   ```
2. Démarrer les conteneurs :
   ```bash
   docker-compose up --build
   ```
Les trois services (API, Webhook et Simulateur) démarreront et commenceront à échanger des données.

### Exécution locale (Python)

Prérequis : Installation des dépendances via `pip install -r requirements.txt`.

Il est nécessaire d'ouvrir plusieurs terminaux pour lancer les différents composants :

Terminal 1 - Event Manager :
```bash
uvicorn app.main:app --reload
```

Terminal 2 - Notification Service :

Pour démarrer le mode Webhook (Push) :
```bash
uvicorn notification_service.webhook_server:app --port 8001
```

Alternativement, pour le mode Poller (Pull) :
```bash
python notification_service/subscriber.py
```

Terminal 3 - Simulateur :
```bash
python simulator/emit_events.py
```

## Exemples d'utilisation (cURL)

Création d'un événement standard :
```bash
curl -X POST http://localhost:8000/events \
     -H "Content-Type: application/json" \
     -d '{"event_type": "order.created", "source_service": "order", "payload": {"amount": 50}, "version": "1.0"}'
```

Test de l'idempotence (à exécuter deux fois pour observer l'erreur 409) :
```bash
curl -X POST http://localhost:8000/events \
     -H "Content-Type: application/json" \
     -d '{"id": "uuid-statique-1234", "event_type": "order.cancelled", "source_service": "order", "payload": {}}'
```

Consultation des métriques et de la santé du service :
```bash
curl http://localhost:8000/health
curl http://localhost:8000/metrics
```

Recherche paginée et filtrée :
```bash
curl "http://localhost:8000/events?limit=5&page=1&status=PROCESSED&source_service=order"
```

## Comportement du Notification Service

L'application est configurée par défaut en mode Push grâce au worker intégré (paramètre `WORKER_ENABLED=true` dans le fichier `.env`).

- Mode Push : Le worker récupère les événements en attente et les transmet instantanément au serveur Webhook via une requête HTTP POST. Le résultat est inscrit dans les journaux. En cas d'erreur réseau, le worker utilise son mécanisme de retry limité.
- Mode Pull : Si le worker est désactivé, les événements s'accumulent en base de données sans être traités en arrière-plan. L'exécution du script `subscriber.py` permet de les dépiler via des requêtes GET périodiques (toutes les 10 secondes).

## Limites actuelles et pistes d'amélioration

- Concurrence SQLite : La base de données SQLite peut rencontrer des verrous (database is locked) sous une très forte charge concurrente en écriture. Une migration vers PostgreSQL serait recommandée pour un environnement de production.
- Gestion du Worker asynchrone : Un worker natif asyncio tournant en boucle infinie dans l'application FastAPI peut impacter les performances globales de l'API s'il exécute des opérations réseau bloquantes ou ralenties. L'utilisation d'un système de file d'attente dédié (comme Celery associé à Redis ou RabbitMQ) offrirait une fiabilité et une scalabilité nettement supérieures.
- Sécurité : L'API ne dispose pas actuellement d'authentification. Il serait pertinent de sécuriser les endpoints avec des tokens d'accès et d'implémenter un mécanisme de vérification de signature (HMAC) pour garantir l'origine des webhooks.
- Stratégie d'idempotence : Actuellement gérée de manière stricte par les contraintes d'unicité de la clé primaire de la base de données SQLite. Une approche plus légère avec un cache distribué (utilisant une vérification TTL via Redis) optimiserait la détection des doublons avant même de nécessiter un accès à la base de données principale.
