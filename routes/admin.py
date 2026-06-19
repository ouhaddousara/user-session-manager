from datetime import datetime
from flask import Blueprint, render_template, session, redirect, url_for, flash
from functools import wraps
from config import get_db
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


def _formater_duree(date_connexion, date_deconnexion):
    """
    Calcule une durée lisible (ex: '32 min', '1h 05min') entre deux dates.
    Les dates peuvent être des objets datetime (cas normal avec pymongo)
    ou des strings ISO si jamais elles ont été stockées comme telles.
    Retourne 'En cours' si la session n'est pas encore terminée.
    """
    if date_deconnexion is None:
        return "En cours"

    try:
        if isinstance(date_connexion, str):
            date_connexion = datetime.fromisoformat(date_connexion)
        if isinstance(date_deconnexion, str):
            date_deconnexion = datetime.fromisoformat(date_deconnexion)

        delta = date_deconnexion - date_connexion
        total_minutes = int(delta.total_seconds() // 60)

        if total_minutes < 60:
            return f"{total_minutes} min"
        heures, minutes = divmod(total_minutes, 60)
        return f"{heures}h {minutes:02d}min"
    except (TypeError, ValueError):
        return "—"


@admin_bp.route("/")
@admin_required
def dashboard():
    db = get_db()

    # Récupérer tous les utilisateurs
    utilisateurs = list(db.utilisateurs.find())

    # On construit un dictionnaire {id_utilisateur (str) -> utilisateur}
    # pour faire la "jointure" rapidement avec les sessions juste après.
    users_par_id = {str(u["_id"]): u for u in utilisateurs}

    # Récupérer toutes les sessions, triées des plus récentes aux plus anciennes
    sessions_brutes = list(
        db.sessions.find().sort("date_connexion", -1)
    )

    # Enrichir chaque session avec les infos de l'utilisateur
    sessions_enrichies = []
    for s in sessions_brutes:
        uid = str(s.get("utilisateur_id", ""))
        utilisateur = users_par_id.get(uid)

        if utilisateur:
            s["utilisateur_nom"] = f"{utilisateur.get('prenom', '')} {utilisateur.get('nom', '')}".strip(
            )
            s["utilisateur_email"] = utilisateur.get("email", "—")
        else:
            s["utilisateur_nom"] = "Utilisateur inconnu"
            s["utilisateur_email"] = "—"

        # Une session est "active" si elle n'a pas encore de date_deconnexion
        s["est_active"] = s.get("date_deconnexion") is None
        s["duree_affichee"] = _formater_duree(
            s.get("date_connexion"), s.get("date_deconnexion")
        )

        sessions_enrichies.append(s)

    nb_sessions_actives = sum(1 for s in sessions_enrichies if s["est_active"])

    user_map = {
        uid: f"{u.get('prenom', '')} {u.get('nom', '')}".strip()
        for uid, u in users_par_id.items()
    }

    return render_template(
        "admin.html",
        users=utilisateurs,
        sessions=sessions_enrichies,
        user_map=user_map,
        nb_utilisateurs=len(utilisateurs),
        nb_sessions=len(sessions_enrichies),
        nb_sessions_actives=nb_sessions_actives,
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
