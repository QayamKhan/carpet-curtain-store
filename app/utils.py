import os
from werkzeug.utils import secure_filename
from PIL import Image
import uuid
from app.config import Config

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS

def save_image(file, folder='products'):
    if not file or not allowed_file(file.filename):
        return None
    
    ext = file.filename.rsplit('.', 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    
    upload_path = os.path.join(Config.UPLOAD_FOLDER, folder)
    os.makedirs(upload_path, exist_ok=True)
    
    filepath = os.path.join(upload_path, filename)
    file.save(filepath)
    
    try:
        img = Image.open(filepath)
        img.thumbnail((800, 800))
        img.save(filepath, optimize=True, quality=85)
    except:
        pass
    
    return f'/uploads/{folder}/{filename}'

def delete_image(filename):
    if filename:
        relative_path = filename.lstrip('/uploads/')
        filepath = os.path.join(Config.UPLOAD_FOLDER, relative_path)
        if os.path.exists(filepath):
            os.remove(filepath)