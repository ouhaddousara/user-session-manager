import mongomock
from unittest.mock import patch
from bson import ObjectId
from routes.sessions import creer_session


@patch("routes.sessions.get_db")
def test_creer_session_integration(
    mock_get_db
):

    db = mongomock.MongoClient().db

    mock_get_db.return_value = db

    user_id = ObjectId()

    session_id = creer_session(
        str(user_id),
        "127.0.0.1"
    )

    session_doc = db.sessions.find_one(
        {"_id": ObjectId(session_id)}
    )

    assert session_doc is not None

    assert session_doc["adresse_ip"] == "127.0.0.1"
