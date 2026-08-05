import os


class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "ecommerce-development-secret-key"
    )

    SQLALCHEMY_DATABASE_URI = "sqlite:///ecommerce.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"