import pytest
import mongomock
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


@pytest.fixture
def fake_db():
    client = mongomock.MongoClient()
    db = client["test_db"]
    return db
