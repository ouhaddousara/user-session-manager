"""
promote_admin.py — Script de promotion administrateur
======================================================
Utilisation :
    python promote_admin.py

Ce script se connecte à MongoDB via get_db() (config.py), demande un email
en entrée, puis élève le rôle de l'utilisateur correspondant à "admin".
L'utilisateur devra se reconnecter pour que le changement soit pris en compte
dans sa session Flask.
"""

from config import get_db


def promote_to_admin(email: str) -> None:
    """Met à jour le rôle de l'utilisateur identifié par email à 'admin'."""
    db = get_db()

    # Vérifier que l'utilisateur existe avant toute modification
    user = db.utilisateurs.find_one({"email": email})
    if not user:
        print(f"[ERREUR] Aucun utilisateur trouvé avec l'email : {email}")
        return

    # Promouvoir l'utilisateur au rôle admin
    result = db.utilisateurs.update_one(
        {"email": email},
        {"$set": {"role": "admin"}}
    )

    if result.modified_count == 1:
        print(f"[SUCCÈS] L'utilisateur '{email}' a été promu au rôle 'admin'.")
        print("         Il devra se reconnecter pour que le changement soit effectif.")
    elif result.matched_count == 1 and result.modified_count == 0:
        print(f"[INFO] L'utilisateur '{email}' est déjà administrateur. Aucune modification.")
    else:
        print(f"[ERREUR] La mise à jour a échoué de manière inattendue.")


if __name__ == "__main__":
    print("=== Script de promotion administrateur ===")
    email_input = input("Entrez l'email de l'utilisateur à promouvoir : ").strip()

    if not email_input:
        print("[ERREUR] L'email ne peut pas être vide.")
    else:
        promote_to_admin(email_input)
