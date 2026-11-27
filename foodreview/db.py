# === foodreview/db.py ===
# Die eine Tür zur Datenbank. Jede Route, die Daten braucht, geht hier durch.

import psycopg2                  # "Dolmetscher" zwischen Python und PostgreSQL
from .config import BaseConfig   # Hier steht die Datenbank-Adresse (PG_URI)


def get_connection():
    # Öffnet eine neue Verbindung zur Neon-Datenbank und gibt sie zurück.
    # Wer sie benutzt, muss sie am Ende mit conn.close() wieder schließen.
    return psycopg2.connect(BaseConfig.PG_URI)
