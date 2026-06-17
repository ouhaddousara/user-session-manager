import os
from dotenv import load_dotenv
from pymongo import MongoClient, ASCENDING, DESCENDING
from pymongo.errors import ConnectionFailure, ServerSelectionTimeoutError

load_dotenv()

MONGO_URI  = os.getenv("MONGO_URI", "mongodb://localhost:27017")
MONGO_DB   = os.getenv("MONGO_DB_NAME", "session_manager")
SECRET_KEY = os.getenv("SECRET_KEY", "dev_secret")


def get_db():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.admin.command("ping")
        return client[MONGO_DB]
    except (ConnectionFailure, ServerSelectionTimeoutError) as e:
        raise RuntimeError(f"MongoDB connection failed: {e}")


def init_db():
    db = get_db()
    cols = db.list_collection_names()

    # Users collection
    if "utilisateurs" not in cols:
        db.create_collection("utilisateurs")
        print("[DB] Collection 'utilisateurs' created.")

    db.utilisateurs.create_index([("email", ASCENDING)], unique=True)

    # Sessions collection
    if "sessions" not in cols:
        db.create_collection("sessions")
        print("[DB] Collection 'sessions' created.")

    db.sessions.create_index([("utilisateur_id", ASCENDING)])
    db.sessions.create_index([("date_connexion", DESCENDING)])

    print(f"[DB] Database '{MONGO_DB}' ready.")
    return db


if __name__ == "__main__":
    print("Testing MongoDB connection...")
    try:
        init_db()
        print("Connection successful!")
    except RuntimeError as e:
        print(f"Error: {e}")