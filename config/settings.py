import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directory of the project
BASE_DIR = Path(__file__).resolve().parent.parent

# Settings
OCR_PROVIDER = os.getenv("OCR_PROVIDER", "tesseract").lower()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GOOGLE_APPLICATION_CREDENTIALS = os.getenv("GOOGLE_APPLICATION_CREDENTIALS")

DB_PATH_RAW = os.getenv("DB_PATH", "data/receipts.db")
# Convert DB_PATH to absolute path if relative
if Path(DB_PATH_RAW).is_absolute():
    DB_PATH = Path(DB_PATH_RAW)
else:
    DB_PATH = BASE_DIR / DB_PATH_RAW

EXPORT_DIR_RAW = os.getenv("EXPORT_DIR", "data/exports/")
if Path(EXPORT_DIR_RAW).is_absolute():
    EXPORT_DIR = Path(EXPORT_DIR_RAW)
else:
    EXPORT_DIR = BASE_DIR / EXPORT_DIR_RAW

LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO").upper()

# Ensure necessary directories exist
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
EXPORT_DIR.mkdir(parents=True, exist_ok=True)
