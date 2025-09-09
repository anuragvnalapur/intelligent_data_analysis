# backend/config/settings.py
import os
from dotenv import load_dotenv

load_dotenv()

TOGETHER_API_KEY = os.getenv("TOGETHER_API_KEY", "")
HF_API_KEY = os.getenv("HF_API_KEY", "")
SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret")
BACKEND_HOST = os.getenv("BACKEND_HOST", "0.0.0.0")
BACKEND_PORT = int(os.getenv("BACKEND_PORT", 8000))
