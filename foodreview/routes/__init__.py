# === foodreview/routes/__init__.py ===
# Das "Regal": sammelt alle Blueprints, damit foodreview/__init__.py sie
# mit EINER Zeile holen kann (from .routes import auth_bp, restaurants_bp).
# VS Code meldet "imported but unused" - das ist hier gewollt.

from .auth import auth_bp
from .restaurants import restaurants_bp
