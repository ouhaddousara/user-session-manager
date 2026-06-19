"""
routes/auth.py — Personne 2 : Authentification
===============================================
Inscription, connexion, déconnexion et décorateur @login_required.
"""

from flask import Blueprint, render_template, request, redirect, url_for, session, flash
from functools import wraps
from config import get_db
import bcrypt
from datetime import datetime as dt
from bson.objectid import ObjectId
from datetime import timedelta 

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
            "date_inscription": dt.now(),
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
    db = get_db()
    user_id = session["user_id"]
    
    all_sessions = list(db.sessions.find({"utilisateur_id": ObjectId(user_id)}))
    total_sessions = len(all_sessions)
    
    # ← ICI : dt au lieu de datetime
    today = dt.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_sessions = len([s for s in all_sessions if s["date_connexion"] >= today])
    
    total_sec = 0
    for s in all_sessions:
        if s.get("duree_secondes"):
            total_sec += s["duree_secondes"]
        elif not s.get("date_deconnexion"):
            # ← ICI aussi : dt au lieu de datetime
            duree = (dt.now() - s["date_connexion"]).total_seconds()
            total_sec += int(duree)
    
    finished_sessions = [s for s in all_sessions if s.get("duree_secondes")]
    avg_sec = sum(s["duree_secondes"] for s in finished_sessions) // len(finished_sessions) if finished_sessions else 0
    
    def format_duration(seconds):
        if seconds == 0: return "0min"
        hours = seconds // 3600
        mins = (seconds % 3600) // 60
        if hours > 0: return f"{hours}h {mins}min"
        return f"{mins}min"
    
    recent = list(db.sessions.find({"utilisateur_id": ObjectId(user_id)})
                  .sort("date_connexion", -1).limit(5))
    

    jours = []
    counts = []
    for i in range(6, -1, -1):  # de J-6 à aujourd'hui
        jour = dt.now() - timedelta(days=i)
        debut_jour = jour.replace(hour=0, minute=0, second=0, microsecond=0)
        fin_jour = jour.replace(hour=23, minute=59, second=59, microsecond=999999)
        
        # Compte les sessions de ce jour
        nb = len([s for s in all_sessions 
                  if debut_jour <= s["date_connexion"] <= fin_jour])
        
        jours.append(jour.strftime("%a"))  # Lun, Mar, Mer...
        counts.append(nb)
    
    # ← ET ici : dt.now() au lieu de datetime.now()
    return render_template("dashboard.html",
        now=dt.now(),
        total_sessions=total_sessions,
        today_sessions=today_sessions,
        total_duration=format_duration(total_sec),
        avg_duration=format_duration(avg_sec),
        recent_sessions=recent,
         chart_labels=jours,     
        chart_data=counts 
    ) 