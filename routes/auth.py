"""
routes/auth.py — Personne 2 : Authentification
===============================================
Inscription, connexion, déconnexion et décorateur @login_required.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from functools import wraps
from config import get_db
import bcrypt
from datetime import datetime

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
    if request.method == "POST":
        nom = request.form.get("nom")
        prenom = request.form.get("prenom")
        email = request.form.get("email")
        password = request.form.get("password")

        if not (nom and prenom and email and password):
            flash("Veuillez remplir tous les champs.", "danger")
            return render_template("register.html")

        db = get_db()
        if db.utilisateurs.find_one({"email": email}):
            flash("Cet email est déjà utilisé.", "danger")
            return render_template("register.html")

        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
        
        user_doc = {
            "nom": nom,
            "prenom": prenom,
            "email": email,
            "mot_de_passe_hache": hashed_pw.decode('utf-8'),
            "date_inscription": datetime.now(),
            # Contrôle d'accès : tout nouvel utilisateur reçoit le rôle "user" par défaut.
            # Pour promouvoir un compte au rôle "admin" (et débloquer /admin),
            # utilisez le script promote_admin.py à la racine du projet,
            # ou modifiez directement le champ 'role' dans MongoDB Atlas.
            "role": "user"
        }
        
        db.utilisateurs.insert_one(user_doc)
        flash("Inscription réussie. Vous pouvez vous connecter.", "success")
        return redirect(url_for("auth.login"))

    return render_template("register.html")


# ── Connexion ────────────────────────────────────────────────────────
@auth_bp.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        db = get_db()
        user = db.utilisateurs.find_one({"email": email})

        if user and bcrypt.checkpw(password.encode('utf-8'), user["mot_de_passe_hache"].encode('utf-8')):
            session["user_id"] = str(user["_id"])
            session["nom"] = user.get("nom", "")
            # Le rôle est toujours relu depuis MongoDB à chaque connexion (jamais mis en cache).
            # Ainsi, toute promotion via promote_admin.py est prise en compte dès la prochaine
            # authentification de l'utilisateur, sans redémarrage du serveur.
            session["role"] = user.get("role", "user")
            
            # P3 integration
            from routes.sessions import creer_session
            session_id = creer_session(str(user["_id"]), request.remote_addr)
            session["mongo_session_id"] = session_id
            
            flash("Connexion réussie.", "success")
            return redirect(url_for("auth.dashboard"))
        else:
            flash("Email ou mot de passe incorrect.", "danger")

    return render_template("login.html")


# ── Déconnexion ──────────────────────────────────────────────────────
@auth_bp.route("/logout")
def logout():
    mongo_session_id = session.get("mongo_session_id")
    if mongo_session_id:
        from routes.sessions import fermer_session
        fermer_session(mongo_session_id)
    session.clear()
    flash("Vous êtes déconnecté.", "info")
    return redirect(url_for("auth.login"))


# ── Dashboard (page privée exemple) ─────────────────────────────────
@auth_bp.route("/dashboard")
@login_required
def dashboard():
    return render_template("dashboard.html")
