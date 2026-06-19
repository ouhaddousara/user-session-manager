"""
routes/admin.py — Personne 5 : Panel administration
====================================================

"""

from flask import Blueprint, render_template, session, redirect, url_for, flash
from functools import wraps
from config import get_db
from flask import request 
from bson.objectid import ObjectId 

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
    
    # Stats supplémentaires
    active_sessions = len([s for s in sessions_list if not s.get("date_deconnexion")])
    admin_count = len([u for u in users if u.get("role") == "admin"])
    
    # Compteur de sessions par utilisateur
    session_counts = {}
    for s in sessions_list:
        uid = str(s.get("utilisateur_id", ""))
        session_counts[uid] = session_counts.get(uid, 0) + 1
    
    return render_template("admin.html", 
        users=users, 
        sessions_list=sessions_list, 
        user_map=user_map,
        active_sessions=active_sessions,
        admin_count=admin_count,
        session_counts=session_counts
    )


# ── Supprimer un utilisateur ─────────────────────────────────────
@admin_bp.route("/delete-user/<user_id>", methods=["POST"])
@admin_required
def delete_user(user_id):
    db = get_db()
    
    # Empêcher la suppression de son propre compte
    if user_id == session.get("user_id"):
        flash("Vous ne pouvez pas supprimer votre propre compte.", "danger")
        return redirect(url_for("admin.dashboard"))
    
    # Supprimer l'utilisateur
    result = db.utilisateurs.delete_one({"_id": ObjectId(user_id)})
    
    if result.deleted_count > 0:
        # Supprimer aussi ses sessions
        db.sessions.delete_many({"utilisateur_id": ObjectId(user_id)})
        flash("Utilisateur supprimé avec succès.", "success")
    else:
        flash("Utilisateur non trouvé.", "danger")
    
    return redirect(url_for("admin.dashboard"))