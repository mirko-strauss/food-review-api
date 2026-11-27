# === foodreview/config.py ===
# Einstellungen des Projekts an einer Stelle sammeln.

import os


class BaseConfig:
    # Die Datenbank-Adresse (mit Passwort) steht NICHT im Code,
    # sondern wird aus der Umgebungsvariable PG_URI gelesen.
    # Gesetzt wird sie im Terminal mit: export PG_URI="..."
    # Eselsbrücke: Passwort in den Tresor (Terminal), nicht auf den Zettel (Code).
    PG_URI = os.getenv("PG_URI")
