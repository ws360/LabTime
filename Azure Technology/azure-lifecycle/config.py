import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "azure-lifecycle-manager-dev-key")
    DEBUG = os.environ.get("FLASK_DEBUG", "1") == "1"
    HOST = os.environ.get("FLASK_HOST", "127.0.0.1")
    PORT = int(os.environ.get("FLASK_PORT", 5000))
