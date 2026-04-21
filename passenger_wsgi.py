import os, sys
from a2wsgi import ASGIMiddleware
from app.main import app  # Ajusta si tu app está en otro path

# Establece el path raíz del proyecto
APP_DIR = os.path.dirname(__file__)
sys.path.insert(0, APP_DIR)

application = ASGIMiddleware(app)