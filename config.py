import os


def get_database_uri() -> str:
    uri = os.environ.get("DATABASE_URL") or os.environ.get("SQLALCHEMY_DATABASE_URI")
    if uri:
        return uri
    # Fallback to local SQLite to avoid breaking dev if MySQL not configured yet
    return "sqlite:///phishing_detection.db"


# Reasonable engine options for MySQL
SQLALCHEMY_ENGINE_OPTIONS = {
    "pool_pre_ping": True,
    "pool_recycle": 280,
}


