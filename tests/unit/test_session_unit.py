from unittest.mock import MagicMock, patch
from bson import ObjectId
from datetime import datetime, timedelta
import mongomock
from routes.sessions import creer_session, fermer_session, get_historique


@patch("routes.sessions.get_db")
def test_creer_session(mock_get_db):

    fake_db = MagicMock()

    inserted_id = ObjectId()

    fake_result = MagicMock()
    fake_result.inserted_id = inserted_id

    fake_db.sessions.insert_one.return_value = fake_result

    mock_get_db.return_value = fake_db

    result = creer_session(
        str(ObjectId()),
        "127.0.0.1"
    )

    assert result == str(inserted_id)

    fake_db.sessions.insert_one.assert_called_once()


@patch("routes.sessions.get_db")
def test_fermer_session_success(mock_get_db):

    fake_db = MagicMock()

    session_id = ObjectId()

    fake_db.sessions.find_one.return_value = {
        "_id": session_id,
        "date_connexion": datetime.now() - timedelta(minutes=30)
    }

    mock_get_db.return_value = fake_db

    fermer_session(str(session_id))

    fake_db.sessions.update_one.assert_called_once()


@patch("routes.sessions.get_db")
def test_fermer_session_none(mock_get_db):

    fermer_session(None)

    mock_get_db.assert_not_called()


@patch("routes.sessions.get_db")
def test_fermer_session_not_found(mock_get_db):

    fake_db = MagicMock()

    fake_db.sessions.find_one.return_value = None

    mock_get_db.return_value = fake_db

    fermer_session(str(ObjectId()))

    fake_db.sessions.update_one.assert_not_called()


@patch("routes.sessions.get_db")
def test_get_historique(mock_get_db):

    fake_db = MagicMock()

    expected = [
        {"adresse_ip": "127.0.0.1"}
    ]

    fake_db.sessions.find.return_value.sort.return_value = expected

    mock_get_db.return_value = fake_db

    result = get_historique(str(ObjectId()))

    assert result == expected


def test_history_requires_login(client):

    response = client.get("/history")

    assert response.status_code == 302

    assert "/login" in response.location


@patch("routes.sessions.get_db")
def test_history_authenticated(
    mock_get_db,
    client
):

    user_id = str(ObjectId())

    fake_db = MagicMock()

    fake_db.sessions.find.return_value.sort.return_value = []

    mock_get_db.return_value = fake_db

    with client.session_transaction() as sess:
        sess["user_id"] = user_id

    response = client.get("/history")

    assert response.status_code == 200


@patch("routes.sessions.get_db")
def test_history_active_sessions(
    mock_get_db,
    client
):

    user_id = str(ObjectId())

    fake_db = MagicMock()

    fake_db.sessions.find.return_value.sort.return_value = [
        {
            "date_connexion": datetime.now(),
            "date_deconnexion": None
        },
        {
            "date_connexion": datetime.now(),
            "date_deconnexion": datetime.now()
        }
    ]

    mock_get_db.return_value = fake_db

    with client.session_transaction() as sess:
        sess["user_id"] = user_id

    response = client.get("/history")

    assert response.status_code == 200


@patch("routes.sessions.get_db")
def test_session_closed_correctly(mock_get_db):

    db = mongomock.MongoClient().db

    session_id = ObjectId()

    db.sessions.insert_one({
        "_id": session_id,
        "utilisateur_id": ObjectId(),
        "date_connexion": datetime.now() - timedelta(minutes=15)
    })

    mock_get_db.return_value = db

    fermer_session(str(session_id))

    session_doc = db.sessions.find_one({
        "_id": session_id
    })

    assert session_doc["date_deconnexion"] is not None

    assert session_doc["duree_secondes"] > 0
