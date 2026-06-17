"""
routes/admin.py — Personne 5 : Panel administration
====================================================
Liste des utilisateurs et des sessions (optionnel mais recommandé).
"""

from flask import Blueprint, render_template, session, redirect, url_for, flash
from functools import wraps
from config import get_db

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")


def admin_required(f):
    """Protège les routes admin."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Accès refusé.", "danger")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


@admin_bp.route("/")
@admin_required
def dashboard():
    db = get_db()
    users = list(db.utilisateurs.find())
    sessions_list = list(db.sessions.find().sort("date_connexion", -1))
    user_map = {str(u["_id"]): u.get("email", "Inconnu") for u in users}
    return render_template("admin.html", users=users, sessions=sessions_list, user_map=user_map)
