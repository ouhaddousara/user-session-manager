import bcrypt
from unittest.mock import MagicMock, patch


@patch("routes.auth.get_db")
def test_register_success(mock_get_db, client):

    fake_db = MagicMock()

    fake_db.utilisateurs.find_one.return_value = None

    mock_get_db.return_value = fake_db

    response = client.post(
        "/register",
        data={
            "nom": "John",
            "prenom": "Doe",
            "email": "john@test.com",
            "password": "123456"
        },
        follow_redirects=True
    )

    assert response.status_code == 200

    fake_db.utilisateurs.insert_one.assert_called_once()


@patch("routes.auth.get_db")
def test_register_existing_email(mock_get_db, client):

    fake_db = MagicMock()

    fake_db.utilisateurs.find_one.return_value = {
        "email": "john@test.com"
    }

    mock_get_db.return_value = fake_db

    response = client.post(
        "/register",
        data={
            "nom": "John",
            "prenom": "Doe",
            "email": "john@test.com",
            "password": "123456"
        }
    )

    assert response.status_code == 200

    fake_db.utilisateurs.insert_one.assert_not_called()


def test_register_missing_fields(client):

    response = client.post(
        "/register",
        data={
            "nom": "",
            "prenom": "",
            "email": "",
            "password": ""
        }
    )

    assert response.status_code == 200


@patch("routes.auth.get_db")
@patch("routes.sessions.creer_session")
def test_login_success(
    mock_creer_session,
    mock_get_db,
    client
):

    password = "123456"

    hashed = bcrypt.hashpw(
        password.encode(),
        bcrypt.gensalt()
    ).decode()

    fake_user = {
        "_id": "123",
        "nom": "John",
        "role": "user",
        "mot_de_passe_hache": hashed
    }

    fake_db = MagicMock()

    fake_db.utilisateurs.find_one.return_value = fake_user

    mock_get_db.return_value = fake_db

    mock_creer_session.return_value = "session123"

    response = client.post(
        "/login",
        data={
            "email": "john@test.com",
            "password": password
        }
    )

    assert response.status_code == 302


@patch("routes.auth.get_db")
def test_login_wrong_password(
    mock_get_db,
    client
):

    fake_db = MagicMock()

    fake_db.utilisateurs.find_one.return_value = None

    mock_get_db.return_value = fake_db

    response = client.post(
        "/login",
        data={
            "email": "john@test.com",
            "password": "wrong"
        }
    )

    assert response.status_code == 200


def test_dashboard_requires_login(client):

    response = client.get("/dashboard")

    assert response.status_code == 302

    assert "/login" in response.location


@patch("routes.sessions.fermer_session")
def test_logout(
    mock_fermer_session,
    client
):

    with client.session_transaction() as sess:
        sess["user_id"] = "123"
        sess["mongo_session_id"] = "abc"

    response = client.get("/logout")

    assert response.status_code == 302

    mock_fermer_session.assert_called_once_with("abc")
