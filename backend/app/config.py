from pathlib import Path
import os
from dotenv import load_dotenv

# =========================
# PROJECT ROOT
# =========================
BASE_DIR = Path(__file__).resolve().parents[2]  # ANTARIKSH/
load_dotenv(BASE_DIR/".env")

# =========================
# CACHE
# =========================
CACHE_DIR = BASE_DIR / "cache"
CACHE_IMAGES_DIR = CACHE_DIR / "galaxies"
CACHE_UPLOADS_DIR = CACHE_DIR / "uploads"

CACHE_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
CACHE_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# =========================
# VECTOR DB
# =========================
VECTOR_DB_DIR = BASE_DIR / "vector_db"
FAISS_INDEX_PATH = VECTOR_DB_DIR / "galaxy.index"
FAISS_META_PATH = VECTOR_DB_DIR / "metadata.json"
EMBEDDINGS_PATH = VECTOR_DB_DIR / "embeddings.npy"
FILENAMES_PATH = VECTOR_DB_DIR / "filenames.json"

# =========================
# AWS
# =========================
AWS_REGION = os.getenv("AWS_REGION", "ap-south-1")
S3_BUCKET = os.getenv("ANTARIKSH_BUCKET")  # must be set in env
S3_GALAXY_PREFIX = "raw_data/"              # change if your images live elsewhere

if not S3_BUCKET:
    raise RuntimeError("ANTARIKSH_BUCKET environment variable not set")

# =========================
# APP
# =========================
APP_NAME = "Antariksh Observatory"
APP_VERSION = "0.6.0"

# # for streaming the images
# RAW_IMAGE_DIR = BASE_DIR / "data" / "raw_data"
# CACHE_IMAGE_DIR = BASE_DIR / "cache" / "images"