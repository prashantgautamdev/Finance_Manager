"""
config.py
---------
Central configuration for the Smart Personal Finance Manager AI application.
Reads sensitive values from environment variables so the project stays
GitHub-safe (no hard-coded secrets) and easy to deploy on Render / Railway /
PythonAnywhere.
"""

import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    """Base configuration shared by every environment."""

    # --- Security -----------------------------------------------------
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-key-change-in-production")

    # --- Database -------------------------------------------------------
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'finance.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- Uploads --------------------------------------------------------
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
    MAX_CONTENT_LENGTH = 3 * 1024 * 1024  # 3 MB max upload (profile photos)
    ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

    # --- Reports ----------------------------------------------------------
    REPORTS_FOLDER = os.path.join(BASE_DIR, "reports")

    # --- Session ----------------------------------------------------------
    PERMANENT_SESSION_LIFETIME = 60 * 60 * 24 * 7  # 7 days

    # --- App metadata -----------------------------------------------------
    APP_NAME = "Smart Personal Finance Manager AI"
    DEFAULT_CURRENCY = "INR"
    CURRENCIES = ["INR", "USD", "EUR", "GBP", "AUD", "CAD", "JPY"]


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False


config_map = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
    "default": DevelopmentConfig,
}
