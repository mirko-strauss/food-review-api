# === foodreview/routes/restaurants.py ===
# Blueprint (Abteilung) "restaurants": Restaurants und ihre Bewertungen.
# Alle Adressen beginnen mit /restaurants. Alle Routen hier sind geschützt
# (@require_auth) -> man braucht den Header "X-API-Key".

from flask import Blueprint, request, jsonify, g   # g = Notizzettel vom Türsteher
from ..utils.auth_utils import require_auth        # der Türsteher
from ..db import get_connection                    # die Tür zur Datenbank

restaurants_bp = Blueprint("restaurants", __name__, url_prefix="/restaurants")


# POST /restaurants/ -> neues Restaurant anlegen
@restaurants_bp.post("/")   # 1. Adresse
@require_auth               # 2. Türsteher
def create():               # 3. Raum
    try:
        data = request.get_json()
        name = data.get("name")
        description = data.get("description", "")   # fehlt sie -> leerer Text

        if not name:
            return jsonify({"error": "Restaurant name is required"}), 400

        # Wer ist gerade eingeloggt? Steht auf dem Notizzettel g
        # (der Türsteher hat ihn aus dem X-API-Key gelesen)
        user_id = g.get("user_id")

        conn = get_connection()
        cur = conn.cursor()
        # Restaurant speichern; der eingeloggte User wird Besitzer (owner_id)
        cur.execute(
            "INSERT INTO restaurants (name, description, owner_id) VALUES (%s, %s, %s) RETURNING id",
            (name, description, user_id),
        )
        restaurant_id = cur.fetchone()[0]   # die neue id
        conn.commit()                        # dauerhaft speichern
        cur.close()
        conn.close()

        return (
            jsonify(
                {
                    "id": restaurant_id,
                    "name": name,
                    "description": description,
                    "owner_id": user_id,
                }
            ),
            201,   # Created
        )
    except Exception as e:
        return jsonify({"error": "Server error", "details": str(e)}), 500


# GET /restaurants/ -> alle Restaurants mit Anzahl Bewertungen und Durchschnitt
# (gleiche Adresse wie oben, aber GET statt POST = andere Tür)
@restaurants_bp.get("/")
@require_auth
def get_restaurants():
    try:
        conn = get_connection()
        cur = conn.cursor()
        # LEFT JOIN: auch Restaurants OHNE Bewertung erscheinen
        # COUNT = Anzahl Bewertungen, AVG = Durchschnitt, ROUND = auf 2 Stellen
        # COALESCE(..., 0): kein Wert vorhanden -> 0
        # GROUP BY: eine Ergebniszeile pro Restaurant
        cur.execute("""
            SELECT
                r.id,
                r.name,
                r.description,
                r.owner_id,
                COUNT(rv.id) AS total_reviews,
                COALESCE(ROUND(AVG(rv.rating)::numeric, 2), 0) AS average_rating
            FROM restaurants r
            LEFT JOIN reviews rv ON rv.restaurant_id = r.id
            GROUP BY r.id, r.name, r.description, r.owner_id
        """)
        rows = cur.fetchall()   # ALLE Zeilen holen (fetchone = nur eine)
        cur.close()
        conn.close()

        restaurants = []
        # z. B. "http://127.0.0.1:8080" - für den Link zu den Bewertungen
        base_url = request.host_url.rstrip("/")
        # Jede Tabellenzeile (Tupel) in ein Dictionary umbauen
        for row in rows:
            restaurant_id = row[0]
            restaurants.append(
                {
                    "id": restaurant_id,
                    "name": row[1],
                    "description": row[2],
                    "owner_id": row[3],
                    "total_reviews": row[4],
                    "average_rating": float(row[5]),
                    "reviews_url": f"{base_url}/restaurants/{restaurant_id}/reviews",
                }
            )
        # nach id sortieren, damit die Reihenfolge immer gleich ist
        restaurants.sort(key=lambda x: x["id"])
        return jsonify(restaurants), 200
    except Exception as e:
        return jsonify({"error": "Server error", "details": str(e)}), 500


# POST /restaurants/<id>/reviews -> Bewertung für ein Restaurant abgeben
# <int:restaurant_id> = Platzhalter in der Adresse, nur Zahlen erlaubt
# (/restaurants/1/reviews -> restaurant_id = 1)
@restaurants_bp.post("/<int:restaurant_id>/reviews")
@require_auth
def create_review(restaurant_id):
    try:
        data = request.get_json()
        rating = data.get("rating")
        comment = data.get("comment", "")

        # Note muss zwischen 1 und 5 liegen -> sonst 400
        # (die Datenbank prüft das zusätzlich mit CHECK)
        if not rating or not (1 <= int(rating) <= 5):
            return jsonify({"error": "Rating must be an integer between 1 and 5"}), 400

        user_id = g.get("user_id")   # Bewerter = eingeloggter User

        conn = get_connection()
        cur = conn.cursor()

        # Gibt es das Restaurant überhaupt? -> sonst 404 (Not Found)
        cur.execute("SELECT id FROM restaurants WHERE id = %s", (restaurant_id,))
        restaurant = cur.fetchone()
        if not restaurant:
            cur.close()
            conn.close()
            return jsonify({"error": "Restaurant not found"}), 404

        # Bewertung speichern ("""...""" = Text über mehrere Zeilen)
        cur.execute(
            """
            INSERT INTO reviews (user_id, restaurant_id, rating, comment)
            VALUES (%s, %s, %s, %s)
            RETURNING id
            """,
            (user_id, restaurant_id, rating, comment),
        )
        review_id = cur.fetchone()[0]
        conn.commit()
        cur.close()
        conn.close()

        return (
            jsonify(
                {
                    "id": review_id,
                    "restaurant_id": restaurant_id,
                    "user_id": user_id,
                    "rating": rating,
                    "comment": comment,
                }
            ),
            201,
        )
    except Exception as e:
        return jsonify({"error": "Server error", "details": str(e)}), 500


# GET /restaurants/<id>/reviews -> alle Bewertungen eines Restaurants
@restaurants_bp.get("/<int:restaurant_id>/reviews")
@require_auth
def get_reviews(restaurant_id):
    try:
        conn = get_connection()
        cur = conn.cursor()

        # Gibt es das Restaurant? -> sonst 404
        cur.execute("SELECT id, name FROM restaurants WHERE id = %s", (restaurant_id,))
        restaurant = cur.fetchone()
        if not restaurant:
            cur.close()
            conn.close()
            return jsonify({"error": "Restaurant not found"}), 404

        # Bewertungen holen, mit dem Namen des Bewerters
        # JOIN verbindet reviews (r) mit users (u) -> Name statt user_id
        # ORDER BY r.id DESC = neueste zuerst
        cur.execute(
            """
            SELECT r.id, r.rating, r.comment, u.username
            FROM reviews r
            JOIN users u ON r.user_id = u.id
            WHERE r.restaurant_id = %s
            ORDER BY r.id DESC
        """,
            (restaurant_id,),
        )
        rows = cur.fetchall()
        cur.close()
        conn.close()

        reviews = []
        for row in rows:
            reviews.append(
                {
                    "review_id": row[0],
                    "rating": row[1],
                    "comment": row[2],
                    "reviewed_by": row[3],
                }
            )

        return (
            jsonify(
                {
                    "restaurant_id": restaurant[0],
                    "restaurant_name": restaurant[1],
                    "total_reviews": len(reviews),
                    # Durchschnitt = Summe / Anzahl; keine Bewertungen -> 0
                    # (sonst Division durch null)
                    "average_rating": (
                        sum([r["rating"] for r in reviews]) / len(reviews)
                        if reviews
                        else 0
                    ),
                    "reviews": reviews,
                }
            ),
            200,
        )
    except Exception as e:
        return jsonify({"error": "Server error", "details": str(e)}), 500
