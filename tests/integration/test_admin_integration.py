from unittest.mock import patch
import mongomock
from datetime import datetime
from routes.admin import _formater_duree
from bson import ObjectId


@patch("routes.admin.get_db")
def test_admin_dashboard_integration(
    mock_get_db,
    client,
    fake_db
):

    user_id = ObjectId()

    fake_db.utilisateurs.insert_one({
        "_id": user_id,
        "nom": "Doe",
        "prenom": "John",
        "email": "john@test.com"
    })

    fake_db.sessions.insert_one({
        "utilisateur_id": user_id,
        "date_connexion": datetime.now(),
        "date_deconnexion": None
    })

    mock_get_db.return_value = fake_db

    with client.session_transaction() as sess:
        sess["role"] = "admin"

    response = client.get("/admin/")

    assert response.status_code == 200


@patch("routes.admin.get_db")
def test_admin_users_list_displayed(
    mock_get_db,
    client
):
    db = mongomock.MongoClient().db

    db.utilisateurs.insert_one({
        "_id": ObjectId(),
        "nom": "Doe",
        "prenom": "John",
        "email": "john@test.com"
    })

    mock_get_db.return_value = db

    with client.session_transaction() as sess:
        sess["role"] = "admin"

    response = client.get("/admin/")

    assert response.status_code == 200


@patch("routes.admin.get_db")
def test_delete_user_and_sessions(
    mock_get_db,
    client
):

    db = mongomock.MongoClient().db

    user_id = ObjectId()

    db.utilisateurs.insert_one({
        "_id": user_id,
        "email": "john@test.com"
    })

    db.sessions.insert_one({
        "utilisateur_id": user_id
    })

    mock_get_db.return_value = db

    with client.session_transaction() as sess:
        sess["role"] = "admin"
        sess["user_id"] = str(ObjectId())

    client.post(f"/admin/delete-user/{user_id}")

    assert db.utilisateurs.find_one({
        "_id": user_id
    }) is None
