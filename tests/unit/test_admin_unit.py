import bcrypt
from unittest.mock import MagicMock, patch
from datetime import datetime
from routes.admin import _formater_duree
from bson import ObjectId


def test_admin_dashboard_requires_admin(client):

    with client.session_transaction() as sess:
        sess["role"] = "user"

    response = client.get("/admin/")

    assert response.status_code == 302
    assert "/login" in response.location


@patch("routes.admin.get_db")
def test_admin_dashboard_access(
    mock_get_db,
    client
):

    fake_db = MagicMock()

    fake_db.utilisateurs.find.return_value = []
    fake_db.sessions.find.return_value.sort.return_value = []

    mock_get_db.return_value = fake_db

    with client.session_transaction() as sess:
        sess["role"] = "admin"

    response = client.get("/admin/")

    assert response.status_code == 200


def test_formater_duree_en_cours():

    result = _formater_duree(
        datetime.now(),
        None
    )

    assert result == "En cours"


def test_formater_duree_minutes():

    debut = datetime(2025, 1, 1, 10, 0)
    fin = datetime(2025, 1, 1, 10, 45)

    result = _formater_duree(
        debut,
        fin
    )

    assert result == "45 min"


def test_formater_duree_heures():

    debut = datetime(2025, 1, 1, 10, 0)
    fin = datetime(2025, 1, 1, 12, 15)

    result = _formater_duree(
        debut,
        fin
    )

    assert result == "2h 15min"


@patch("routes.admin.get_db")
def test_delete_user_success(
    mock_get_db,
    client
):

    fake_db = MagicMock()

    delete_result = MagicMock()
    delete_result.deleted_count = 1

    fake_db.utilisateurs.delete_one.return_value = delete_result

    mock_get_db.return_value = fake_db

    with client.session_transaction() as sess:
        sess["role"] = "admin"
        sess["user_id"] = str(ObjectId())

    target_user = str(ObjectId())

    response = client.post(
        f"/admin/delete-user/{target_user}"
    )

    assert response.status_code == 302

    fake_db.utilisateurs.delete_one.assert_called_once()

    fake_db.sessions.delete_many.assert_called_once()


@patch("routes.admin.get_db")
def test_delete_user_not_found(
    mock_get_db,
    client
):

    fake_db = MagicMock()

    delete_result = MagicMock()
    delete_result.deleted_count = 0

    fake_db.utilisateurs.delete_one.return_value = delete_result

    mock_get_db.return_value = fake_db

    with client.session_transaction() as sess:
        sess["role"] = "admin"
        sess["user_id"] = str(ObjectId())

    response = client.post(
        f"/admin/delete-user/{ObjectId()}"
    )

    assert response.status_code == 302

    fake_db.sessions.delete_many.assert_not_called()


def test_delete_own_account(
    client
):

    user_id = str(ObjectId())

    with client.session_transaction() as sess:
        sess["role"] = "admin"
        sess["user_id"] = user_id

    response = client.post(
        f"/admin/delete-user/{user_id}"
    )

    assert response.status_code == 302
