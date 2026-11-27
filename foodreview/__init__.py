# === foodreview/__init__.py ===
# Die "App-Fabrik": Hier wird die Flask-App gebaut und zusammengesteckt.
# Diese Datei macht den Ordner "foodreview" außerdem zu einem Python-Paket.

from flask import Flask
# Die Blueprints (Abteilungen) aus dem Regal "routes" holen
from .routes import auth_bp, restaurants_bp


def create_app():
    # create_app() baut die App und gibt sie zurück.
    # Flask ruft diese Funktion beim Start automatisch auf:
    #   flask --app foodreview run --debug --port 8080
    app = Flask(__name__, instance_relative_config=True)

    # Abteilungen in die App einhängen
    app.register_blueprint(auth_bp)         # /auth/...        (Registrieren, Login)
    app.register_blueprint(restaurants_bp)  # /restaurants/... (Restaurants, Bewertungen)

    return app
