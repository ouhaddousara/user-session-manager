"""
routes/sessions.py — Personne 3 : Gestion des sessions
=======================================================
Création, fermeture et historique des sessions MongoDB.
"""

from flask import Blueprint, render_template
from config import get_db
from routes.auth import login_required

sessions_bp = Blueprint("sessions", __name__)


# ── Page historique ──────────────────────────────────────────────────
@sessions_bp.route("/history")
@login_required
def history():
    # TODO — Personne 3
    return render_template("history.html", sessions=[])


# ── Fonctions utilitaires (appelées depuis auth.py) ──────────────────

def creer_session(utilisateur_id, adresse_ip):
    """Crée un document session à la connexion. TODO — Personne 3"""
    pass

def fermer_session(session_id):
    """Enregistre date_deconnexion et durée. TODO — Personne 3"""
    pass

def get_historique(utilisateur_id):
    """Retourne les sessions passées d'un utilisateur. TODO — Personne 3"""
    pass
