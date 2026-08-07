from flask import Flask, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from app.config import Config
from app.models import db
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    db.init_app(app)
    
    from app.routes import main_bp
    from app.admin import admin_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)
    
    # ===== CORRECT WAY TO SERVE UPLOADS =====
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        """Serve uploaded files from the uploads folder"""
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    # ========================================
    
    with app.app_context():
        db.create_all()
    
    return app