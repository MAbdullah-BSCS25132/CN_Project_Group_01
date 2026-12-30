import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

DATABASE_URL = os.environ["DATABASE_URL"]
SERVER_IP = os.getenv("SERVER_IP", "127.0.0.1")
COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
JWT_SECRET = os.environ["JWT_SECRET"]
FERNET_KEY = os.environ["FERNET_KEY"]
JWT_EXPIRE_MINUTES = 20

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", str(Path(__file__).resolve().parent.parent / "uploads")))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)


DESCRIBER = os.getenv("DESCRIBER", "stub")  # "stub" or "ollama"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://192.168.32.1:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "gemma4:e4b")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "240"))
