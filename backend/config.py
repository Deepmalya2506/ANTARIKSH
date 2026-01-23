from pathlib import Path
import os

# Project root
BASE_DIR = Path(__file__).resolve().parent.parent

# Local cache (for downloaded S3 images + query uploads)
CACHE_DIR = BASE_DIR / "cache"
CACHE_IMAGES_DIR = CACHE_DIR / "galaxies"
CACHE_UPLOADS_DIR = CACHE_DIR / "uploads"

CACHE_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
CACHE_UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# Vector DB
VECTOR_DB_DIR = BASE_DIR / "vector_db"
FAISS_INDEX_PATH = VECTOR_DB_DIR / "galaxy.index"
FAISS_META_PATH = VECTOR_DB_DIR / "metadata.json"
EMBEDDINGS_PATH = VECTOR_DB_DIR / "embeddings.npy"
FILENAMES_PATH = VECTOR_DB_DIR / "filenames.json"

# AWS
S3_BUCKET = os.getenv("ANTARIKSH_BUCKET", "antariksh-galaxies-standard")
RAW_DATA_PREFIX = "raw_data"

# Backend
APP_NAME = "Antariksh Observatory API"
APP_VERSION = "0.2.0"

# for streaming the images
RAW_IMAGE_DIR = BASE_DIR / "data" / "raw_data"
CACHE_IMAGE_DIR = BASE_DIR / "cache" / "images"
