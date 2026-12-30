import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR=Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR/".env")

GEMINI_API_KEY=os.getenv("GEMINI_API_KEY")
GEMINI_MODEL=os.getenv("GEMINI_MODEL")

def validate_config():
    if not GEMINI_API_KEY:
        raise ValueError("GEMINI_API_KEY is missing")
    if not GEMINI_MODEL:
        raise ValueError("GEMINI_MODEL is missing")