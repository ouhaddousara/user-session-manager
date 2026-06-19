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
    db = get_db()
    user_id = session["user_id"]
    sessions = list(db.sessions.find({"utilisateur_id": ObjectId(user_id)}).sort("date_connexion", -1))
    
    active_count = len([s for s in sessions if not s.get("date_deconnexion")])
    
    # ── CORRECTION DU CALCUL DU TEMPS TOTAL ──
    total_sec = 0
    for s in sessions:
        if s.get("duree_secondes"):
            total_sec += s["duree_secondes"]
        elif not s.get("date_deconnexion"):
            # Session active : calcul temps réel
            duree = (datetime.now() - s["date_connexion"]).total_seconds()
            total_sec += int(duree)
    
    def format_total(seconds):
        hours = seconds // 3600
        mins = (seconds % 3600) // 60
        if hours > 0: return f"{hours}h {mins}min"
        return f"{mins}min"
    
    return render_template("history.html",
        sessions=sessions,
        active_count=active_count,
        total_time=format_total(total_sec)
    )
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
