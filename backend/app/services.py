import uuid
from pathlib import Path
from backend.app.state import antariksh_state
from backend.app.config import CACHE_UPLOADS_DIR


def save_upload(file_bytes: bytes, filename: str) -> Path:
    temp_path = CACHE_UPLOADS_DIR / f"{uuid.uuid4()}_{filename}"
    with open(temp_path, "wb") as f:
        f.write(file_bytes)
    return temp_path


def run_search(file_bytes: bytes, filename: str, k: int = 25):
    # store query locally
    temp_image = save_upload(file_bytes, filename)

    # run Antariksh core
    response = antariksh_state.retriever.search( # type: ignore
        query_image_path=str(temp_image),
        k=k
    )

    return response


def health_check():
    retriever = antariksh_state.retriever
    return {
        "status": "online",
        "indexed_galaxies": retriever.index.ntotal # type: ignore
    }
