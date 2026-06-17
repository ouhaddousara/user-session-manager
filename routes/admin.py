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
    # TODO — Personne 5
    return render_template("admin.html", users=[], sessions=[])
