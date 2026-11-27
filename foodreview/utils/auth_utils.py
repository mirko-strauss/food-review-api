# === foodreview/utils/auth_utils.py ===
# Der "Türsteher": ein Decorator, der vor geschützte Routen gestellt wird.
# Benutzung:  @require_auth  direkt unter der Adresse (@restaurants_bp.post(...)).
# Reihenfolge merken: Adresse -> Türsteher -> Raum (Funktion).

import base64
from functools import wraps            # behält Name/Infos der echten Funktion
from flask import request, jsonify, g  # g = "Notizzettel", gilt für eine Anfrage
from ..db import get_connection


def require_auth(func):
    # func = die eigentliche Funktion (der "Raum"), z. B. create()
    @wraps(func)
    def wrapper(*args, **kwargs):
        # wrapper = der Türsteher. Er läuft VOR der eigentlichen Funktion.

        # 1. Schlüssel aus der Anfrage holen (Header "X-API-Key")
        api_key = request.headers.get("X-API-Key")
        if not api_key:
            return jsonify({"error": "You need to log in"}), 401

        # 2. Schlüssel entschlüsseln (MQ== wird zu 1)
        try:
            decoded_id = base64.b64decode(api_key).decode()
            user_id = int(decoded_id)
        except Exception:
            return jsonify({"error": "Invalid X-API-Key"}), 401

        # 3. Gibt es diesen User wirklich?
        try:
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT id, username FROM users WHERE id = %s", (user_id,))
            user = cur.fetchone()
            cur.close()
            conn.close()

            if not user:
                return jsonify({"error": "Invalid user"}), 401

            # 4. User auf den Notizzettel g schreiben -> die Route kann ihn lesen
            g.user_id = user[0]
            g.username = user[1]

            # Alles ok -> Tür auf: die eigentliche Funktion ausführen
            return func(*args, **kwargs)
        except Exception as e:
            return jsonify({"error": "Server error", "details": str(e)}), 500

    # Der Decorator gibt den Türsteher zurück, der jetzt vor der Funktion steht
    return wrapper
