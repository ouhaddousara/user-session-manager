"""
app.py — Point d'entrée principal Flask
Personne 1 : ne pas modifier sauf pour activer les blueprints
"""

from flask import Flask, render_template
from config import SECRET_KEY, init_db
from datetime import datetime

app = Flask(__name__)
app.secret_key = SECRET_KEY

# Initialisation MongoDB au démarrage
with app.app_context():
    init_db()

# ── Blueprints (décommenter quand chaque personne livre son fichier) ──
from routes.auth import auth_bp
app.register_blueprint(auth_bp)

from routes.sessions import sessions_bp
app.register_blueprint(sessions_bp)

from routes.admin import admin_bp
app.register_blueprint(admin_bp)


@app.route("/")
def index():
    return render_template("index.html")

@app.route("/ping")
def ping():
    return {"status": "ok", "message": "Application opérationnelle ✓"}


if __name__ == "__main__":
    app.run(debug=True)
