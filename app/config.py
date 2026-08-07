import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key'
    
    # Use a database file in your user folder (you have full permissions here)
    SQLALCHEMY_DATABASE_URI = 'sqlite:///C:/Users/Qayam/store.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}
    
    ADMIN_USERNAME = os.environ.get('ADMIN_USERNAME') or 'madina'
    ADMIN_PASSWORD = os.environ.get('ADMIN_PASSWORD') or '1shams2'