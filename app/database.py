import sqlite3
from datetime import datetime

# Nom de la base de données SQLite
DATABASE_NAME = "events.db"

# Ouvre une connexion à la base de données
def get_connection():
    # Création automatique si elle n'existe pas
    conn = sqlite3.connect(DATABASE_NAME)
    
    # Récupérer les résultats comme des dictionnaires
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_connection()
    
    # On crée un curseur pour exécuter les commandes SQL
    cursor = conn.cursor()
    
    # On exécute le SQL qui crée la table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY,
            event_type TEXT NOT NULL,
            source_service TEXT NOT NULL,
            payload TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'PENDING',
            retry_count INTEGER NOT NULL DEFAULT 0,
            version TEXT NOT NULL DEFAULT '1.0',
            created_at DATETIME NOT NULL,
            updated_at DATETIME NOT NULL
        )
    """)
    
    # On sauvegarde les changements
    conn.commit()
    
    # On ferme la connexion
    conn.close()