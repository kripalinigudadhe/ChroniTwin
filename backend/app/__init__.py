import os
from flask import Flask, send_from_directory, redirect
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from app.config import Config
from app.models import db

def create_app(config_class=Config):
    # Determine the absolute path to the frontend folder 'chronitwin'
    base_dir = os.path.dirname(os.path.abspath(__file__)) # c:\Project\ChroniTwin\backend\app
    static_dir = os.path.abspath(os.path.join(base_dir, '../../chronitwin'))
    
    app = Flask(__name__, static_folder=static_dir, static_url_path='')
    app.config.from_object(config_class)
    
    # Initialize Extensions
    db.init_app(app)
    jwt = JWTManager(app)
    
    # Configure CORS - allow credentials and authorization headers
    CORS(app, resources={r"/api/*": {"origins": "*"}}, supports_credentials=True)
    
    # Serve index.html on root
    @app.route('/')
    def index():
        return send_from_directory(app.static_folder, 'index.html')

    # Register Blueprints
    from app.routes.auth import auth_bp
    from app.routes.profile import profile_bp
    from app.routes.dashboard import dashboard_bp
    from app.routes.journal import journal_bp
    from app.routes.memories import memories_bp
    from app.routes.chat import chat_bp
    from app.routes.settings import settings_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(profile_bp, url_prefix='/api/profile')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')
    app.register_blueprint(journal_bp, url_prefix='/api/journal')
    app.register_blueprint(memories_bp, url_prefix='/api/memories')
    app.register_blueprint(chat_bp, url_prefix='/api/chat')
    app.register_blueprint(settings_bp, url_prefix='/api/settings')
    
    return app
