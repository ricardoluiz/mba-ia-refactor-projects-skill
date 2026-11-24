import os

class Settings:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-only-change-me")
    DEBUG = os.getenv("FLASK_DEBUG", "0") == "1"
    DATABASE = os.getenv("DATABASE_PATH", "loja.db")
