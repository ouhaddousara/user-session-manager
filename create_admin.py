"""
create_admin.py — Utilitaire (à lancer une seule fois, pas une route Flask)
============================================================================
Usage : python create_admin.py votre_email@test.com

Promeut un utilisateur existant (déjà inscrit via /register) au rôle "admin".
"""

import sys
from config import get_db


def promouvoir_admin(email):
    db = get_db()
    result = db.utilisateurs.update_one(
        {"email": email},
        {"$set": {"role": "admin"}}
    )

    if result.matched_count == 0:
        print(f"❌ Aucun utilisateur trouvé avec l'email '{email}'.")
        print("   Inscrivez-vous d'abord via /register, puis relancez ce script.")
    elif result.modified_count == 1:
        print(f"✅ '{email}' est maintenant admin.")
        print("   Pensez à vous déconnecter/reconnecter pour que ça prenne effet.")
    else:
        print(f"ℹ️  '{email}' était déjà admin, rien à faire.")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage : python create_admin.py email@exemple.com")
        sys.exit(1)

    promouvoir_admin(sys.argv[1])
