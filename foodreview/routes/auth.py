# === foodreview/routes/auth.py ===
# Blueprint (Abteilung) "auth": Registrieren und Einloggen.
# Alle Adressen hier beginnen mit /auth (url_prefix).

import base64                                  # zum Verpacken der User-ID als Schlüssel
from flask import Blueprint, request, jsonify  # request = die Anfrage, jsonify = Antwort als JSON
from ..db import get_connection                # ".." = eine Ebene höher (foodreview/db.py)

# Die Abteilung anlegen: Name "auth", alle Routen beginnen mit /auth
auth_bp = Blueprint("auth", __name__, url_prefix="/auth")


# POST /auth/register -> neuen User anlegen
@auth_bp.post("/register")
def register():
    try:
        # Den mitgeschickten JSON-"Brief" öffnen -> Dictionary
        data = request.get_json()
        username = data.get("username")
        email = data.get("email")
        password = data.get("password")

        # Prüfen: Ist alles ausgefüllt?  -> sonst 400 (Bad Request)
        if not username or not email or not password:
            return jsonify({"error": "Username, email, and password are required"}), 400

        conn = get_connection()   # Tür zur Datenbank öffnen
        cur = conn.cursor()       # "Kugelschreiber", mit dem wir SQL schreiben

        # Prüfen: Gibt es die E-Mail schon?  -> sonst 409 (Conflict)
        # %s = Platzhalter; psycopg2 setzt die Werte sicher ein (Schutz vor SQL-Injection)
        cur.execute("SELECT id FROM users WHERE email = %s", (email,))
        existing_user = cur.fetchone()   # eine Zeile holen (oder None)
        if existing_user:
            cur.close()
            conn.close()
            return jsonify({"error": "Email is already registered"}), 409

        # Neuen User speichern; RETURNING * gibt die neue Zeile direkt zurück
        cur.execute(
            "INSERT INTO users (username, email, password) VALUES (%s, %s, %s) RETURNING *",
            (username, email, password),
        )
        user = cur.fetchone()
        conn.commit()   # Speichern-Knopf: ohne commit wird nichts dauerhaft gespeichert
        cur.close()
        conn.close()

        # 201 = Created (neu angelegt). Passwort geben wir NICHT zurück.
        return jsonify({"id": user[0], "username": user[1], "email": user[2]}), 201
    except Exception as e:
        # Sicherheitsnetz: unerwarteter Fehler -> 500 (Server Error)
        return jsonify({"error": str(e)}), 500


# POST /auth/login -> Schlüssel (X-API-Key) holen
@auth_bp.post("/login")
def login():
    try:
        data = request.get_json()
        email = data.get("email")
        password = data.get("password")

        if not email or not password:
            return jsonify({"error": "Email and password are required"}), 400

        conn = get_connection()
        cur = conn.cursor()
        # Gibt es einen User mit genau dieser E-Mail UND diesem Passwort?
        cur.execute(
            "SELECT id, username FROM users WHERE email = %s AND password = %s",
            (email, password),
        )
        user = cur.fetchone()
        cur.close()
        conn.close()

        if user:
            # Schlüssel = User-ID in Base64 verpackt (z. B. 1 -> "MQ==").
            # Hinweis: nur für den Kurs, in echten Apps nicht sicher!
            return (
                jsonify(
                    {"X-API-Key": base64.b64encode(str(user[0]).encode()).decode()}
                ),
                200,
            )
        else:
            # Falsche E-Mail oder falsches Passwort -> 401 (Unauthorized)
            return jsonify({"error": "Invalid email or password"}), 401
    except Exception as e:
        return jsonify({"error": "Server error", "details": str(e)}), 500
