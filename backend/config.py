import os
from dotenv import load_dotenv

load_dotenv()


def _db_url():
    url = os.environ.get("DATABASE_URL", "sqlite:///shop.db")
    # Some hosts still give "postgres://", SQLAlchemy needs "postgresql://"
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url


class Config:
    SQLALCHEMY_DATABASE_URI = _db_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me")
    # Temporary admin protection until we add proper login
    ADMIN_KEY = os.environ.get("ADMIN_KEY", "dev-admin-key")