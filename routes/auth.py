"""
routes/auth.py — Personne 2 : Authentification
===============================================
Inscription, connexion, déconnexion et décorateur @login_required.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from functools import wraps
from config import get_db

auth_bp = Blueprint("auth", __name__)


# ── Décorateur login_required ────────────────────────────────────────
def login_required(f):
    """Protège une route — redirige vers /login si non connecté."""
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Connectez-vous pour accéder à cette page.", "warning")
            return redirect(url_for("auth.login"))
        return f(*args, **kwargs)
    return decorated


# ── Inscription ──────────────────────────────────────────────────────
@auth_bp.route("/register", methods=["GET", "POST"])
def register():
    # TODO — Personne 2
    return render_template("register.html")


# ── Connexion ────────────────────────────────────────────────────────
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    # TODO — Personne 2
    return render_template("login.html")


# ── Déconnexion ──────────────────────────────────────────────────────
@auth_bp.route("/logout")
def logout():
    # TODO — Personne 2
    session.clear()
    return redirect(url_for("auth.login"))


# ── Dashboard (page privée exemple) ─────────────────────────────────
@auth_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")
