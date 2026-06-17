"""
routes/sessions.py — Personne 3 : Gestion des sessions
=======================================================
Création, fermeture et historique des sessions MongoDB.
"""

from flask import Blueprint, render_template, session
from datetime import datetime
from bson.objectid import ObjectId
from config import get_db
from routes.auth import login_required

sessions_bp = Blueprint("sessions", __name__)


# ── Page historique ──────────────────────────────────────────────────
@sessions_bp.route("/history")
@login_required
def history():
    sessions = get_historique(session["user_id"])
    return render_template("history.html", sessions=sessions)


# ── Fonctions utilitaires (appelées depuis auth.py) ──────────────────

def creer_session(utilisateur_id, adresse_ip):
    """Crée un document session à la connexion."""
    db = get_db()
    session_doc = {
        "utilisateur_id": ObjectId(utilisateur_id),
        "date_connexion": datetime.now(),
        "adresse_ip": adresse_ip
    }
    result = db.sessions.insert_one(session_doc)
    return str(result.inserted_id)

def fermer_session(session_id):
    """Enregistre date_deconnexion et durée."""
    if not session_id:
        return
    db = get_db()
    session_doc = db.sessions.find_one({"_id": ObjectId(session_id)})
    if session_doc and "date_connexion" in session_doc:
        date_connexion = session_doc["date_connexion"]
        date_deconnexion = datetime.now()
        duree_secondes = int((date_deconnexion - date_connexion).total_seconds())
        db.sessions.update_one(
            {"_id": ObjectId(session_id)},
            {"$set": {
                "date_deconnexion": date_deconnexion,
                "duree_secondes": duree_secondes
            }}
        )

def get_historique(utilisateur_id):
    """Retourne les sessions passées d'un utilisateur."""
    db = get_db()
    return list(db.sessions.find({"utilisateur_id": ObjectId(utilisateur_id)}).sort("date_connexion", -1))
