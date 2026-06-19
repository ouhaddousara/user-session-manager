import pytest
import mongomock
from unittest.mock import patch
from bson import ObjectId


@pytest.fixture
def fake_db():

    client = mongomock.MongoClient()

    db = client["test_db"]

    return db


@patch("routes.auth.get_db")
def test_register_integration(
    mock_get_db,
    client,
    fake_db
):

    mock_get_db.return_value = fake_db

    client.post(
        "/register",
        data={
            "nom": "John",
            "prenom": "Doe",
            "email": "john@test.com",
            "password": "123456"
        }
    )

    user = fake_db.utilisateurs.find_one(
        {"email": "john@test.com"}
    )

    assert user is not None
