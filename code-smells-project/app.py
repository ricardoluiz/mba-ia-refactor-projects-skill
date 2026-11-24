from flask import Flask
from flask_cors import CORS
from config.settings import Settings
from models.repositories import get_db
from routes.api_routes import api_bp
from middlewares.error_handler import register_error_handlers

def create_app():
    app = Flask(__name__)
    app.config.from_object(Settings)
    CORS(app)
    get_db()
    register_error_handlers(app)
    app.register_blueprint(api_bp)
    return app

app = create_app()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
